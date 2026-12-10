package dev.rollsense.app.core.data

import dev.rollsense.app.core.database.AliasEntity
import dev.rollsense.app.core.database.BeltEntity
import dev.rollsense.app.core.database.LinkEntity
import dev.rollsense.app.core.database.RuleSetEntity
import dev.rollsense.app.core.database.StepEntity
import dev.rollsense.app.core.database.TechniqueEntity
import dev.rollsense.app.core.database.TechniqueFtsEntity
import dev.rollsense.app.core.database.TechniqueProgressEntity
import dev.rollsense.app.core.database.TransitionEntity
import dev.rollsense.app.core.database.VideoEntity
import dev.rollsense.app.core.model.Alias
import dev.rollsense.app.core.model.Belt
import dev.rollsense.app.core.model.BeltTotal
import dev.rollsense.app.core.model.Difficulty
import dev.rollsense.app.core.model.LearningState
import dev.rollsense.app.core.model.Legality
import dev.rollsense.app.core.model.RiskLevel
import dev.rollsense.app.core.model.RuleSetLegality
import dev.rollsense.app.core.model.Step
import dev.rollsense.app.core.model.Technique
import dev.rollsense.app.core.model.TechniqueLink
import dev.rollsense.app.core.model.TechniqueProgress
import dev.rollsense.app.core.model.TechniqueStub
import dev.rollsense.app.core.model.Transition
import dev.rollsense.app.core.model.TransitionType
import dev.rollsense.app.core.model.VideoRef
import dev.rollsense.app.core.network.BeltDto
import java.text.Normalizer
import java.util.Locale

/**
 * Entity ↔ domain mapping, plus the one piece of text handling that has to agree
 * with the server: folding. The API normalises aliases with `alias_key`/`fold`
 * in `database.py`; we reproduce the observable part (case + diacritics) so that
 * "juji gatame" and "Jūji-gatame" land on the same row offline.
 */

object SearchText {

    private val marks = Regex("\\p{M}+")
    private val nonWord = Regex("[^a-z0-9 ]+")

    fun fold(raw: String): String {
        val decomposed = Normalizer.normalize(raw, Normalizer.Form.NFD)
        return decomposed
            .replace(marks, "")
            .lowercase(Locale.ROOT)
            .replace("-", " ")
            .replace(nonWord, " ")
            .replace(Regex("\\s+"), " ")
            .trim()
    }

    /**
     * FTS4 query: every token must match, the last one as a prefix, so results
     * appear while typing. Returns null when the query has no usable token —
     * the caller then falls back to a LIKE scan.
     */
    fun ftsQuery(raw: String): String? {
        val tokens = fold(raw).split(' ').filter { it.isNotBlank() }
        if (tokens.isEmpty()) return null
        return tokens.mapIndexed { index, token ->
            if (index == tokens.lastIndex) "$token*" else token
        }.joinToString(" AND ")
    }
}

fun TechniqueEntity.toStub(): TechniqueStub = TechniqueStub(
    id = id,
    slug = slug,
    name = name,
    summary = summary,
    difficulty = Difficulty.parse(difficulty),
    beltCategory = Belt.parse(beltCategory),
    updatedAt = updatedAt,
)

fun Technique.toEntity(detailFetchedAt: Long = System.currentTimeMillis()): TechniqueEntity =
    TechniqueEntity(
        id = id,
        slug = slug,
        name = name,
        summary = summary,
        descriptionMd = descriptionMd,
        difficulty = difficulty.name,
        riskLevel = riskLevel.name,
        beltCategory = beltCategory.name,
        stylesCsv = styles.joinToString(","),
        mechanicsCsv = mechanics.joinToString(","),
        updatedAt = updatedAt,
        detailFetchedAt = detailFetchedAt,
    )

fun Technique.toAliasEntities(): List<AliasEntity> =
    aliases.map { AliasEntity(id, it.text, it.language, it.style) }

fun Technique.toStepEntities(): List<StepEntity> = steps.map { StepEntity(id, it.ordinal, it.textMd) }

fun Technique.toTransitionEntities(): List<TransitionEntity> = transitions.map {
    TransitionEntity(
        id = it.id,
        techniqueId = id,
        fromSlug = it.fromSlug,
        toSlug = it.toSlug,
        fromName = it.fromName,
        toName = it.toName,
        type = it.type.name,
    )
}

fun Technique.toVideoEntities(): List<VideoEntity> = videos.map {
    VideoEntity(
        techniqueId = id,
        externalId = it.externalId,
        title = it.title,
        channelName = it.channelName,
        startSeconds = it.startSeconds,
        durationSeconds = it.durationSeconds,
        thumbnailUrl = it.thumbnailUrl,
        isPrimary = it.isPrimary,
    )
}

fun Technique.toLinkEntities(): List<LinkEntity> = links.map {
    LinkEntity(id, it.slug, it.name, it.relation, it.weight)
}

fun Technique.toRuleSetEntities(): List<RuleSetEntity> = ruleSets.map {
    RuleSetEntity(id, it.code, it.legality.name, it.minBelt.name, it.notes)
}

/**
 * The FTS row for one technique.
 *
 * The text is **folded** on the way in, not just on the way out. The FTS4
 * tokenizer is `simple`, which lowercases ASCII but keeps diacritics, so an
 * index holding "Jūji-gatame" would never match the folded query "juji" that
 * [SearchText.ftsQuery] produces. Folding at write time makes the two sides
 * agree regardless of the tokenizer, and the row is never displayed — it is
 * only ever matched against — so pre-normalising it costs nothing.
 *
 * Review finding F4.
 */
fun Technique.toFtsEntity(): TechniqueFtsEntity = TechniqueFtsEntity(
    techniqueId = id,
    name = SearchText.fold(name),
    aliases = SearchText.fold(aliases.joinToString(" ") { it.text }),
    summary = SearchText.fold(summary),
)

/** A belt row as the server publishes it. */
fun BeltDto.toEntity(): BeltEntity = BeltEntity(
    code = code.uppercase(),
    name = code.lowercase().replaceFirstChar { it.uppercase() },
    orderIndex = order,
    count = count,
)

/** A belt row as the engine consumes it. */
fun BeltEntity.toTotal(): BeltTotal = BeltTotal(
    code = Belt.parse(code),
    name = name,
    orderIndex = orderIndex,
    count = count,
)

/** A progress row as the engine consumes it. */
fun TechniqueProgressEntity.toProgress(): TechniqueProgress = TechniqueProgress(
    slug = slug,
    state = LearningState.parse(state),
    belt = Belt.parse(belt),
    markedDay = markedAt,
    updatedAt = updatedAt,
)

fun TechniqueEntity.assemble(
    aliases: List<AliasEntity>,
    steps: List<StepEntity>,
    transitions: List<TransitionEntity>,
    videos: List<VideoEntity>,
    links: List<LinkEntity>,
    ruleSets: List<RuleSetEntity>,
): Technique = Technique(
    id = id,
    slug = slug,
    name = name,
    summary = summary,
    descriptionMd = descriptionMd,
    difficulty = Difficulty.parse(difficulty),
    riskLevel = RiskLevel.parse(riskLevel),
    beltCategory = Belt.parse(beltCategory),
    aliases = aliases.map { Alias(it.text, it.language, it.style) },
    styles = stylesCsv.split(',').filter { it.isNotBlank() },
    mechanics = mechanicsCsv.split(',').filter { it.isNotBlank() },
    steps = steps.map { Step(it.ordinal, it.textMd) },
    transitions = transitions.map {
        Transition(
            id = it.id,
            fromSlug = it.fromSlug,
            toSlug = it.toSlug,
            fromName = it.fromName,
            toName = it.toName,
            type = TransitionType.parse(it.type),
            notes = null,
        )
    },
    videos = videos.map {
        VideoRef(
            externalId = it.externalId,
            title = it.title,
            channelName = it.channelName,
            startSeconds = it.startSeconds,
            durationSeconds = it.durationSeconds,
            thumbnailUrl = it.thumbnailUrl,
            isPrimary = it.isPrimary,
        )
    },
    links = links.map { TechniqueLink(it.targetSlug, it.targetName, it.relation, it.weight) },
    ruleSets = ruleSets.map {
        RuleSetLegality(
            code = it.code,
            legality = Legality.parse(it.legality),
            minBelt = Belt.parse(it.minBelt),
            notes = it.notes,
        )
    },
    updatedAt = updatedAt,
)
