package dev.rollsense.app.core.util

import java.time.Duration
import java.time.LocalDate
import java.time.ZoneId
import java.time.ZonedDateTime
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow

/**
 * The current epoch **day** index.
 *
 * Streak arithmetic works in whole days, so a day index is the natural unit:
 * `LocalDate.toEpochDay()` is a pure integer with no timezone of its own, and
 * comparing two of them answers "did these happen on the same day?" without
 * reading a clock at render time (principle G5).
 */
fun todayIndex(): Int = LocalDate.now().toEpochDay().toInt()

/**
 * Emits the current day index, and re-emits when the local date rolls over.
 *
 * Without the rollover the streak chip would keep showing yesterday's count
 * until the learner changed something. This is the one place in the app that
 * reads the clock, and it reads it on a timer rather than in a render path.
 */
fun dayIndexFlow(): Flow<Int> = flow {
    while (true) {
        val today = LocalDate.now()
        emit(today.toEpochDay().toInt())
        val midnight = today.plusDays(1).atStartOfDay(ZoneId.systemDefault())
        val wait = Duration.between(ZonedDateTime.now(), midnight).toMillis()
        delay(if (wait > 0L) wait else 1_000L)
    }
}
