package dev.rollsense.app.core.util

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Gravatar's documented example is the anchor: its docs hash
 * `MyEmailAddress@example.com ` (trailing space, mixed case) to
 * `0bc83cb571cd1c50ba6f3e8a78ef1346`. If that stops matching, the normalisation
 * has broken and every signed-in user would get a different avatar than the
 * one the account is actually associated with.
 */
class GravatarTest {

    @Test
    fun `hashes Gravatar's documented example`() {
        assertEquals(
            "0bc83cb571cd1c50ba6f3e8a78ef1346",
            Gravatar.hash("  MyEmailAddress@example.com  "),
        )
    }

    @Test
    fun `hash is md5 of the trimmed and lower-cased address`() {
        assertEquals(
            "55502f40dc8b7c769880b10874abc9d0",
            Gravatar.hash("test@example.com"),
        )
    }

    @Test
    fun `case and surrounding whitespace do not change the hash`() {
        val canonical = Gravatar.hash("khairij@gmail.com")
        assertEquals(canonical, Gravatar.hash("KHAIRIJ@GMAIL.COM"))
        assertEquals(canonical, Gravatar.hash("  khairij@gmail.com "))
        assertEquals(canonical, Gravatar.hash("\tkhairij@gmail.com\n"))
    }

    @Test
    fun `different addresses hash differently`() {
        val a = Gravatar.hash("a@example.com")
        val b = Gravatar.hash("b@example.com")
        assertTrue(a != b)
        requireNotNull(a)
        assertEquals(32, a.length)
        assertTrue(a.all { it.isDigit() || it in 'a'..'f' })
    }

    @Test
    fun `url points at the gravatar endpoint with the size and fallback`() {
        val url = Gravatar.url("test@example.com", sizePx = 128)
        assertEquals(
            "https://www.gravatar.com/avatar/55502f40dc8b7c769880b10874abc9d0?s=128&d=identicon&r=pg",
            url,
        )
    }

    @Test
    fun `a blank address has no url`() {
        assertNull(Gravatar.hash("   "))
        assertNull(Gravatar.url("   ", sizePx = 128))
        assertNull(Gravatar.hash(""))
    }

    @Test
    fun `a different default image changes the url`() {
        val identicon = Gravatar.url("test@example.com", sizePx = 128)
        val monsterId = Gravatar.url("test@example.com", sizePx = 128, default = "monsterid")
        assertFalse(identicon == monsterId)
        assertTrue(monsterId!!.endsWith("d=monsterid&r=pg"))
    }
}
