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

    @Upsert
    suspend fun upsertTechniques(items: List<TechniqueEntity>)

    @Query("DELETE FROM techniques WHERE slug NOT IN (:slugs)")
    suspend fun deleteTechniquesNotIn(slugs: List<String>)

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

    @Query("SELECT * FROM positions ORDER BY name")
    suspend fun positions(): List<PositionEntity>

    @Query("SELECT * FROM transitions")
    suspend fun allTransitions(): List<TransitionEntity>

    @Upsert
    suspend fun upsertPositions(items: List<PositionEntity>)

    @Query("DELETE FROM positions WHERE slug NOT IN (:slugs)")
    suspend fun deletePositionsNotIn(slugs: List<String>)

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
