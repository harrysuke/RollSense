package dev.rollsense.app.core.network

import kotlinx.coroutines.CancellationException
import kotlinx.serialization.decodeFromString
import kotlinx.serialization.json.Json
import retrofit2.HttpException
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query
import java.io.IOException

val ApiJson: Json = Json {
    ignoreUnknownKeys = true
    explicitNulls = false
    coerceInputValues = true
}

/** Carries a mapped [dev.rollsense.app.core.model.ApiError] through `Result`. */
class ApiException(val error: dev.rollsense.app.core.model.ApiError) : Exception(error.message)

interface RollSenseApi {

    @GET("v1/techniques")
    suspend fun techniques(
        @Query("limit") limit: Int = 100,
        @Query("cursor") cursor: String? = null,
    ): TechniquePageDto

    @GET("v1/techniques/{slug}")
    suspend fun technique(@Path("slug") slug: String): TechniqueDto

    @GET("v1/positions")
    suspend fun positions(
        @Query("limit") limit: Int = 100,
        @Query("cursor") cursor: String? = null,
    ): PositionPageDto

    /**
     * Belt categories with the server's canonical technique counts.
     *
     * This is the syllabus denominator for belt progress. It is deliberately
     * *not* derived on the client: `belts.py` takes the strictest minimum belt
     * across IBJJF Gi and No-Gi, falling back to the strictest other rule set,
     * and that rule is the server's to own (design doc §3.5, principle G2).
     */
    @GET("v1/belts")
    suspend fun belts(@Query("preview") preview: Int = 0): BeltsResponseDto

    @GET("v1/graph")
    suspend fun graph(
        @Query("from") from: String,
        @Query("depth") depth: Int = 2,
        @Query("types") types: String? = null,
    ): GraphDto

    @GET("v1/paths")
    suspend fun paths(
        @Query("from") from: String,
        @Query("to") to: String,
        @Query("max_hops") maxHops: Int = 3,
    ): PathsDto

    @POST("v1/auth/google")
    suspend fun googleLogin(@Body request: GoogleLoginRequestDto): GoogleLoginResponseDto

    @POST("v1/auth/logout")
    suspend fun logout(@Header("Authorization") authorization: String?): Map<String, Boolean>

    @GET("v1/search")
    suspend fun search(
        @Query("q") query: String,
        @Query("page") page: Int = 1,
        @Query("per_page") perPage: Int = 20,
    ): SearchResponseDto
}

/**
 * Converts transport failures into the single error taxonomy the UI understands.
 *
 * Note on 429: `main.py`'s status→code map has no 429 entry, so the server sends
 * `code = "API_ERROR"` for rate limiting. We therefore branch on the HTTP status
 * first, which is why this function does not trust `code` alone.
 */
suspend fun <T> apiCall(block: suspend () -> T): Result<T> = try {
    Result.success(block())
} catch (e: CancellationException) {
    // Debounced searches cancel their job constantly; swallowing cancellation
    // here would break structured concurrency and leak the caller's scope.
    throw e
} catch (e: HttpException) {
    Result.failure(ApiException(e.toApiError()))
} catch (e: IOException) {
    Result.failure(ApiException(dev.rollsense.app.core.model.ApiError.Network(e)))
} catch (e: Exception) {
    Result.failure(ApiException(dev.rollsense.app.core.model.ApiError.Unknown(e)))
}

private fun HttpException.toApiError(): dev.rollsense.app.core.model.ApiError {
    val body = runCatching { response()?.errorBody()?.string() }.getOrNull()
    val envelope = body?.let {
        runCatching { ApiJson.decodeFromString<ErrorEnvelopeDto>(it) }.getOrNull()
    }

    val fallback = when (code()) {
        401 -> "Sign in to continue"
        403 -> "You do not have access to this action"
        404 -> "Not found"
        409 -> "This already exists"
        429 -> "Too many submissions. Try again later."
        else -> "Request failed (${code()})"
    }

    val message = envelope?.error?.message?.takeIf { it.isNotBlank() } ?: fallback
    val retryable = if (code() == 429) false else (envelope?.error?.retryable ?: (code() >= 500))

    return dev.rollsense.app.core.model.ApiError.Http(
        status = code(),
        code = envelope?.error?.code ?: "API_ERROR",
        message = message,
        retryable = retryable,
    )
}
