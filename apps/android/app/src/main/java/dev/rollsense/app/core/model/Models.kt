package dev.rollsense.app.core.model

/**
 * Domain types. Pure Kotlin: no Android, no Retrofit, no Room.
 *
 * Enum parsing is deliberately tolerant. `docs/api-design.md` §5 states that
 * enum values are append-only and that clients must treat unknown values as
 * OTHER, so a server that adds `CRANK` to transition types must not crash an
 * older build.
 */

enum class Difficulty {
    BEGINNER, INTERMEDIATE, ADVANCED, UNKNOWN;

    companion object {
        fun parse(raw: String?): Difficulty =
            entries.firstOrNull { it.name == raw?.uppercase() } ?: UNKNOWN
    }
}

enum class RiskLevel {
    LOW, MEDIUM, HIGH, UNKNOWN;

    companion object {
        fun parse(raw: String?): RiskLevel =
            entries.firstOrNull { it.name == raw?.uppercase() } ?: UNKNOWN
    }
}

enum class TransitionType {
    SWEEP, PASS, SUBMISSION, ESCAPE, TAKEDOWN, THROW, RECOVERY, TRANSITION, PIN, UNKNOWN;

    companion object {
        fun parse(raw: String?): TransitionType =
            entries.firstOrNull { it.name == raw?.uppercase() } ?: UNKNOWN
    }
}

enum class Belt {
    WHITE, BLUE, PURPLE, BROWN, BLACK, RED, UNKNOWN;

    companion object {
        fun parse(raw: String?): Belt =
            entries.firstOrNull { it.name == raw?.uppercase() } ?: UNKNOWN
    }
}

enum class Legality {
    LEGAL, RESTRICTED, ILLEGAL, UNKNOWN;

    companion object {
        fun parse(raw: String?): Legality =
            entries.firstOrNull { it.name == raw?.uppercase() } ?: UNKNOWN
    }
}

data class Alias(
    val text: String,
    val language: String,
    val style: String,
)

data class Step(
    val ordinal: Int,
    val textMd: String,
)

data class Transition(
    val id: String,
    val fromSlug: String,
    val toSlug: String,
    val fromName: String,
    val toName: String,
    val type: TransitionType,
    val notes: String?,
)

data class VideoRef(
    val externalId: String,
    val title: String,
    val channelName: String,
    val startSeconds: Int,
    val durationSeconds: Int?,
    val thumbnailUrl: String?,
    val isPrimary: Boolean,
) {
    /** Deep link that opens the YouTube app at the reviewed timestamp. */
    fun watchUrl(): String = "https://www.youtube.com/watch?v=$externalId&t=${startSeconds}s"
}

data class TechniqueLink(
    val slug: String,
    val name: String,
    val relation: String,
    val weight: Double,
)

data class RuleSetLegality(
    val code: String,
    val legality: Legality,
    val minBelt: Belt,
    val notes: String?,
)

data class Technique(
    val id: String,
    val slug: String,
    val name: String,
    val summary: String,
    val descriptionMd: String,
    val difficulty: Difficulty,
    val riskLevel: RiskLevel,
    val beltCategory: Belt,
    val aliases: List<Alias>,
    val styles: List<String>,
    val mechanics: List<String>,
    val steps: List<Step>,
    val transitions: List<Transition>,
    val videos: List<VideoRef>,
    val links: List<TechniqueLink>,
    val ruleSets: List<RuleSetLegality>,
    val updatedAt: String,
)

/** A catalogue row that has not had its detail payload fetched yet. */
data class TechniqueStub(
    val id: String,
    val slug: String,
    val name: String,
    val summary: String,
    val difficulty: Difficulty,
    val beltCategory: Belt,
    val updatedAt: String,
)

data class Position(
    val id: String,
    val slug: String,
    val name: String,
    val category: String,
    val context: String,
    val description: String,
    val incoming: Int,
    val outgoing: Int,
)

data class SearchHit(
    val id: String,
    val slug: String,
    val name: String,
    val summary: String,
    val matchedAlias: String?,
    val beltCategory: Belt,
    val score: Int,
)

data class GraphNode(
    val id: String,
    val slug: String,
    val name: String,
    val category: String,
)

data class GraphEdge(
    val id: String,
    val source: String,
    val target: String,
    val type: TransitionType,
    val techniqueSlug: String,
    val label: String,
)

data class Graph(
    val nodes: List<GraphNode>,
    val edges: List<GraphEdge>,
    val truncated: Boolean,
)

data class PathStep(
    val technique: String,
    val techniqueSlug: String,
    val from: String,
    val to: String,
    val type: TransitionType,
)

data class Route(
    val depth: Int,
    val steps: List<PathStep>,
)

/** Failure taxonomy shared by every screen. `retryable` drives the UI affordance. */
sealed interface ApiError {
    val message: String
    val retryable: Boolean

    data class Network(val cause: Throwable) : ApiError {
        override val message: String = "No connection"
        override val retryable: Boolean = true
    }

    data class Http(
        val status: Int,
        val code: String,
        override val message: String,
        override val retryable: Boolean,
    ) : ApiError

    data class Unknown(val cause: Throwable) : ApiError {
        override val message: String = "Something went wrong"
        override val retryable: Boolean = true
    }
}
