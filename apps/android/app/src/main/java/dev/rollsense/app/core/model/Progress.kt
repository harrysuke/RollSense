package dev.rollsense.app.core.model

/**
 * Learning state of a single technique.
 *
 * Three states, not a 1–5 rating scale. A rating invites the user to lie to
 * the app; these three ask a question they can answer honestly: have I got
 * this yet? See `docs/mobile/gamification-design.md` §3.1.
 */
enum class LearningState {
    NEW,
    LEARNING,
    LEARNED;

    companion object {
        /** Unknown or corrupt values degrade to [NEW] rather than throwing. */
        fun parse(raw: String?): LearningState =
            entries.firstOrNull { it.name == raw?.uppercase() } ?: NEW
    }
}

/**
 * One marked technique. The unit of persistence for progress.
 *
 * Keyed by **slug**, not by the server's row id: a slug is stable across
 * catalogue re-syncs, so a learner's history survives a sync that deletes and
 * re-inserts every technique row (design doc §5.1, principle G4).
 *
 * [belt] is captured at mark time rather than derived on read, so a server-side
 * rule-set correction cannot silently move a learner's history between belts.
 *
 * [markedDay] is an epoch **day** index (`LocalDate.toEpochDay()`), not a
 * timestamp. Streak arithmetic becomes integer comparison, and no wall-clock
 * value is read at render time (principle G5).
 */
data class TechniqueProgress(
    val slug: String,
    val state: LearningState,
    val belt: Belt,
    val markedDay: Int,
    val updatedAt: Long,
)

/**
 * A belt and the server's canonical count for it.
 *
 * The count comes from `GET /v1/belts`, never from counting cached rows: on a
 * partially-synced device the cached count is a function of what has
 * downloaded, not of the syllabus (principle G2).
 */
data class BeltTotal(
    val code: Belt,
    val name: String,
    val orderIndex: Int,
    val count: Int,
)

/**
 * A single learner's complete derived progress.
 *
 * Every field is computed from stored rows by [dev.rollsense.app.core.progress.ProgressEngine].
 * Nothing here is an accumulated counter, so nothing here can drift from the
 * rows it summarises (principle G3).
 */
data class ProgressSnapshot(
    /** Techniques marked [LearningState.LEARNED]. */
    val learnedCount: Int = 0,
    /** Techniques marked [LearningState.LEARNING]. */
    val learningCount: Int = 0,
    /** Techniques in the catalogue, from the server's list. */
    val techniqueTotal: Int = 0,
    /** Total XP across marked techniques. Recomputed, never stored. */
    val xp: Int = 0,
    /** Level derived from [xp]. */
    val level: Int = 1,
    /** XP still needed to reach the next level. */
    val xpToNextLevel: Int = 0,
    /** Consecutive days with at least one mark, ending today or yesterday. */
    val streak: Int = 0,
    /** The best streak this learner has reached. */
    val bestStreak: Int = 0,
    /** Learned count per belt. Belts with no marks are omitted. */
    val learnedByBelt: Map<Belt, Int> = emptyMap(),
    /** On-my-list count per belt. Belts with no marks are omitted. */
    val learningByBelt: Map<Belt, Int> = emptyMap(),
    /** Server's canonical count per belt. */
    val totalsByBelt: Map<Belt, Int> = emptyMap(),
    /** Server's promotion order per belt. */
    val beltOrder: Map<Belt, Int> = emptyMap(),
) {
    /** Fraction of the whole catalogue learned, in 0f..1f. Zero when unknown. */
    val catalogueFraction: Float
        get() = if (techniqueTotal <= 0) 0f else (learnedCount.toFloat() / techniqueTotal).coerceIn(0f, 1f)

    /** Fraction learned within one belt, in 0f..1f. Zero when the belt is unknown. */
    fun beltFraction(belt: Belt): Float {
        val total = totalsByBelt[belt] ?: return 0f
        if (total <= 0) return 0f
        val learned = learnedByBelt[belt] ?: 0
        return (learned.toFloat() / total).coerceIn(0f, 1f)
    }

    /** Fraction on the learner's list within one belt, in 0f..1f. */
    fun beltLearningFraction(belt: Belt): Float {
        val total = totalsByBelt[belt] ?: return 0f
        if (total <= 0) return 0f
        val learning = learningByBelt[belt] ?: 0
        return (learning.toFloat() / total).coerceIn(0f, 1f)
    }

    /** True when the belt carries any mark at all, learned or in progress. */
    fun hasProgress(belt: Belt): Boolean =
        (learnedByBelt[belt] ?: 0) > 0 || (learningByBelt[belt] ?: 0) > 0

    /** Belts worth showing, in promotion order, skipping ones with no progress. */
    val beltsWithProgress: List<Belt>
        get() = Belt.entries
            .filter { it != Belt.UNKNOWN && hasProgress(it) }
            .sortedBy { beltOrder[it] ?: Int.MAX_VALUE }
}
