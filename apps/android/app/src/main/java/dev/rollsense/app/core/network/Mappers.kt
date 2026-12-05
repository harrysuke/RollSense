package dev.rollsense.app.core.network

import dev.rollsense.app.core.model.Alias
import dev.rollsense.app.core.model.Belt
import dev.rollsense.app.core.model.Difficulty
import dev.rollsense.app.core.model.Graph
import dev.rollsense.app.core.model.GraphEdge
import dev.rollsense.app.core.model.GraphNode
import dev.rollsense.app.core.model.Legality
import dev.rollsense.app.core.model.PathStep
import dev.rollsense.app.core.model.Position
import dev.rollsense.app.core.model.RiskLevel
import dev.rollsense.app.core.model.Route
import dev.rollsense.app.core.model.RuleSetLegality
import dev.rollsense.app.core.model.SearchHit
import dev.rollsense.app.core.model.Step
import dev.rollsense.app.core.model.Technique
import dev.rollsense.app.core.model.TechniqueLink
import dev.rollsense.app.core.model.TechniqueStub
import dev.rollsense.app.core.model.Transition
import dev.rollsense.app.core.model.TransitionType
import dev.rollsense.app.core.model.VideoRef

/** DTO → domain. Every enum goes through a tolerant parser; nothing here throws. */

fun TechniqueDto.toDomain(): Technique = Technique(
    id = id,
    slug = slug,
    name = name,
    summary = summary,
    descriptionMd = descriptionMd,
    difficulty = Difficulty.parse(difficulty),
    riskLevel = RiskLevel.parse(riskLevel),
    beltCategory = Belt.parse(beltCategory),
    aliases = aliases.map { Alias(it.text, it.language, it.style) },
    styles = styles,
    mechanics = mechanics,
    steps = steps.map { Step(it.ordinal, it.textMd) },
    transitions = transitions.map {
        Transition(
            id = it.id,
            fromSlug = it.from,
            toSlug = it.to,
            fromName = it.fromName,
            toName = it.toName,
            type = TransitionType.parse(it.type),
            notes = it.notes,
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
    links = links.map { TechniqueLink(it.slug, it.name, it.relation, it.weight) },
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

fun TechniqueListItemDto.toStub(): TechniqueStub = TechniqueStub(
    id = id,
    slug = slug,
    name = name,
    summary = summary,
    difficulty = Difficulty.parse(difficulty),
    beltCategory = Belt.parse(beltCategory),
    updatedAt = updatedAt,
)

fun PositionDto.toDomain(): Position = Position(
    id = id,
    slug = slug,
    name = name,
    category = category,
    context = context,
    description = description,
    incoming = counts.incoming,
    outgoing = counts.outgoing,
)

fun GraphDto.toDomain(): Graph = Graph(
    nodes = nodes.map { GraphNode(it.id, it.slug, it.name, it.category) },
    edges = edges.map {
        GraphEdge(
            id = it.id,
            source = it.source,
            target = it.target,
            type = TransitionType.parse(it.type),
            techniqueSlug = it.techniqueSlug,
            label = it.label,
        )
    },
    truncated = truncated,
)

fun SearchHitDto.toDomain(): SearchHit = SearchHit(
    id = id,
    slug = slug,
    name = name,
    summary = summary,
    matchedAlias = matchedAlias,
    beltCategory = Belt.parse(beltCategory),
    score = score,
)

fun PathsDto.toRoutes(): List<Route> = paths.map { path ->
    Route(
        depth = path.depth,
        steps = path.steps.map {
            PathStep(
                technique = it.technique,
                techniqueSlug = it.techniqueSlug,
                from = it.from,
                to = it.to,
                type = TransitionType.parse(it.type),
            )
        },
    )
}
