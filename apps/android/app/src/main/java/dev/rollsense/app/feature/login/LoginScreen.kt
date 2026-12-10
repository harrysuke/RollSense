package dev.rollsense.app.feature.login

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.MutableContextWrapper
import android.util.Base64
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.credentials.CredentialManager
import androidx.credentials.CustomCredential
import androidx.credentials.GetCredentialRequest
import androidx.credentials.exceptions.GetCredentialCancellationException
import androidx.credentials.exceptions.GetCredentialException
import androidx.credentials.exceptions.NoCredentialException
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.google.android.libraries.identity.googleid.GetGoogleIdOption
import com.google.android.libraries.identity.googleid.GoogleIdTokenCredential
import dev.rollsense.app.BuildConfig
import dev.rollsense.app.core.designsystem.extended
import dev.rollsense.app.core.ui.AppBar
import dev.rollsense.app.core.ui.BarIcon
import dev.rollsense.app.core.ui.BrandTile
import dev.rollsense.app.core.ui.Micro
import dev.rollsense.app.core.ui.PrimaryButton
import dev.rollsense.app.core.ui.SurfaceCard
import dev.rollsense.app.core.util.SigningIdentity
import kotlinx.coroutines.launch
import java.security.SecureRandom

/**
 * Credential Manager sign-in.
 *
 * The bottom-sheet flow first asks for previously authorised Google accounts,
 * then falls back to all accounts when the device has none. The returned ID
 * token is verified on the API, never trusted here — this screen only transports
 * it. `local.properties` supplies `rollsense.google.webClientId`.
 */
@Composable
fun LoginScreen(
    onBack: () -> Unit,
    onSignedIn: () -> Unit,
    viewModel: LoginViewModel = hiltViewModel(),
) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val ext = MaterialTheme.extended
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val credentialManager = remember { CredentialManager.create(context) }
    val serverClientId = BuildConfig.GOOGLE_WEB_CLIENT_ID
    // Read from the running APK, not from a document: the package name and the
    // SHA-1 Google compares against are both build-dependent.
    val identityPackage = remember(context) { SigningIdentity.packageName(context) }
    val identitySha1 = remember(context) { SigningIdentity.sha1(context) }

    Column(
        Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .windowInsetsPadding(WindowInsets.statusBars),
    ) {
        AppBar(title = "Sign in") {
            BarIcon(Icons.AutoMirrored.Filled.ArrowBack, onBack, "Back")
        }

        Column(
            Modifier
                .weight(1f)
                .fillMaxSize()
                .padding(horizontal = 28.dp, vertical = 24.dp),
            verticalArrangement = Arrangement.Center,
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            BrandTile(size = 56)
            Spacer(Modifier.height(20.dp))
            Text(
                text = "Sign in to RollSense",
                style = MaterialTheme.typography.displaySmall,
                color = ext.text,
                textAlign = TextAlign.Center,
            )
            Spacer(Modifier.height(10.dp))
            Text(
                text = "Keep your reviewed routes, contributions and belt progress on every device.",
                style = MaterialTheme.typography.bodyMedium,
                color = ext.text2,
                textAlign = TextAlign.Center,
            )
            Spacer(Modifier.height(36.dp))

            when {
                state.busy -> CircularProgressIndicator(
                    modifier = Modifier.size(28.dp),
                    strokeWidth = 2.dp,
                    color = ext.brand,
                )

                else -> PrimaryButton(
                    text = "Continue with Google",
                    icon = null,
                    onClick = {
                        if (serverClientId.isBlank()) {
                            viewModel.credentialError(
                                "Google sign-in is not configured. Add your web OAuth client ID to " +
                                    "rollsense.google.webClientId in apps/android/local.properties, " +
                                    "set the same value as ROLLSENSE_GOOGLE_CLIENT_ID in apps/api/.env, " +
                                    "then rebuild.",
                            )
                            return@PrimaryButton
                        }
                        scope.launch {
                            val token = requestGoogleIdToken(credentialManager, context, serverClientId)
                            token.onSuccess { idToken -> viewModel.signIn(idToken, onSignedIn) }
                                .onFailure { throwable ->
                                    viewModel.credentialError(
                                        throwable.message ?: "Google sign-in was cancelled",
                                    )
                                }
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                )
            }

            if (state.error != null) {
                Spacer(Modifier.height(16.dp))
                Text(
                    text = state.error.orEmpty(),
                    style = MaterialTheme.typography.bodySmall.copy(fontSize = 12.sp),
                    color = ext.rose,
                    textAlign = TextAlign.Center,
                )
                Spacer(Modifier.height(14.dp))
                OAuthSetupCard(
                    projectNumber = clientIdProject(serverClientId),
                    serverClientId = serverClientId,
                    packageName = identityPackage,
                    sha1 = identitySha1,
                    modifier = Modifier.fillMaxWidth(),
                )
            }

            Spacer(Modifier.height(28.dp))
            Text(
                text = "Credential Manager may show saved passwords or passkeys from other providers too. RollSense currently accepts Google accounts.",
                style = MaterialTheme.typography.labelSmall.copy(
                    fontSize = 10.5.sp,
                    letterSpacing = 0.sp,
                ),
                color = ext.text3,
                textAlign = TextAlign.Center,
            )
        }
    }
}

private fun googleOption(serverClientId: String, authorizedOnly: Boolean): GetGoogleIdOption =
    GetGoogleIdOption.Builder()
        .setFilterByAuthorizedAccounts(authorizedOnly)
        .setServerClientId(serverClientId)
        .setAutoSelectEnabled(authorizedOnly)
        .setNonce(secureNonce())
        .build()

private suspend fun requestGoogleIdToken(
    credentialManager: CredentialManager,
    context: Context,
    serverClientId: String,
): Result<String> = try {
    // MutableContextWrapper survives Activity recreation during the system UI.
    val activityContext = MutableContextWrapper(context)
    val request = { authorizedOnly: Boolean ->
        GetCredentialRequest.Builder()
            .addCredentialOption(googleOption(serverClientId, authorizedOnly))
            .build()
    }
    val result = try {
        credentialManager.getCredential(activityContext, request(true))
    } catch (e: NoCredentialException) {
        credentialManager.getCredential(activityContext, request(false))
    }
    val credential = result.credential
    if (credential is CustomCredential &&
        credential.type == GoogleIdTokenCredential.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL
    ) {
        Result.success(GoogleIdTokenCredential.createFrom(credential.data).idToken)
    } else {
        Result.failure(IllegalStateException("This credential type is not supported yet"))
    }
} catch (e: NoCredentialException) {
    // Both the "authorised accounts" and the "all accounts" requests came back
    // empty. That is ambiguous on the wire: Google Play Services raises the
    // same `NoCredentialException` when the device genuinely has no account
    // *and* when the server refuses the request because this application is
    // not registered for OAuth 2.0. The registration case is far more common,
    // so it leads the message and the card below carries the exact values.
    Result.failure(IllegalStateException(NO_CREDENTIAL_MESSAGE))
} catch (e: GetCredentialCancellationException) {
    Result.failure(IllegalStateException("Sign-in was cancelled."))
} catch (e: GetCredentialException) {
    // Play Services reports a console misconfiguration as
    // "[28444] Developer console is not set up correctly" — one code for both
    // "this app is not registered" and "that client ID is not a Web client".
    // The raw text names neither, so the actionable version leads and the
    // original is kept underneath it.
    val raw = e.message.orEmpty()
    Result.failure(
        IllegalStateException(
            if (raw.contains("not set up correctly") || raw.contains("28444")) {
                "$NO_CREDENTIAL_MESSAGE\n\n(Google said: $raw)"
            } else {
                raw.ifBlank { "Google sign-in failed." }
            },
        ),
    )
} catch (e: Exception) {
    Result.failure(e)
}

/**
 * Everything the console needs, and where each value goes.
 *
 * Shown only after a failure, because it is developer information — an end
 * user has no use for a SHA-1 digest, and a screen that always carries one
 * looks broken to them.
 */
@Composable
private fun OAuthSetupCard(
    projectNumber: String?,
    serverClientId: String,
    packageName: String,
    sha1: String?,
    modifier: Modifier = Modifier,
) {
    val ext = MaterialTheme.extended
    val context = LocalContext.current
    SurfaceCard(modifier = modifier, radius = 16.dp) {
        Column(Modifier.padding(14.dp)) {
            Micro("Google Cloud setup")
            Spacer(Modifier.height(10.dp))
            if (projectNumber != null) {
                SetupValue("Project", projectNumber, context)
                Spacer(Modifier.height(8.dp))
            }
            SetupValue("Server client ID — must be a Web client", serverClientId, context)
            Spacer(Modifier.height(12.dp))
            Micro("Android client — register this build")
            Spacer(Modifier.height(8.dp))
            SetupValue("Package name", packageName, context)
            if (sha1 != null) {
                Spacer(Modifier.height(8.dp))
                SetupValue("SHA-1", sha1, context)
            }
            Spacer(Modifier.height(12.dp))
            Text(
                text = "Two different clients are needed in the same project. " +
                    "The server client ID above must come from OAuth client ID → " +
                    "Web application; an Android client ID is rejected there. The " +
                    "Android client exists only so Google recognises this build — " +
                    "Google finds it by the package name and SHA-1, so its own ID " +
                    "is never typed into the app.",
                style = MaterialTheme.typography.bodySmall.copy(fontSize = 11.sp),
                color = ext.text3,
            )
        }
    }
}

@Composable
private fun SetupValue(label: String, value: String, context: Context) {
    val ext = MaterialTheme.extended
    Column(Modifier.fillMaxWidth()) {
        Row(
            Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.Top,
        ) {
            Text(
                text = label,
                style = MaterialTheme.typography.labelSmall.copy(fontSize = 10.5.sp),
                color = ext.text3,
                modifier = Modifier.weight(1f, fill = false),
            )
            Text(
                text = "Copy",
                style = MaterialTheme.typography.labelSmall.copy(fontSize = 10.5.sp),
                color = ext.brand,
                modifier = Modifier.clickable {
                    // The framework clipboard, not Compose's: `LocalClipboardManager`
                    // is hidden in this Compose version and `LocalClipboard` is not
                    // published in it. Writing to the clipboard is unrestricted on
                    // every API level, so this is the stable path.
                    val manager =
                        context.getSystemService(Context.CLIPBOARD_SERVICE) as? ClipboardManager
                    manager?.setPrimaryClip(ClipData.newPlainText(label, value))
                },
            )
        }
        Spacer(Modifier.height(3.dp))
        Text(
            text = value,
            style = MaterialTheme.typography.bodySmall.copy(
                fontSize = 11.5.sp,
                fontFamily = FontFamily.Monospace,
            ),
            color = ext.text2,
        )
    }
}

/**
 * The Google Cloud project number, which is the numeric prefix of every OAuth
 * client ID in that project.
 *
 * Showing it next to the client ID saves the round trip through the console:
 * the project is where the *other* client has to be created too.
 */
private fun clientIdProject(clientId: String): String? =
    clientId.substringBefore('-').takeIf { it.isNotBlank() && it.all(Char::isDigit) }

private const val NO_CREDENTIAL_MESSAGE =
    "Google would not issue an ID token for this app.\n\n" +
        "Two things have to be true in the Google Cloud project named below. An " +
        "Android OAuth client must exist for this build's package name and SHA-1, " +
        "so Google recognises the app — and the client ID this app was built " +
        "with must belong to a Web client, because Credential Manager rejects an " +
        "Android client ID in that role.\n\n" +
        "Check the values below, then try again. If the app is registered and the " +
        "client ID is a Web client, make sure a Google account is signed in on " +
        "this device (Settings → Accounts)."

private fun secureNonce(byteLength: Int = 32): String {
    val bytes = ByteArray(byteLength)
    SecureRandom().nextBytes(bytes)
    return Base64.encodeToString(bytes, Base64.URL_SAFE or Base64.NO_WRAP or Base64.NO_PADDING)
}
