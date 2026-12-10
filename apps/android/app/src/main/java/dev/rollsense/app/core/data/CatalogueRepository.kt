package dev.rollsense.app.core.data

import androidx.room.withTransaction
import dev.rollsense.app.core.database.CatalogueDao
import dev.rollsense.app.core.database.RollSenseDatabase
import dev.rollsense.app.core.database.TechniqueEntity
import dev.rollsense.app.core.model.Belt
import dev.rollsense.app.core.model.Graph
import dev.rollsense.app.core.model.GraphEdge
import dev.rollsense.app.core.model.GraphNode
import dev.rollsense.app.core.model.Position
import dev.rollsense.app.core.model.Route
import dev.rollsense.app.core.model.SearchHit
import dev.rollsense.app.core.model.Technique
import dev.rollsense.app.core.model.TechniqueLink
import dev.rollsense.app.core.model.TechniqueStub
import dev.rollsense.app.core.model.TransitionType
import dev.rollsense.app.core.network.RollSenseApi
import dev.rollsense.app.core.network.apiCall
import dev.rollsense.app.core.network.toDomain
import dev.rollsense.app.core.network.toRoutes
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import javax.inject.Inject
import javax.inject.Singleton

enum class SearchSource { REMOTE, LOCAL }

data class SearchOutcome(
    val hits: List<SearchHit>,
    val source: SearchSource,
)

/**
 * The single source of truth for catalogue reads. Screens observe the database;
 * the network only writes into it. `refresh*` methods are the only entry points
 * that touch the API from the UI layer's perspective.
 */
@Singleton
class CatalogueRepository @Inject constructor(
    private val api: RollSenseApi,
    private val dao: CatalogueDao,
    private val db: RollSenseDatabase,
) {

    fun observeCatalogue(): Flow<List<TechniqueStub>> =
        dao.observeTechniques().map { rows -> rows.map(TechniqueEntity::toStub) }

    fun observeTechnique(slug: String): Flow<Technique?> =
        dao.observeTechnique(slug).map { entity -> entity?.let { assemble(it) } }

    fun observePositions(): Flow<List<Position>> =
        dao.observePositions().map { rows ->
            rows.map {
                Position(
                    id = it.id,
                    slug = it.slug,
                    name = it.name,
                    category = it.category,
                    context = it.context,
                    description = it.description,
                    incoming = it.incoming,
                    outgoing = it.outgoing,
                )
            }
        }

    /** One position, or null when the slug is unknown to this device. */
    fun observePosition(slug: String): Flow<Position?> =
        dao.observePosition(slug).map { entity ->
            entity?.let {
                Position(
                    id = it.id,
                    slug = it.slug,
                    name = it.name,
                    category = it.category,
                    context = it.context,
                    description = it.description,
                    incoming = it.incoming,
                    outgoing = it.outgoing,
                )
            }
        }

    /**
     * The techniques that can be reached *from* one position.
     *
     * Built from the cached transitions, so it is a subset by design — a
     * technique whose detail has never been fetched contributes no edges.
     * The screen labels that rather than pretending the list is complete.
     */
    suspend fun transitionsFrom(slug: String): List<TechniqueLink> {
        val byId = dao.techniques().associateBy { it.id }
        return dao.transitionsFrom(slug).mapNotNull { transition ->
            val owner = byId[transition.techniqueId] ?: return@mapNotNull null
            TechniqueLink(
                slug = owner.slug,
                name = owner.name,
                relation = transition.type,
                weight = 1.0,
            )
        }
    }

    suspend fun techniqueCount(): Int = dao.techniqueCount()

    /** How many techniques can be opened in full without a network. */
    fun observeDetailedCount(): Flow<Int> = dao.observeDetailedCount()

    /** Catalogue rows still missing their detail payload. */
    fun observeUncached(limit: Int = 3): Flow<List<TechniqueStub>> =
        dao.observeUncached(limit).map { rows -> rows.map(TechniqueEntity::toStub) }

    // --- writes -------------------------------------------------------------

    suspend fun persist(technique: Technique) {
        db.withTransaction {
            dao.upsertTechniques(listOf(technique.toEntity()))

            dao.clearAliases(technique.id)
            dao.upsertAliases(technique.toAliasEntities())

            dao.clearSteps(technique.id)
            dao.upsertSteps(technique.toStepEntities())

            dao.clearTransitions(technique.id)
            dao.upsertTransitions(technique.toTransitionEntities())

            dao.clearVideos(technique.id)
            dao.upsertVideos(technique.toVideoEntities())

            dao.clearLinks(technique.id)
            dao.upsertLinks(technique.toLinkEntities())

            dao.clearRuleSets(technique.id)
            dao.upsertRuleSets(technique.toRuleSetEntities())

            dao.deleteFts(technique.id)
            dao.upsertFts(listOf(technique.toFtsEntity()))
        }
    }

    /** Fetches one detail record and stores it. Returns the mapped domain object. */
    suspend fun refreshTechnique(slug: String): Result<Technique> {
        val response = apiCall { api.technique(slug) }
        val dto = response.getOrElse { return Result.failure(it) }
        val technique = dto.toDomain()
        persist(technique)
        return Result.success(technique)
    }

    /** Removes a delisted technique and every child row. */
    suspend fun deleteTechnique(slug: String) {
        db.withTransaction {
            val entity = dao.technique(slug) ?: return@withTransaction
            dao.clearAliases(entity.id)
            dao.clearSteps(entity.id)
            dao.clearTransitions(entity.id)
            dao.clearVideos(entity.id)
            dao.clearLinks(entity.id)
            dao.clearRuleSets(entity.id)
            dao.deleteFts(entity.id)
            dao.deleteTechnique(slug)
        }
    }

    /** Stores the list page as stubs, without touching detail rows already cached. */
    suspend fun persistStubs(rows: List<TechniqueEntity>) {
        // Room's @Upsert replaces the whole row, so a list stub would wipe a
        // cached detail payload. Copy the detail-owned fields forward instead.
        val merged = ArrayList<TechniqueEntity>(rows.size)
        for (stub in rows) {
            val cached = dao.technique(stub.slug)
            merged += if (cached == null) {
                stub
            } else {
                stub.copy(
                    descriptionMd = cached.descriptionMd,
                    riskLevel = cached.riskLevel,
                    stylesCsv = cached.stylesCsv,
                    mechanicsCsv = cached.mechanicsCsv,
                    detailFetchedAt = cached.detailFetchedAt,
                )
            }
        }
        dao.upsertTechniques(merged)
    }

    // --- search -------------------------------------------------------------

    /**
     * Network first, local fallback. The two result sets are never merged: two
     * rankers produce an order nobody can explain, and the local index is a
     * degraded copy by design (see docs/mobile/android-solution.md §6).
     */
    suspend fun search(query: String): SearchOutcome {
        if (query.isBlank()) return SearchOutcome(emptyList(), SearchSource.LOCAL)

        val remote = apiCall { api.search(query.trim()) }
        val hits = remote.getOrNull()?.results
        if (hits != null) {
            return SearchOutcome(hits.map { it.toDomain() }, SearchSource.REMOTE)
        }
        return SearchOutcome(localSearch(query), SearchSource.LOCAL)
    }

    private suspend fun localSearch(query: String, limit: Int = 30): List<SearchHit> {
        val ftsQuery = SearchText.ftsQuery(query)
        val rows = if (ftsQuery != null) {
            runCatching { dao.searchFts(ftsQuery, limit) }.getOrDefault(emptyList())
        } else {
            emptyList()
        }
        val effective = rows.ifEmpty {
            // FTS has no token for a 1–2 character query, and MATCH would throw.
            runCatching { dao.searchLike(SearchText.fold(query), limit) }.getOrDefault(emptyList())
        }
        return effective.map {
            SearchHit(
                id = it.id,
                slug = it.slug,
                name = it.name,
                summary = it.summary,
                matchedAlias = null,
                beltCategory = Belt.parse(it.beltCategory),
                score = 0,
            )
        }
    }

    // --- graph --------------------------------------------------------------

    suspend fun graph(fromSlug: String, depth: Int = 2): Result<Graph> {
        val remote = apiCall { api.graph(from = fromSlug, depth = depth.coerceIn(1, 5)) }
        remote.getOrNull()?.let { return Result.success(it.toDomain()) }
        return Result.success(localGraph(fromSlug, depth))
    }

    // --- routes -------------------------------------------------------------

    /**
     * Reviewed routes between two positions, shortest first. Unlike the graph
     * this has no offline fallback: a locally assembled path would be a guess
     * over a partial edge set, and a wrong route is worse than no route.
     */
    suspend fun paths(fromSlug: String, toSlug: String, maxHops: Int = 3): Result<List<Route>> {
        val remote = apiCall { api.paths(from = fromSlug, to = toSlug, maxHops = maxHops.coerceIn(1, 5)) }
        return remote.map { it.toRoutes() }
    }

    /**
     * Offline graph built from cached transitions. It is intentionally a subset:
     * only edges belonging to techniques whose detail has been fetched exist
     * locally. The UI labels this state rather than pretending it is complete.
     */
    private suspend fun localGraph(fromSlug: String, depth: Int): Graph {
        val positions = dao.positions().associateBy { it.slug }
        // The server's graph payload names each edge with the technique that
        // produced it. Resolving that from the local cache keeps the offline
        // graph just as linkable as the online one (review finding F7).
        val techniqueById = dao.techniques().associateBy { it.id }
        val bySource = dao.allTransitions().groupBy { it.fromSlug }

        val nodes = LinkedHashMap<String, GraphNode>()
        val edges = LinkedHashMap<String, GraphEdge>()

        fun nodeFor(slug: String): GraphNode = nodes.getOrPut(slug) {
            val position = positions[slug]
            GraphNode(
                id = slug,
                slug = slug,
                name = position?.name ?: slug.replace('-', ' '),
                category = position?.category ?: "OTHER",
            )
        }

        var frontier = listOf(fromSlug)
        val visited = mutableSetOf(fromSlug)
        var hop = 0

        while (frontier.isNotEmpty() && hop < depth.coerceIn(1, 5)) {
            val next = mutableListOf<String>()
            for (slug in frontier) {
                for (transition in bySource[slug].orEmpty()) {
                    val owner = techniqueById[transition.techniqueId]
                    edges[transition.id] = GraphEdge(
                        id = transition.id,
                        source = transition.fromSlug,
                        target = transition.toSlug,
                        type = TransitionType.parse(transition.type),
                        techniqueSlug = owner?.slug ?: "",
                        label = owner?.name ?: transition.fromName,
                    )
                    nodeFor(transition.fromSlug)
                    nodeFor(transition.toSlug)
                    if (visited.add(transition.toSlug)) next += transition.toSlug
                }
            }
            frontier = next
            hop++
        }

        return Graph(
            nodes = nodes.values.toList(),
            edges = edges.values.toList(),
            truncated = nodes.size >= 200 || edges.size >= 400,
        )
    }

    private suspend fun assemble(entity: TechniqueEntity): Technique = entity.assemble(
        aliases = dao.aliases(entity.id),
        steps = dao.steps(entity.id),
        transitions = dao.transitions(entity.id),
        videos = dao.videos(entity.id),
        links = dao.links(entity.id),
        ruleSets = dao.ruleSets(entity.id),
    )
}
