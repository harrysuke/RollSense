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

/**
 * The server's canonical belt counts, mirrored from `GET /v1/belts`.
 *
 * This table exists so that a progress denominator is a fact about the
 * syllabus rather than a function of how much of the catalogue happens to be
 * cached on this device (design doc §3.5, principle G2).
 *
 * The counts are stored, never recomputed: the API's belt derivation is
 * non-obvious — `belts.py` takes the *strictest* minimum belt across IBJJF
 * Gi and No-Gi, falling back to the strictest other rule set — so the client
 * stores what the server says.
 */
@Entity(tableName = "belts")
data class BeltEntity(
    @PrimaryKey val code: String,
    val name: String,
    val orderIndex: Int,
    val count: Int,
)

/**
 * One marked technique.
 *
 * Keyed by **slug**, not by the server's row id, and deliberately carries no
 * foreign key to `techniques`: a foreign key would cascade-delete a learner's
 * history when a technique is delisted, and would break at the sync boundary.
 * Slug-keyed rows with no FK survive a catalogue re-sync (principle G4).
 *
 * [belt] is captured at mark time so a server-side rule-set correction cannot
 * silently move a learner's history between belts.
 *
 * [markedAt] is an epoch **day** index, so streak arithmetic is integer
 * comparison and no clock is read at render time (principle G5).
 */
@Entity(tableName = "technique_progress")
data class TechniqueProgressEntity(
    @PrimaryKey val slug: String,
    val state: String,
    val belt: String,
    val markedAt: Int,
    val updatedAt: Long,
)

/**
 * One row per calendar day on which the learner marked something.
 *
 * The counter, rather than a flag, is what makes the streak reversible:
 * unmarking the last technique of a day decrements the counter to zero and
 * the day disappears from the history, so XP and streak revert together
 * (principle G6).
 */
@Entity(tableName = "progress_activity")
data class ProgressActivityEntity(
    @PrimaryKey val day: Int,
    val marks: Int,
)
