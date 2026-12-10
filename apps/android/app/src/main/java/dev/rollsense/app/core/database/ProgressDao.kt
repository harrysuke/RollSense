package dev.rollsense.app.core.database

import androidx.room.Dao
import androidx.room.Query
import androidx.room.Upsert
import kotlinx.coroutines.flow.Flow

/**
 * Reads and writes the learner's own progress.
 *
 * This is the **only** writer of progress. The API has no progress endpoint,
 * and it must not grow one: the FastAPI service is the single canonical
 * writer for the catalogue, and a second writer for user state would break
 * that (SAD principle P1). Progress is a device-local read model, which is
 * what principle G1 says out loud.
 */
@Dao
interface ProgressDao {

    // --- belts ---------------------------------------------------------------

    @Query("SELECT * FROM belts ORDER BY orderIndex")
    fun observeBelts(): Flow<List<BeltEntity>>

    @Query("SELECT * FROM belts ORDER BY orderIndex")
    suspend fun belts(): List<BeltEntity>

    @Upsert
    suspend fun upsertBelts(items: List<BeltEntity>)

    /**
     * Drops belt rows the server no longer publishes.
     *
     * The `:keep` guard is load-bearing, for the same reason as the catalogue
     * deletes: Room renders an empty collection as a literal `NOT IN ()`, and
     * SQLite reads that as "belongs to no set" — true for every row — so the
     * statement would wipe the table. A guard that lives in the statement
     * cannot be lost by a caller that forgets to check.
     */
    @Query("DELETE FROM belts WHERE :keep > 0 AND code NOT IN (:codes)")
    suspend fun deleteBeltsNotIn(keep: Int, codes: List<String>)

    // --- technique progress -------------------------------------------------

    @Query("SELECT * FROM technique_progress")
    fun observeProgress(): Flow<List<TechniqueProgressEntity>>

    @Query("SELECT * FROM technique_progress WHERE slug = :slug LIMIT 1")
    fun observeProgressFor(slug: String): Flow<TechniqueProgressEntity?>

    @Query("SELECT * FROM technique_progress WHERE slug = :slug LIMIT 1")
    suspend fun progress(slug: String): TechniqueProgressEntity?

    @Upsert
    suspend fun upsertProgress(entity: TechniqueProgressEntity)

    @Query("DELETE FROM technique_progress WHERE slug = :slug")
    suspend fun deleteProgress(slug: String)

    // --- activity -----------------------------------------------------------

    /** Epoch day indices on which the learner marked at least one technique. */
    @Query("SELECT day FROM progress_activity WHERE marks > 0")
    fun observeActiveDays(): Flow<List<Int>>

    @Query("SELECT day FROM progress_activity WHERE marks > 0")
    suspend fun activeDays(): List<Int>

    @Query("SELECT * FROM progress_activity WHERE day = :day LIMIT 1")
    suspend fun activity(day: Int): ProgressActivityEntity?

    @Upsert
    suspend fun upsertActivity(entity: ProgressActivityEntity)

    @Query("DELETE FROM progress_activity WHERE day = :day")
    suspend fun deleteActivity(day: Int)
}
