pluginManagement {
    repositories {
        google {
            content {
                includeGroupByRegex("com\\.android.*")
                includeGroupByRegex("com\\.google.*")
                includeGroupByRegex("androidx.*")
            }
        }
        mavenCentral()
        gradlePluginPortal()
    }
}
plugins {
    id("org.gradle.toolchains.foojay-resolver-convention") version "1.0.0"
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "RollSense"
include(":app")

// ---------------------------------------------------------------------------
// Build-environment probe.
//
// Android Studio hands the Gradle daemon the IDE's own environment through
// EstablishBuildEnvironment, and that environment is what ProcessBuilder
// passes on to every native tool AGP spawns — aapt2.exe above all. A build
// whose environment differs from a plain shell can start aapt2 in a way that
// makes the child die before it prints its "Ready" handshake, which surfaces
// as "AAPT2 ... Daemon #0: Daemon startup failed" on :app:processDebugResources.
//
// This writes the environment the current build actually runs with so the
// difference can be read rather than guessed at. Remove it once the cause is
// pinned down.
// ---------------------------------------------------------------------------
runCatching {
    val probe = file("build/build-env.txt")
    probe.parentFile.mkdirs()

    // ProcessBuilder hands the child the "theEnvironment" map, which is
    // case-sensitive and can therefore hold both PATH and Path. System.getenv()
    // reads a different, case-insensitive snapshot, so dump the map that
    // actually reaches the child and flag any key that appears twice.
    val childEnv = runCatching {
        val field = Class.forName("java.lang.ProcessEnvironment")
            .getDeclaredField("theEnvironment")
            .apply { isAccessible = true }
        @Suppress("UNCHECKED_CAST")
        field.get(null) as Map<String, String>
    }.getOrElse { System.getenv() }

    val byLowerCase = childEnv.keys.groupBy { it.lowercase() }
    val duplicates = byLowerCase.filterValues { it.size > 1 }

    probe.writeText(
        buildString {
            appendLine("# user.dir = ${System.getProperty("user.dir")}")
            appendLine("# child env vars = ${childEnv.size}")
            appendLine("# case-duplicate keys = ${duplicates.keys.sorted()}")
            duplicates.keys.sorted().forEach { lower ->
                appendLine("#   $lower -> ${duplicates.getValue(lower).sorted()}")
            }
            appendLine("# ---- values ----")
            childEnv.entries.sortedBy { it.key }.forEach { (key, value) ->
                appendLine("$key=$value")
            }
        }
    )
}
