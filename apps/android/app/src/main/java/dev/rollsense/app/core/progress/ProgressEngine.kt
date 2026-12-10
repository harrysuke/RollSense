package dev.rollsense.app.core.progress

import dev.rollsense.app.core.model.Belt
import dev.rollsense.app.core.model.BeltTotal
import dev.rollsense.app.core.model.LearningState
import dev.rollsense.app.core.model.ProgressSnapshot
import dev.rollsense.app.core.model.TechniqueProgress
import kotlin.math.floor
import kotlin.math.sqrt

/**
 * The entire gamification rule set, expressed as pure functions.
 *
 * No Android imports, no I/O, no clock reads, no mutable state. Every screen
 * derives its numbers from here, so there is exactly one place where the rules
 * live and re-tuning the XP curve is a code change rather than a migration
 * (design doc §3.3, principle G3).
 *
 * The `today` argument is the current epoch **day** index, passed in by the
 * caller. That keeps streak arithmetic testable — a test can say "today is
 * day 20,000" — and keeps a wall-clock value out of the render path (G5).
 */
object ProgressEngine {

    /** XP awarded for putting a technique on the learner's list. */
    const val XP_LEARNING = 10

    /** XP awarded for marking a technique as learned. */
    const val XP_LEARNED = 25

    /**
     * XP for one state. [LearningState.NEW] is worth nothing, which is what
     * makes unmarking a clean reversal rather than a special case.
     */
    fun xpFor(state: LearningState): Int = when (state) {
        LearningState.LEARNING -> XP_LEARNING
        LearningState.LEARNED -> XP_LEARNED
        LearningState.NEW -> 0
    }

    /**
     * The XP threshold curve: level *n* costs `n` more XP than level *n−1*.
     *
     * `triangular(0)=0, triangular(1)=1, triangular(2)=3, triangular(3)=6`.
     */
    fun triangular(n: Int): Int {
        if (n <= 0) return 0
        return n * (n + 1) / 2
    }

    /**
     * Inverse of [triangular]: the level a given XP total has reached.
     *
     * Level 1 at 0 XP, level 2 at 1 XP, level 3 at 3 XP, level 4 at 6 XP.
     * With 234 techniques at 25 XP each a complete syllabus reaches level 108
     * (5 850 XP), so the curve stays meaningful well past the early levels —
     * the first ten marks reach level 22, the last hundred cost four times as
     * much as the first hundred.
     */
    fun levelForXp(xp: Int): Int {
        if (xp <= 0) return 1
        return floor((sqrt(8.0 * xp + 1.0) - 1.0) / 2.0).toInt() + 1
    }

    /** XP still required to reach the next level. */
    fun xpToNextLevel(xp: Int): Int {
        val level = levelForXp(xp)
        return (triangular(level) - xp).coerceAtLeast(0)
    }

    /**
     * Consecutive days with at least one mark, ending today or yesterday.
     *
     * The today/yesterday grace is the standard rule: opening the app in the
     * morning before you train does not break yesterday's streak. A streak of
     * 0 means "no marks yet", which the UI states plainly rather than
     * dramatising.
     */
    fun streak(activeDays: Set<Int>, today: Int): Int {
        var day = if (today in activeDays) today else today - 1
        if (day !in activeDays) return 0
        var count = 0
        while (day in activeDays) {
            count++
            day--
        }
        return count
    }

    /**
     * The longest run of consecutive days ever recorded.
     *
     * Computed from the full set of active days, so it survives a gap in the
     * middle of the history.
     */
    fun bestStreak(activeDays: Set<Int>): Int {
        if (activeDays.isEmpty()) return 0
        val sorted = activeDays.sorted()
        var best = 1
        var run = 1
        for (index in 1 until sorted.size) {
            run = if (sorted[index] == sorted[index - 1] + 1) run + 1 else 1
            if (run > best) best = run
        }
        return best
    }

    /**
     * The whole derived read model, computed from stored rows.
     *
     * Every number here is a function of its inputs. Nothing is accumulated,
     * so nothing can drift from the rows it summarises — unmarking a technique
     * removes exactly the XP it awarded, because the total is recomputed from
     * the remaining rows (G3, G6).
     *
     * @param rows the learner's marked techniques.
     * @param belts the server's canonical belt counts.
     * @param activeDays epoch day indices on which at least one mark exists.
     * @param catalogueTotal the server's syllabus size, never the local cache size.
     * @param today the current epoch day index.
     */
    fun derive(
        rows: List<TechniqueProgress>,
        belts: List<BeltTotal>,
        activeDays: Set<Int>,
        catalogueTotal: Int,
        today: Int,
    ): ProgressSnapshot {
        val learned = rows.count { it.state == LearningState.LEARNED }
        val learning = rows.count { it.state == LearningState.LEARNING }
        val xp = rows.sumOf { xpFor(it.state) }

        val learnedByBelt = rows.asSequence()
            .filter { it.state == LearningState.LEARNED && it.belt != Belt.UNKNOWN }
            .groupingBy { it.belt }
            .eachCount()

        val learningByBelt = rows.asSequence()
            .filter { it.state == LearningState.LEARNING && it.belt != Belt.UNKNOWN }
            .groupingBy { it.belt }
            .eachCount()

        return ProgressSnapshot(
            learnedCount = learned,
            learningCount = learning,
            techniqueTotal = catalogueTotal,
            xp = xp,
            level = levelForXp(xp),
            xpToNextLevel = xpToNextLevel(xp),
            streak = streak(activeDays, today),
            bestStreak = bestStreak(activeDays),
            learnedByBelt = learnedByBelt,
            learningByBelt = learningByBelt,
            totalsByBelt = belts.associate { it.code to it.count },
            beltOrder = belts.associate { it.code to it.orderIndex },
        )
    }
}
