package dev.rollsense.app.core.data

import androidx.room.withTransaction
import dev.rollsense.app.core.database.ProgressActivityEntity
import dev.rollsense.app.core.database.ProgressDao
import dev.rollsense.app.core.database.RollSenseDatabase
import dev.rollsense.app.core.database.TechniqueProgressEntity
import dev.rollsense.app.core.model.Belt
import dev.rollsense.app.core.model.LearningState
import dev.rollsense.app.core.model.ProgressSnapshot
import dev.rollsense.app.core.progress.ProgressEngine
import dev.rollsense.app.core.util.dayIndexFlow
import dev.rollsense.app.core.util.todayIndex
import javax.inject.Inject
import javax.inject.Singleton
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.map

/**
 * The learner's progress: the only writer, and the only source of the numbers
 * the UI renders.
 *
 * Progress is **device-local**. There is no `/v1/progress` endpoint, and
 * adding one would break SAD principle P1 — FastAPI owns every write to the
 * canonical store, and a second writer for user state would be a second
 * source of truth. The consequence is stated on the Profile screen rather than
 * hidden: progress lives on this device and does not follow the account
 * (principles G1 and G8).
 */
@Singleton
class ProgressRepository @Inject constructor(
    private val dao: ProgressDao,
    private val database: RollSenseDatabase,
) {

    /**
     * The derived read model every screen observes.
     *
     * Nothing here is accumulated — XP, level, streak and the per-belt
     * breakdown are all recomputed from the stored rows by
     * [ProgressEngine]. That is what makes XP exactly reversible: unmarking a
     * technique removes the XP it awarded because the total was never stored
     * in the first place (principles G3 and G6).
     */
    val snapshot: Flow<ProgressSnapshot> = combine(
        dao.observeProgress(),
        dao.observeBelts(),
        dao.observeActiveDays(),
        dayIndexFlow(),
    ) { rows, belts, activeDays, today ->
        ProgressEngine.derive(
            rows = rows.map { it.toProgress() },
            belts = belts.map { it.toTotal() },
            activeDays = activeDays.toSet(),
            // The denominator is the syllabus, never the local cache: the
            // server's belt counts are a fact about the catalogue, while a
            // local row count is a fact about this device's sync (G2).
            catalogueTotal = belts.sumOf { it.count },
            today = today,
        )
    }

    /** The learner's state for one technique, or [LearningState.NEW]. */
    fun observeState(slug: String): Flow<LearningState> =
        dao.observeProgressFor(slug).map { row ->
            row?.let { LearningState.parse(it.state) } ?: LearningState.NEW
        }

    /**
     * Sets the learner's state for one technique.
     *
     * The operation is local, instant and reversible:
     *  - `NEW` removes the row, and with it the XP it contributed.
     *  - `LEARNING` and `LEARNED` write the row, capturing the belt as it is
     *    today so a later rule-set correction cannot move the history.
     *  - Setting the state it already has does nothing, so a redundant tap
     *    cannot push the streak forward.
     */
    suspend fun setState(slug: String, state: LearningState, belt: Belt) {
        database.withTransaction {
            val existing = dao.progress(slug)
            val today = todayIndex()

            if (state == LearningState.NEW) {
                if (existing == null) return@withTransaction
                dao.deleteProgress(slug)
                return@withTransaction
            }

            if (existing != null && existing.state == state.name) {
                // Same state: nothing to change. Keeping the original marked
                // day is what stops a double tap from rewriting history.
                return@withTransaction
            }

            dao.upsertProgress(
                TechniqueProgressEntity(
                    slug = slug,
                    state = state.name,
                    belt = belt.name,
                    markedAt = today,
                    updatedAt = System.currentTimeMillis(),
                )
            )
            recordActivity(today)
        }
    }

    /** Removes the learner's mark for one technique. */
    suspend fun clear(slug: String) = setState(slug, LearningState.NEW, Belt.UNKNOWN)

    /**
     * Records that the learner did something today.
     *
     * The activity table is a **behavioural record**: "on this day, the
     * learner marked something". It is not revoked when a mark is later
     * unmarked, because the learner did in fact engage on that day and
     * silently destroying a thirty-day streak because of a mis-tap would be
     * both cruel and dishonest. The XP, by contrast, is exactly reversible.
     */
    private suspend fun recordActivity(day: Int) {
        val current = dao.activity(day)
        dao.upsertActivity(
            ProgressActivityEntity(
                day = day,
                marks = (current?.marks ?: 0) + 1,
            )
        )
    }
}
