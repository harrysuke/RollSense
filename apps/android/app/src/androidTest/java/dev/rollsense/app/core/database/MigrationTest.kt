package dev.rollsense.app.core.database

import androidx.room.testing.MigrationTestHelper
import androidx.sqlite.db.SupportSQLiteDatabase
import androidx.sqlite.db.framework.FrameworkSQLiteOpenHelperFactory
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import java.io.IOException
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * The v1 → v2 migration.
 *
 * The catalogue tables are a cache and could be rebuilt, but the progress
 * tables hold the learner's marks. The migration therefore has to be exact:
 * `runMigrationsAndValidate` compares the migrated database against the
 * exported v2 schema, so a typo in the hand-written DDL fails the test rather
 * than a user's device.
 */
@RunWith(AndroidJUnit4::class)
class MigrationTest {

    @get:Rule
    val helper: MigrationTestHelper = MigrationTestHelper(
        InstrumentationRegistry.getInstrumentation(),
        RollSenseDatabase::class.java,
        emptyList(),
        FrameworkSQLiteOpenHelperFactory(),
    )

    @Test
    @Throws(IOException::class)
    fun migrateFrom1To2_keepsTheCatalogueAndAddsTheProgressTables() {
        // --- a v1 database with a cached technique in it --------------------
        helper.createDatabase(TEST_DB, 1).apply {
            execSQL(
                """
                INSERT INTO techniques (
                    id, slug, name, summary, descriptionMd, difficulty, riskLevel,
                    beltCategory, stylesCsv, mechanicsCsv, updatedAt, detailFetchedAt
                ) VALUES (
                    'tech-1', 'armbar', 'Armbar', 'A finish from guard', '', 'UNKNOWN',
                    'UNKNOWN', 'WHITE', 'Gi', '', '2026-12-01', NULL
                )
                """.trimIndent(),
            )
            execSQL(
                """
                INSERT INTO sync_state (key, value) VALUES ('last_sync_at', '1700000000000')
                """.trimIndent(),
            )
            close()
        }

        // --- migrate, validating the result against the exported v2 schema --
        val db: SupportSQLiteDatabase = helper.runMigrationsAndValidate(
            TEST_DB,
            2,
            true,
            Migrations.MIGRATION_1_2,
        )

        // The cached catalogue survived.
        db.query("SELECT slug, name FROM techniques WHERE id = 'tech-1'").use { cursor ->
            assertTrue("the cached technique row was lost", cursor.moveToFirst())
            assertEquals("armbar", cursor.getString(0))
            assertEquals("Armbar", cursor.getString(1))
        }

        // So did the sync bookkeeping.
        db.query("SELECT value FROM sync_state WHERE key = 'last_sync_at'").use { cursor ->
            assertTrue(cursor.moveToFirst())
            assertEquals("1700000000000", cursor.getString(0))
        }

        // The three new tables exist and start empty.
        assertEquals(0, countRows(db, "belts"))
        assertEquals(0, countRows(db, "technique_progress"))
        assertEquals(0, countRows(db, "progress_activity"))

        db.close()
    }

    @Test
    @Throws(IOException::class)
    fun theNewTablesAcceptRows() {
        val db = helper.runMigrationsAndValidate(TEST_DB, 2, true, Migrations.MIGRATION_1_2)

        db.execSQL("INSERT INTO belts (code, name, orderIndex, count) VALUES ('BLUE', 'Blue', 2, 42)")
        db.execSQL(
            """
            INSERT INTO technique_progress (slug, state, belt, markedAt, updatedAt)
            VALUES ('armbar', 'LEARNED', 'BLUE', 20159, 1700000000000)
            """.trimIndent(),
        )
        db.execSQL("INSERT INTO progress_activity (day, marks) VALUES (20159, 1)")

        assertEquals(1, countRows(db, "belts"))
        assertEquals(1, countRows(db, "technique_progress"))
        assertEquals(1, countRows(db, "progress_activity"))

        db.query("SELECT state, belt, markedAt FROM technique_progress WHERE slug = 'armbar'").use { cursor ->
            assertTrue(cursor.moveToFirst())
            assertEquals("LEARNED", cursor.getString(0))
            assertEquals("BLUE", cursor.getString(1))
            assertEquals(20159, cursor.getInt(2))
        }

        db.close()
    }

    private fun countRows(db: SupportSQLiteDatabase, table: String): Int =
        db.query("SELECT COUNT(*) FROM $table").use { cursor ->
            cursor.moveToFirst()
            cursor.getInt(0)
        }

    companion object {
        private const val TEST_DB = "migration-test.db"
    }
}
