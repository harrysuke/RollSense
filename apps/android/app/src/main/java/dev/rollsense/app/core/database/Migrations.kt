package dev.rollsense.app.core.database

import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase

/**
 * Schema history.
 *
 * The first migration exists because the database now holds **user data**, not
 * only a rebuildable cache. The previous builder used
 * `fallbackToDestructiveMigration()`, which was correct while the only thing
 * in the database was a cache of the server's catalogue — but it would now
 * delete a learner's marks. Destructive fallback is therefore removed: an
 * unhandled version throws instead, and a loud failure is the right failure
 * for user data (design doc §5.2).
 */
object Migrations {

    /**
     * v1 → v2: adds the three gamification tables.
     *
     * ```
     * belts(code PK, name, orderIndex, count)
     * technique_progress(slug PK, state, belt, markedAt, updatedAt)
     * progress_activity(day PK, marks)
     * ```
     *
     * Nothing else is touched. The catalogue tables are left exactly as they
     * were, so a migrated device keeps its cached techniques, aliases, steps
     * and positions.
     */
    val MIGRATION_1_2 = object : Migration(1, 2) {
        override fun migrate(db: SupportSQLiteDatabase) {
            db.execSQL(
                """
                CREATE TABLE IF NOT EXISTS `belts` (
                    `code` TEXT NOT NULL,
                    `name` TEXT NOT NULL,
                    `orderIndex` INTEGER NOT NULL,
                    `count` INTEGER NOT NULL,
                    PRIMARY KEY(`code`)
                )
                """.trimIndent(),
            )
            db.execSQL(
                """
                CREATE TABLE IF NOT EXISTS `technique_progress` (
                    `slug` TEXT NOT NULL,
                    `state` TEXT NOT NULL,
                    `belt` TEXT NOT NULL,
                    `markedAt` INTEGER NOT NULL,
                    `updatedAt` INTEGER NOT NULL,
                    PRIMARY KEY(`slug`)
                )
                """.trimIndent(),
            )
            db.execSQL(
                """
                CREATE TABLE IF NOT EXISTS `progress_activity` (
                    `day` INTEGER NOT NULL,
                    `marks` INTEGER NOT NULL,
                    PRIMARY KEY(`day`)
                )
                """.trimIndent(),
            )
        }
    }

    /** Every migration, in order. Registered explicitly on the builder. */
    val ALL: Array<Migration> = arrayOf(MIGRATION_1_2)
}
