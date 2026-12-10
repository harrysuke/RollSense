package dev.rollsense.app.core.progress

import dev.rollsense.app.core.model.Belt
import dev.rollsense.app.core.model.BeltTotal
import dev.rollsense.app.core.model.LearningState
import dev.rollsense.app.core.model.TechniqueProgress
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * The gamification rules, tested as pure functions.
 *
 * These are the tests that matter most in this feature: XP and streak
 * arithmetic is where this class of feature usually goes wrong, and because
 * the engine takes `today` as an argument, a test can say "today is day 20,000"
 * and mean it exactly.
 */
class ProgressEngineTest {

    private val today = 20_000

    private fun beltTotal(code: Belt, count: Int, order: Int = 1) =
        BeltTotal(code = code, name = code.name, orderIndex = order, count = count)

    private fun row(
        slug: String,
        state: LearningState,
        belt: Belt = Belt.WHITE,
        markedDay: Int = today,
    ) = TechniqueProgress(
        slug = slug,
        state = state,
        belt = belt,
        markedDay = markedDay,
        updatedAt = 0L,
    )

    // --- the XP curve -------------------------------------------------------

    @Test
    fun `triangular thresholds are exact`() {
        assertEquals(0, ProgressEngine.triangular(0))
        assertEquals(1, ProgressEngine.triangular(1))
        assertEquals(3, ProgressEngine.triangular(2))
        assertEquals(6, ProgressEngine.triangular(3))
        assertEquals(10, ProgressEngine.triangular(4))
    }

    @Test
    fun `level boundaries are exact`() {
        // Level n is reached at triangular(n-1).
        assertEquals(1, ProgressEngine.levelForXp(0))
        assertEquals(2, ProgressEngine.levelForXp(1))
        assertEquals(3, ProgressEngine.levelForXp(3))
        assertEquals(4, ProgressEngine.levelForXp(6))
        assertEquals(5, ProgressEngine.levelForXp(10))
        assertEquals(6, ProgressEngine.levelForXp(15))
    }

    @Test
    fun `level never decreases across the curve`() {
        var previous = 1
        for (xp in 0..500) {
            val level = ProgressEngine.levelForXp(xp)
            assertTrue("level dropped at $xp", level >= previous)
            previous = level
        }
    }

    @Test
    fun `a whole syllabus lands at level 108`() {
        // 234 techniques at 25 XP each is 5850 XP. The triangular curve puts
        // that at triangular(107) = 5778, so level 108.
        val level = ProgressEngine.levelForXp(234 * ProgressEngine.XP_LEARNED)
        assertEquals(108, level)
        assertTrue(ProgressEngine.triangular(107) <= 234 * ProgressEngine.XP_LEARNED)
        assertTrue(234 * ProgressEngine.XP_LEARNED < ProgressEngine.triangular(108))
    }

    @Test
    fun `xp to next level counts down to zero exactly at the boundary`() {
        assertEquals(1, ProgressEngine.xpToNextLevel(0))
        assertEquals(2, ProgressEngine.xpToNextLevel(1))
        assertEquals(3, ProgressEngine.xpToNextLevel(3))
        assertEquals(4, ProgressEngine.xpToNextLevel(6))
        // At a threshold the level has already advanced, so the remaining XP
        // is the gap to the *next* threshold, not zero.
        assertEquals(3, ProgressEngine.xpToNextLevel(3))
    }

    @Test
    fun `xp for each state`() {
        assertEquals(0, ProgressEngine.xpFor(LearningState.NEW))
        assertEquals(10, ProgressEngine.xpFor(LearningState.LEARNING))
        assertEquals(25, ProgressEngine.xpFor(LearningState.LEARNED))
    }

    // --- streaks -------------------------------------------------------------

    @Test
    fun `streak counts today when today is marked`() {
        assertEquals(3, ProgressEngine.streak(setOf(today, today - 1, today - 2), today))
    }

    @Test
    fun `streak survives a morning that has not trained yet`() {
        // The yesterday-grace: today is untouched, but yesterday and the day
        // before are marked.
        assertEquals(2, ProgressEngine.streak(setOf(today - 1, today - 2), today))
    }

    @Test
    fun `streak is zero when nothing is marked`() {
        assertEquals(0, ProgressEngine.streak(emptySet(), today))
    }

    @Test
    fun `streak is zero when the last mark is older than yesterday`() {
        assertEquals(0, ProgressEngine.streak(setOf(today - 2, today - 3), today))
    }

    @Test
    fun `a gap breaks the streak`() {
        assertEquals(1, ProgressEngine.streak(setOf(today, today - 2, today - 3), today))
    }

    @Test
    fun `a single marked day is a streak of one`() {
        assertEquals(1, ProgressEngine.streak(setOf(today), today))
    }

    @Test
    fun `streak arithmetic crosses a leap day without drift`() {
        // 2024-02-29 is day 19782; the day before is 19781 and the day after
        // is 19783. The streak must be contiguous in day indices, not in
        // calendar months.
        val leapDay = 19_782
        assertEquals(3, ProgressEngine.streak(setOf(leapDay, leapDay - 1, leapDay - 2), leapDay))
        assertEquals(2, ProgressEngine.streak(setOf(leapDay - 1, leapDay - 2), leapDay))
        assertEquals(3, ProgressEngine.streak(setOf(leapDay, leapDay + 1, leapDay + 2), leapDay + 2))
    }

    @Test
    fun `streak crosses a month boundary`() {
        // 2025-03-01 is day 20159; 2025-02-28 is 20158.
        val marchFirst = 20_159
        assertEquals(3, ProgressEngine.streak(setOf(marchFirst, marchFirst - 1, marchFirst - 2), marchFirst))
    }

    @Test
    fun `best streak finds the longest historical run`() {
        val days = setOf(1, 2, 3, 10, 11, 20)
        assertEquals(3, ProgressEngine.bestStreak(days))
        assertEquals(0, ProgressEngine.bestStreak(emptySet()))
        assertEquals(1, ProgressEngine.bestStreak(setOf(5)))
    }

    @Test
    fun `best streak is unaffected by where today is`() {
        val days = setOf(today - 10, today - 9, today - 8, today - 2)
        assertEquals(3, ProgressEngine.bestStreak(days))
    }

    // --- derivation ----------------------------------------------------------

    private val belts = listOf(
        beltTotal(Belt.WHITE, 161, order = 1),
        beltTotal(Belt.BLUE, 42, order = 2),
        beltTotal(Belt.PURPLE, 12, order = 3),
        beltTotal(Belt.BROWN, 14, order = 4),
        beltTotal(Belt.BLACK, 5, order = 5),
    )

    @Test
    fun `derive counts learned and learning separately`() {
        val snapshot = ProgressEngine.derive(
            rows = listOf(
                row("a", LearningState.LEARNED),
                row("b", LearningState.LEARNED),
                row("c", LearningState.LEARNING),
            ),
            belts = belts,
            activeDays = setOf(today),
            catalogueTotal = 234,
            today = today,
        )

        assertEquals(2, snapshot.learnedCount)
        assertEquals(1, snapshot.learningCount)
        assertEquals(234, snapshot.techniqueTotal)
    }

    @Test
    fun `derive computes xp and level from the rows`() {
        val snapshot = ProgressEngine.derive(
            rows = listOf(
                row("a", LearningState.LEARNED),
                row("b", LearningState.LEARNING),
            ),
            belts = belts,
            activeDays = setOf(today),
            catalogueTotal = 234,
            today = today,
        )

        assertEquals(35, snapshot.xp)
        assertEquals(ProgressEngine.levelForXp(35), snapshot.level)
    }

    @Test
    fun `unmarking returns exactly the xp that marking awarded`() {
        val marked = ProgressEngine.derive(
            rows = listOf(row("a", LearningState.LEARNED), row("b", LearningState.LEARNED)),
            belts = belts,
            activeDays = setOf(today),
            catalogueTotal = 234,
            today = today,
        )
        val unmarked = ProgressEngine.derive(
            rows = listOf(row("a", LearningState.LEARNED)),
            belts = belts,
            activeDays = setOf(today),
            catalogueTotal = 234,
            today = today,
        )

        assertEquals(50, marked.xp)
        assertEquals(25, unmarked.xp)
        assertEquals(marked.xp - unmarked.xp, ProgressEngine.XP_LEARNED)
    }

    @Test
    fun `a zero denominator yields zero rather than not-a-number`() {
        val snapshot = ProgressEngine.derive(
            rows = listOf(row("a", LearningState.LEARNED, belt = Belt.BLUE)),
            belts = emptyList(),
            activeDays = emptySet(),
            catalogueTotal = 0,
            today = today,
        )

        assertEquals(0f, snapshot.catalogueFraction, 0.0001f)
        assertEquals(0f, snapshot.beltFraction(Belt.BLUE), 0.0001f)
        assertEquals(0f, snapshot.beltLearningFraction(Belt.BLUE), 0.0001f)
        assertTrue(!snapshot.catalogueFraction.isNaN())
    }

    @Test
    fun `belt totals come from the server, not from the rows`() {
        val snapshot = ProgressEngine.derive(
            rows = listOf(row("a", LearningState.LEARNED, belt = Belt.BLUE)),
            belts = belts,
            activeDays = setOf(today),
            catalogueTotal = 234,
            today = today,
        )

        // One of forty-two, even though only one row was cached.
        assertEquals(42, snapshot.totalsByBelt[Belt.BLUE])
        assertEquals(1, snapshot.learnedByBelt[Belt.BLUE])
        assertEquals(1f / 42f, snapshot.beltFraction(Belt.BLUE), 0.0001f)
    }

    @Test
    fun `belts with no marks are not offered for display`() {
        val snapshot = ProgressEngine.derive(
            rows = listOf(row("a", LearningState.LEARNED, belt = Belt.BLUE)),
            belts = belts,
            activeDays = setOf(today),
            catalogueTotal = 234,
            today = today,
        )

        assertEquals(listOf(Belt.BLUE), snapshot.beltsWithProgress)
    }

    @Test
    fun `a belt with only list items still counts as touched`() {
        val snapshot = ProgressEngine.derive(
            rows = listOf(row("a", LearningState.LEARNING, belt = Belt.PURPLE)),
            belts = belts,
            activeDays = setOf(today),
            catalogueTotal = 234,
            today = today,
        )

        assertEquals(listOf(Belt.PURPLE), snapshot.beltsWithProgress)
        // A belt with no *learned* techniques is absent from the learned map
        // rather than mapped to zero — absent belts are not offered for
        // display, and a missing entry reads as zero everywhere it is used.
        assertEquals(null, snapshot.learnedByBelt[Belt.PURPLE])
        assertEquals(1, snapshot.learningByBelt[Belt.PURPLE])
        assertEquals(0f, snapshot.beltFraction(Belt.PURPLE), 0.0001f)
        assertEquals(1f / 12f, snapshot.beltLearningFraction(Belt.PURPLE), 0.0001f)
    }

    @Test
    fun `belts are offered in promotion order`() {
        val snapshot = ProgressEngine.derive(
            rows = listOf(
                row("a", LearningState.LEARNED, belt = Belt.BLACK),
                row("b", LearningState.LEARNED, belt = Belt.WHITE),
                row("c", LearningState.LEARNED, belt = Belt.BLUE),
            ),
            belts = belts,
            activeDays = setOf(today),
            catalogueTotal = 234,
            today = today,
        )

        assertEquals(listOf(Belt.WHITE, Belt.BLUE, Belt.BLACK), snapshot.beltsWithProgress)
    }

    @Test
    fun `an unknown belt is not counted in the breakdown`() {
        val snapshot = ProgressEngine.derive(
            rows = listOf(row("a", LearningState.LEARNED, belt = Belt.UNKNOWN)),
            belts = belts,
            activeDays = setOf(today),
            catalogueTotal = 234,
            today = today,
        )

        // The technique still counts towards the headline…
        assertEquals(1, snapshot.learnedCount)
        // …but it has no belt to be filed under.
        assertTrue(snapshot.beltsWithProgress.isEmpty())
    }

    @Test
    fun `an empty catalogue derives an empty snapshot`() {
        val snapshot = ProgressEngine.derive(
            rows = emptyList(),
            belts = emptyList(),
            activeDays = emptySet(),
            catalogueTotal = 0,
            today = today,
        )

        assertEquals(0, snapshot.xp)
        assertEquals(1, snapshot.level)
        assertEquals(0, snapshot.streak)
        assertEquals(0, snapshot.bestStreak)
        assertEquals(0f, snapshot.catalogueFraction, 0.0001f)
    }

    @Test
    fun `derive is a pure function of its inputs`() {
        val rows = listOf(row("a", LearningState.LEARNED), row("b", LearningState.LEARNING))
        val first = ProgressEngine.derive(rows, belts, setOf(today), 234, today)
        val second = ProgressEngine.derive(rows, belts, setOf(today), 234, today)
        assertEquals(first, second)
    }
}
