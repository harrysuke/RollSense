package dev.rollsense.app.core.database

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Upsert
import kotlinx.coroutines.flow.Flow

@Dao
interface CatalogueDao {

    // --- techniques ---------------------------------------------------------

    @Query("SELECT * FROM techniques ORDER BY name")
    fun observeTechniques(): Flow<List<TechniqueEntity>>

    @Query("SELECT * FROM techniques WHERE slug = :slug LIMIT 1")
    fun observeTechnique(slug: String): Flow<TechniqueEntity?>

    @Query("SELECT * FROM techniques WHERE slug = :slug LIMIT 1")
    suspend fun technique(slug: String): TechniqueEntity?

    @Query("SELECT COUNT(*) FROM techniques")
    suspend fun techniqueCount(): Int

    /** Rows whose detail payload is cached — the offline-coverage numerator. */
    @Query("SELECT COUNT(*) FROM techniques WHERE detailFetchedAt IS NOT NULL")
    fun observeDetailedCount(): Flow<Int>

    /** Rows that need one connection before their steps and videos work offline. */
    @Query("SELECT * FROM techniques WHERE detailFetchedAt IS NULL ORDER BY name LIMIT :limit")
    fun observeUncached(limit: Int): Flow<List<TechniqueEntity>>

    @Upsert
    suspend fun upsertTechniques(items: List<TechniqueEntity>)

    /**
     * Deletes catalogue rows the server no longer lists.
     *
     * The `:keep` guard is load-bearing. Room renders an empty collection as a
     * literal `NOT IN ()`, and SQLite reads that as "belongs to no set" — true
     * for every row — so an unguarded call deletes the **entire** catalogue
     * rather than failing. Putting the guard in the statement means the
     * invariant cannot be lost by a caller that forgets to check (review
     * finding F6).
     */
    @Query("DELETE FROM techniques WHERE :keep > 0 AND slug NOT IN (:slugs)")
    suspend fun deleteTechniquesNotIn(keep: Int, slugs: List<String>)

    @Query("DELETE FROM techniques WHERE slug = :slug")
    suspend fun deleteTechnique(slug: String)

    // --- detail sections ----------------------------------------------------

    @Query("SELECT * FROM technique_aliases WHERE techniqueId = :techniqueId ORDER BY style, text")
    suspend fun aliases(techniqueId: String): List<AliasEntity>

    @Query("SELECT * FROM steps WHERE techniqueId = :techniqueId ORDER BY ordinal")
    suspend fun steps(techniqueId: String): List<StepEntity>

    @Query("SELECT * FROM transitions WHERE techniqueId = :techniqueId")
    suspend fun transitions(techniqueId: String): List<TransitionEntity>

    @Query("SELECT * FROM videos WHERE techniqueId = :techniqueId ORDER BY isPrimary DESC, externalId")
    suspend fun videos(techniqueId: String): List<VideoEntity>

    @Query("SELECT * FROM technique_links WHERE techniqueId = :techniqueId ORDER BY weight DESC")
    suspend fun links(techniqueId: String): List<LinkEntity>

    @Query("SELECT * FROM rule_sets WHERE techniqueId = :techniqueId")
    suspend fun ruleSets(techniqueId: String): List<RuleSetEntity>

    @Upsert suspend fun upsertAliases(items: List<AliasEntity>)
    @Upsert suspend fun upsertSteps(items: List<StepEntity>)
    @Upsert suspend fun upsertTransitions(items: List<TransitionEntity>)
    @Upsert suspend fun upsertVideos(items: List<VideoEntity>)
    @Upsert suspend fun upsertLinks(items: List<LinkEntity>)
    @Upsert suspend fun upsertRuleSets(items: List<RuleSetEntity>)

    @Query("DELETE FROM technique_aliases WHERE techniqueId = :techniqueId")
    suspend fun clearAliases(techniqueId: String)

    @Query("DELETE FROM steps WHERE techniqueId = :techniqueId")
    suspend fun clearSteps(techniqueId: String)

    @Query("DELETE FROM transitions WHERE techniqueId = :techniqueId")
    suspend fun clearTransitions(techniqueId: String)

    @Query("DELETE FROM videos WHERE techniqueId = :techniqueId")
    suspend fun clearVideos(techniqueId: String)

    @Query("DELETE FROM technique_links WHERE techniqueId = :techniqueId")
    suspend fun clearLinks(techniqueId: String)

    @Query("DELETE FROM rule_sets WHERE techniqueId = :techniqueId")
    suspend fun clearRuleSets(techniqueId: String)

    // --- positions ----------------------------------------------------------

    @Query("SELECT * FROM positions ORDER BY name")
    fun observePositions(): Flow<List<PositionEntity>>

    @Query("SELECT * FROM positions WHERE slug = :slug LIMIT 1")
    fun observePosition(slug: String): Flow<PositionEntity?>

    @Query("SELECT * FROM positions ORDER BY name")
    suspend fun positions(): List<PositionEntity>

    /** Every cached technique row, for offline graph assembly. */
    @Query("SELECT * FROM techniques")
    suspend fun techniques(): List<TechniqueEntity>

    @Query("SELECT * FROM transitions")
    suspend fun allTransitions(): List<TransitionEntity>

    /** Transitions that leave one position, for the position detail screen. */
    @Query("SELECT * FROM transitions WHERE fromSlug = :slug ORDER BY id")
    suspend fun transitionsFrom(slug: String): List<TransitionEntity>

    @Upsert
    suspend fun upsertPositions(items: List<PositionEntity>)

    /** See [deleteTechniquesNotIn] for why the `:keep` guard is load-bearing. */
    @Query("DELETE FROM positions WHERE :keep > 0 AND slug NOT IN (:slugs)")
    suspend fun deletePositionsNotIn(keep: Int, slugs: List<String>)

    // --- full-text search ---------------------------------------------------

    // FTS tables take @Insert, not @Upsert; REPLACE gives the same effect.
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertFts(items: List<TechniqueFtsEntity>)

    @Query("DELETE FROM technique_fts WHERE techniqueId = :techniqueId")
    suspend fun deleteFts(techniqueId: String)

    @Query(
        """
        SELECT t.* FROM techniques t
        JOIN technique_fts ON t.id = technique_fts.techniqueId
        WHERE technique_fts MATCH :query
        ORDER BY t.name
        LIMIT :limit
        """
    )
    suspend fun searchFts(query: String, limit: Int): List<TechniqueEntity>

    @Query("SELECT * FROM techniques WHERE name LIKE '%' || :query || '%' ORDER BY name LIMIT :limit")
    suspend fun searchLike(query: String, limit: Int): List<TechniqueEntity>

    // --- sync bookkeeping ---------------------------------------------------

    @Query("SELECT value FROM sync_state WHERE key = :key")
    suspend fun syncValue(key: String): String?

    @Upsert
    suspend fun putSyncValue(entity: SyncStateEntity)
}
