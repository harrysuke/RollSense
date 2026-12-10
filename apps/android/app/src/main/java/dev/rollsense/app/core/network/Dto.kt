package dev.rollsense.app.core.network

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

/**
 * Wire shapes. These mirror the FastAPI responses exactly (snake_case, nullable
 * where the server may omit). Enum-like fields stay `String` here and are parsed
 * tolerantly in the mappers, so an unknown server value degrades to UNKNOWN
 * instead of throwing during deserialisation.
 */

@Serializable
data class TechniqueListItemDto(
    val id: String,
    val slug: String,
    val name: String,
    val summary: String = "",
    val difficulty: String? = null,
    @SerialName("belt_category") val beltCategory: String? = null,
    val status: String? = null,
    @SerialName("updated_at") val updatedAt: String = "",
)

@Serializable
data class TechniquePageDto(
    val techniques: List<TechniqueListItemDto> = emptyList(),
    @SerialName("next_cursor") val nextCursor: String? = null,
    @SerialName("has_more") val hasMore: Boolean = false,
    val total: Int = 0,
)

@Serializable
data class AliasDto(
    val text: String,
    val language: String = "en",
    val style: String = "ANY",
)

@Serializable
data class StepDto(
    val ordinal: Int,
    @SerialName("text_md") val textMd: String,
)

@Serializable
data class TransitionDto(
    val id: String,
    val from: String,
    val to: String,
    @SerialName("from_name") val fromName: String,
    @SerialName("to_name") val toName: String,
    val type: String,
    val notes: String? = null,
)

@Serializable
data class VideoDto(
    val provider: String = "YOUTUBE",
    @SerialName("external_id") val externalId: String,
    val title: String = "",
    @SerialName("channel_name") val channelName: String = "",
    @SerialName("start_seconds") val startSeconds: Int = 0,
    @SerialName("duration_seconds") val durationSeconds: Int? = null,
    val language: String? = null,
    @SerialName("thumbnail_url") val thumbnailUrl: String? = null,
    @SerialName("is_primary") val isPrimary: Boolean = false,
)

@Serializable
data class TechniqueLinkDto(
    val slug: String,
    val name: String,
    val relation: String,
    val weight: Double = 1.0,
)

@Serializable
data class RuleSetDto(
    val code: String,
    val legality: String,
    @SerialName("min_belt") val minBelt: String? = null,
    val notes: String? = null,
)

@Serializable
data class TechniqueDto(
    val id: String,
    val slug: String,
    val name: String,
    val summary: String = "",
    @SerialName("description_md") val descriptionMd: String = "",
    val difficulty: String? = null,
    @SerialName("belt_category") val beltCategory: String? = null,
    @SerialName("risk_level") val riskLevel: String? = null,
    val status: String? = null,
    val aliases: List<AliasDto> = emptyList(),
    val styles: List<String> = emptyList(),
    val mechanics: List<String> = emptyList(),
    val steps: List<StepDto> = emptyList(),
    val transitions: List<TransitionDto> = emptyList(),
    val videos: List<VideoDto> = emptyList(),
    val links: List<TechniqueLinkDto> = emptyList(),
    @SerialName("rule_sets") val ruleSets: List<RuleSetDto> = emptyList(),
    @SerialName("updated_at") val updatedAt: String = "",
)

@Serializable
data class TransitionCountsDto(
    @SerialName("in") val incoming: Int = 0,
    @SerialName("out") val outgoing: Int = 0,
)

@Serializable
data class PositionDto(
    val id: String,
    val slug: String,
    val name: String,
    val category: String = "OTHER",
    val context: String = "BOTH",
    val description: String = "",
    @SerialName("transition_counts") val counts: TransitionCountsDto = TransitionCountsDto(),
)

@Serializable
data class PositionPageDto(
    val positions: List<PositionDto> = emptyList(),
    @SerialName("next_cursor") val nextCursor: String? = null,
    @SerialName("has_more") val hasMore: Boolean = false,
    val total: Int = 0,
)

/**
 * One belt category with the server's canonical technique count.
 *
 * The server sends `code`, `order` and `count`. It does **not** send a display
 * name, so the client derives one from the code. The `techniques` preview
 * array is ignored — the client never asks for a preview and never needs one.
 */
@Serializable
data class BeltDto(
    val code: String,
    val order: Int = 0,
    val count: Int = 0,
)

@Serializable
data class BeltsResponseDto(
    val belts: List<BeltDto> = emptyList(),
    val total: Int = 0,
    /** How the server derived the categories. Kept for the Profile screen. */
    val method: String = "",
)

@Serializable
data class GraphNodeDto(
    val id: String,
    val slug: String,
    val name: String,
    val category: String = "OTHER",
)

@Serializable
data class GraphEdgeDto(
    val id: String,
    val source: String,
    val target: String,
    val type: String,
    @SerialName("technique_slug") val techniqueSlug: String,
    val label: String = "",
)

@Serializable
data class GraphDto(
    val nodes: List<GraphNodeDto> = emptyList(),
    val edges: List<GraphEdgeDto> = emptyList(),
    val truncated: Boolean = false,
)

@Serializable
data class PathStepDto(
    val technique: String,
    @SerialName("technique_slug") val techniqueSlug: String,
    val from: String,
    val to: String,
    val type: String = "TRANSITION",
)

@Serializable
data class PathDto(
    val depth: Int,
    val steps: List<PathStepDto> = emptyList(),
)

@Serializable
data class PathsDto(
    val from: String = "",
    val to: String = "",
    @SerialName("max_hops") val maxHops: Int = 3,
    val paths: List<PathDto> = emptyList(),
)

@Serializable
data class SearchHitDto(
    val id: String,
    val name: String,
    val slug: String,
    val summary: String = "",
    @SerialName("matched_alias") val matchedAlias: String? = null,
    @SerialName("belt_category") val beltCategory: String? = null,
    val score: Int = 0,
)

@Serializable
data class SearchResponseDto(
    val results: List<SearchHitDto> = emptyList(),
    val total: Int = 0,
    val page: Int = 1,
    @SerialName("per_page") val perPage: Int = 20,
    @SerialName("has_more") val hasMore: Boolean = false,
)

@Serializable
data class ErrorBodyDto(
    val code: String = "API_ERROR",
    val message: String = "",
    val retryable: Boolean = false,
)
@Serializable
data class ErrorEnvelopeDto(
    val error: ErrorBodyDto = ErrorBodyDto(),
)

@Serializable
data class GoogleLoginRequestDto(
    @SerialName("id_token") val idToken: String,
)

@Serializable
data class SessionUserDto(
    val id: String,
    val email: String,
    @SerialName("display_name") val displayName: String,
    val role: String,
)

@Serializable
data class GoogleLoginResponseDto(
    @SerialName("access_token") val accessToken: String,
    @SerialName("token_type") val tokenType: String,
    @SerialName("expires_in") val expiresIn: Int,
    val user: SessionUserDto,
)
