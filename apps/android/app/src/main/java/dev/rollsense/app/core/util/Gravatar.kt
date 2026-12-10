package dev.rollsense.app.core.util

import java.security.MessageDigest

/**
 * Gravatar image URLs.
 *
 * Gravatar identifies an image by the MD5 digest of the **trimmed and
 * lower-cased** address, which is the one rule the service has and the one
 * place this app can get it wrong. Two addresses that differ only in case or
 * surrounding whitespace are the same Gravatar, and the app must ask for the
 * same picture for both.
 *
 * The digest is MD5 because Gravatar says so. It is not used for anything
 * security-bearing here — it selects a public image, and it never leaves the
 * device as a credential.
 */
object Gravatar {

    const val BASE_URL = "https://www.gravatar.com/avatar/"

    /**
     * The Gravatar hash of an email address.
     *
     * Returns null for a blank address, because there is no picture to ask for
     * and an empty hash would produce a 404 rather than a fallback.
     */
    fun hash(email: String): String? {
        val normalised = email.trim().lowercase()
        if (normalised.isEmpty()) return null
        val digest = MessageDigest.getInstance("MD5").digest(normalised.toByteArray(Charsets.UTF_8))
        return digest.joinToString("") { byte -> "%02x".format(byte.toInt() and 0xFF) }
    }

    /**
     * The URL of the avatar for an email address, or null when there is none.
     *
     * `d=identicon` makes every address resolve: an address without a Gravatar
     * account gets a generated geometric avatar instead of a 404, so a signed-in
     * user always has a picture. `r=pg` allows anything but explicit content.
     */
    fun url(email: String, sizePx: Int, default: String = "identicon"): String? {
        val hash = hash(email) ?: return null
        return "$BASE_URL$hash?s=$sizePx&d=$default&r=pg"
    }
}
