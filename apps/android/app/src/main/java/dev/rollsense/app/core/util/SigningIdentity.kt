package dev.rollsense.app.core.util

import android.content.Context
import android.content.pm.PackageManager
import android.os.Build
import java.security.MessageDigest

/**
 * The identity Google checks when it decides whether this app may use OAuth 2.0.
 *
 * Google matches the calling package name and the SHA-1 of the certificate that
 * signed the *running* APK. Both of those move: a different keystore changes
 * the SHA-1, and `applicationIdSuffix` changes the package name. So the app
 * reads its own signing certificate instead of trusting a value written down in
 * a document, and shows the truth in the sign-in screen when Google refuses.
 */
object SigningIdentity {

    /**
     * The application id of the running build.
     *
     * `dev.rollsense.app.debug` in debug, because the debug build type adds
     * `.debug` through `applicationIdSuffix`. It is a *different* application
     * to Google than the release build, and each needs its own OAuth client.
     */
    fun packageName(context: Context): String = context.packageName

    /** Uppercase colon-separated SHA-1 of the signing certificate, or null. */
    fun sha1(context: Context): String? = runCatching {
        val pm = context.packageManager
        val signers = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            pm.getPackageInfo(
                context.packageName,
                PackageManager.GET_SIGNING_CERTIFICATES,
            ).signingInfo?.apkContentsSigners
        } else {
            @Suppress("DEPRECATION")
            pm.getPackageInfo(context.packageName, PackageManager.GET_SIGNATURES).signatures
        }
        val signer = signers?.firstOrNull() ?: return@runCatching null
        MessageDigest.getInstance("SHA-1")
            .digest(signer.toByteArray())
            .joinToString(":") { byte -> "%02X".format(byte) }
    }.getOrNull()
}
