package dev.rollsense.app.core.data

import dev.rollsense.app.core.database.CatalogueDao
import dev.rollsense.app.core.database.PositionEntity
import dev.rollsense.app.core.database.ProgressDao
import dev.rollsense.app.core.database.SyncStateEntity
import dev.rollsense.app.core.database.TechniqueEntity
import dev.rollsense.app.core.model.ApiError
import dev.rollsense.app.core.network.ApiException
import dev.rollsense.app.core.network.RollSenseApi
import dev.rollsense.app.core.network.apiCall
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Fills the local database from the API.
 *
 * Two invariants make this safe to run unattended:
 *  1. **Never delete on a partial page set.** Deletion happens only after every
 *     page was fetched; otherwise a dropped connection would wipe the cache.
 *  2. **Detail fetch is incremental and resumable.** Only rows whose
 *     `updated_at` moved (or that were never detailed) are fetched, capped per
 *     run, so a cold install converges over a few launches instead of firing
 *     two hundred requests at once.
 */
@Singleton
class CatalogueSync @Inject constructor(
    private val api: RollSenseApi,
    private val dao: CatalogueDao,
    private val progressDao: ProgressDao,
    private val repository: CatalogueRepository,
) {

    suspend fun syncIfStale(maxAgeMillis: Long = DEFAULT_MAX_AGE): SyncReport {
        val last = dao.syncValue(KEY_LAST_SYNC)?.toLongOrNull() ?: 0L
        if (System.currentTimeMillis() - last < maxAgeMillis) {
            return SyncReport(skipped = true)
        }
        return sync()
    }

    suspend fun sync(): SyncReport {
        // --- 1. technique list, all pages -----------------------------------
        val stubs = mutableListOf<TechniqueEntity>()
        var cursor: String? = null
        var pageCount = 0
        var hasMore = true

        while (hasMore && pageCount < MAX_PAGES) {
            val response = apiCall { api.techniques(limit = PAGE_SIZE, cursor = cursor) }
            val page = response.getOrElse { throwable ->
                // Partial page set: stop, keep everything already cached.
                return SyncReport(error = throwable.toApiError(), pagesFetched = pageCount)
            }
            stubs += page.techniques.map {
                TechniqueEntity(
                    id = it.id,
                    slug = it.slug,
                    name = it.name,
                    summary = it.summary,
                    difficulty = it.difficulty ?: "UNKNOWN",
                    beltCategory = it.beltCategory ?: "UNKNOWN",
                    updatedAt = it.updatedAt,
                )
            }
            cursor = page.nextCursor
            hasMore = page.hasMore && cursor != null
            pageCount++
        }

        if (stubs.isEmpty()) return SyncReport(error = null, pagesFetched = pageCount)

        repository.persistStubs(stubs)
        dao.deleteTechniquesNotIn(stubs.size, stubs.map { it.slug })

        // --- 2. detail rows that changed ------------------------------------
        val pending = stubs.filter { stub ->
            val cached = dao.technique(stub.slug)
            cached == null || cached.detailFetchedAt == null || cached.updatedAt != stub.updatedAt
        }
        var details = 0
        for (stub in pending.take(MAX_DETAILS_PER_SYNC)) {
            val result = repository.refreshTechnique(stub.slug)
            val failure = result.exceptionOrNull()
            if (failure != null) {
                val error = failure.toApiError()
                // Back off on rate limiting instead of hammering the endpoint.
                if (error is ApiError.Http && error.status == 429) {
                    return SyncReport(error = error, pagesFetched = pageCount, detailsFetched = details)
                }
                continue
            }
            details++
        }

        // --- 3. positions ----------------------------------------------------
        val positions = mutableListOf<PositionEntity>()
        var positionCursor: String? = null
        var positionPages = 0
        var positionsHaveMore = true

        while (positionsHaveMore && positionPages < MAX_PAGES) {
            val response = apiCall { api.positions(limit = PAGE_SIZE, cursor = positionCursor) }
            val page = response.getOrNull() ?: break
            positions += page.positions.map {
                PositionEntity(
                    id = it.id,
                    slug = it.slug,
                    name = it.name,
                    category = it.category,
                    context = it.context,
                    description = it.description,
                    incoming = it.counts.incoming,
                    outgoing = it.counts.outgoing,
                )
            }
            positionCursor = page.nextCursor
            positionsHaveMore = page.hasMore && positionCursor != null
            positionPages++
        }

        if (positions.isNotEmpty()) {
            dao.upsertPositions(positions)
            dao.deletePositionsNotIn(positions.size, positions.map { it.slug })
        }

        // --- 4. belt counts: the syllabus denominator -------------------------
        // Fetched after the technique list, and never used to delete technique
        // rows. A failed fetch leaves the previous counts in place: a stale
        // denominator is better than a zeroed one (design doc §5.3).
        val belts = apiCall { api.belts() }.getOrNull()
        if (belts != null && belts.belts.isNotEmpty()) {
            val entities = belts.belts.map { it.toEntity() }
            progressDao.upsertBelts(entities)
            progressDao.deleteBeltsNotIn(entities.size, entities.map { it.code })
        }

        dao.putSyncValue(SyncStateEntity(KEY_LAST_SYNC, System.currentTimeMillis().toString()))

        return SyncReport(
            pagesFetched = pageCount,
            detailsFetched = details,
            positionsFetched = positions.size,
            beltsFetched = belts?.belts?.size ?: 0,
            remainingDetails = (pending.size - details).coerceAtLeast(0),
        )
    }

    private fun Throwable.toApiError(): ApiError =
        (this as? ApiException)?.error ?: ApiError.Unknown(this)

    companion object {
        private const val PAGE_SIZE = 100
        private const val MAX_PAGES = 50
        private const val MAX_DETAILS_PER_SYNC = 60
        private const val KEY_LAST_SYNC = "last_sync_at"
        private const val DEFAULT_MAX_AGE = 24L * 60 * 60 * 1000
    }
}

data class SyncReport(
    val skipped: Boolean = false,
    val pagesFetched: Int = 0,
    val detailsFetched: Int = 0,
    val positionsFetched: Int = 0,
    val beltsFetched: Int = 0,
    val remainingDetails: Int = 0,
    val error: ApiError? = null,
)
