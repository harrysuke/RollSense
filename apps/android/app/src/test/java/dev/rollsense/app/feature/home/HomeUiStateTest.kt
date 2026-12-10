package dev.rollsense.app.feature.home

import dev.rollsense.app.core.data.Session
import dev.rollsense.app.core.data.SessionUser
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/**
 * The greeting is the only place the app addresses the learner by name, so
 * these cover the shapes Google actually hands back: a three-part legal name
 * with a native-script suffix, an account with no name at all, and the guest
 * case.
 */
class HomeUiStateTest {

    private fun signedIn(name: String, email: String = "khairij@gmail.com") = HomeUiState(
        session = Session(
            accessToken = "token",
            user = SessionUser(
                id = "user-1",
                email = email,
                displayName = name,
                role = "READER",
            ),
        ),
    )

    @Test
    fun `guest has no greeting name`() {
        assertNull(HomeUiState().greetingName)
    }

    @Test
    fun `uses only the first word of a long legal name`() {
        assertEquals(
            "Khairy",
            signedIn("Khairy Benjury Elmalizi (樹里浬)").greetingName,
        )
    }

    @Test
    fun `keeps a single-word name whole`() {
        assertEquals("樹里浬", signedIn("樹里浬").greetingName)
    }

    @Test
    fun `ignores surrounding whitespace`() {
        assertEquals("Khairy", signedIn("  Khairy  ").greetingName)
    }

    @Test
    fun `falls back to the email local part when the account has no name`() {
        assertEquals("khairij", signedIn("").greetingName)
        assertEquals("khairij", signedIn("   ").greetingName)
    }

    @Test
    fun `has no name when neither the profile nor the email carries one`() {
        assertNull(signedIn("", email = "").greetingName)
    }
}
