package dev.rollsense.app.core.database

import androidx.room.ColumnInfo
import androidx.room.Entity
import androidx.room.Fts4
import androidx.room.Index
import androidx.room.PrimaryKey

/**
 * Cache schema. The local database is the read model for every screen
 * (design principle P9): the network fills it, the UI observes it.
 *
 * Lists (styles, mechanics) are stored as comma-separated text because they are
 * only ever rendered, never queried. Anything that is filtered on — belt, style,
 * alias — gets its own column or table.
 */

@Entity(tableName = "techniques", indices = [Index("slug", unique = true)])
data class TechniqueEntity(
    @PrimaryKey val id: String,
    val slug: String,
    val name: String,
    val summary: String = "",
    val descriptionMd: String = "",
    val difficulty: String = "UNKNOWN",
    val riskLevel: String = "UNKNOWN",
    val beltCategory: String = "UNKNOWN",
    val stylesCsv: String = "",
    val mechanicsCsv: String = "",
    val updatedAt: String = "",
    /** null = only the list row is cached; detail sections are missing offline. */
    val detailFetchedAt: Long? = null,
)

@Entity(tableName = "technique_aliases", primaryKeys = ["techniqueId", "text", "language", "style"])
data class AliasEntity(
    val techniqueId: String,
    val text: String,
    val language: String,
    val style: String,
)

@Entity(tableName = "steps", primaryKeys = ["techniqueId", "ordinal"])
data class StepEntity(
    val techniqueId: String,
    val ordinal: Int,
    val textMd: String,
)

@Entity(tableName = "transitions")
data class TransitionEntity(
    @PrimaryKey val id: String,
    val techniqueId: String,
    val fromSlug: String,
    val toSlug: String,
    val fromName: String,
    val toName: String,
    val type: String,
)

@Entity(tableName = "videos", primaryKeys = ["techniqueId", "externalId"])
data class VideoEntity(
    val techniqueId: String,
    val externalId: String,
    val title: String,
    val channelName: String,
    val startSeconds: Int,
    val durationSeconds: Int?,
    val thumbnailUrl: String?,
    val isPrimary: Boolean,
)

@Entity(tableName = "technique_links", primaryKeys = ["techniqueId", "targetSlug"])
data class LinkEntity(
    val techniqueId: String,
    val targetSlug: String,
    val targetName: String,
    val relation: String,
    val weight: Double,
)

@Entity(tableName = "rule_sets", primaryKeys = ["techniqueId", "code"])
data class RuleSetEntity(
    val techniqueId: String,
    val code: String,
    val legality: String,
    val minBelt: String,
    val notes: String?,
)

@Entity(tableName = "positions", indices = [Index("slug", unique = true)])
data class PositionEntity(
    @PrimaryKey val id: String,
    val slug: String,
    val name: String,
    val category: String,
    val context: String,
    val description: String,
    val incoming: Int,
    val outgoing: Int,
)

@Fts4
@Entity(tableName = "technique_fts")
data class TechniqueFtsEntity(
    @PrimaryKey
    @ColumnInfo(name = "rowid")
    val rowId: Int = 0,
    val techniqueId: String,
    val name: String,
    val aliases: String,
    val summary: String,
)

@Entity(tableName = "sync_state")
data class SyncStateEntity(
    @PrimaryKey val key: String,
    val value: String,
)
