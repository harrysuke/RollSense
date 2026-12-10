package dev.rollsense.app.navigation

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.MenuBook
import androidx.compose.material.icons.filled.AccountTree
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.MenuBook
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.WorkspacePremium
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import dev.rollsense.app.core.designsystem.extended
import dev.rollsense.app.feature.belts.BeltsScreen
import dev.rollsense.app.feature.explore.ExploreScreen
import dev.rollsense.app.feature.home.HomeScreen
import dev.rollsense.app.feature.login.LoginScreen
import dev.rollsense.app.feature.position.PositionScreen
import dev.rollsense.app.feature.profile.ProfileScreen
import dev.rollsense.app.feature.search.SearchScreen
import dev.rollsense.app.feature.technique.TechniqueScreen
import dev.rollsense.app.feature.techniques.TechniquesScreen
import kotlinx.serialization.Serializable

/**
 * Type-safe routes. Explore mirrors the web query contract (`?from=&to=&depth=&types=`)
 * so a shared link and in-app state are the same object — SAD principle P5.
 *
 * Five tabs match the design's information architecture: Home, Techniques,
 * Explore, Belts, Profile. Search and Technique are destinations layered on top,
 * not tabs, because both are entered with intent and left with Back.
 */

@Serializable
data object HomeRoute

@Serializable
data object TechniquesRoute

@Serializable
data object ExploreRoute

@Serializable
data object BeltsRoute

@Serializable
data object ProfileRoute

@Serializable
data object SearchRoute

@Serializable
data object LoginRoute

@Serializable
data class TechniqueRoute(val slug: String)

/**
 * Positions are the graph's nodes and techniques are its typed edges, so a
 * transition navigates to a **position** (review finding F1). Navigating a
 * transition to another technique would send 229 of the 234 payloads to a 404.
 */
@Serializable
data class PositionRoute(val slug: String)

private data class Tab(
    val route: Any,
    /** Matched against the destination route string; avoids reflection. */
    val routeName: String,
    val label: String,
    val icon: ImageVector,
)

private val tabs = listOf(
    Tab(HomeRoute, "HomeRoute", "Home", Icons.Filled.Home),
    Tab(TechniquesRoute, "TechniquesRoute", "Techniques", Icons.AutoMirrored.Filled.MenuBook),
    Tab(ExploreRoute, "ExploreRoute", "Explore", Icons.Filled.AccountTree),
    Tab(BeltsRoute, "BeltsRoute", "Belts", Icons.Filled.WorkspacePremium),
    Tab(ProfileRoute, "ProfileRoute", "Profile", Icons.Filled.Person),
)

@Composable
fun RollSenseNavHost(modifier: Modifier = Modifier) {
    val navController = rememberNavController()
    val backStackEntry by navController.currentBackStackEntryAsState()
    val route = backStackEntry?.destination?.route

    // Detail and search are full-bleed: the tab bar would compete with the hero
    // video and with the keyboard.
    val showTabs = tabs.any { route?.contains(it.routeName) == true }

    Scaffold(
        modifier = modifier.fillMaxSize(),
        containerColor = MaterialTheme.colorScheme.background,
        contentWindowInsets = WindowInsets(0, 0, 0, 0),
        bottomBar = {
            if (showTabs) {
                TabBar(currentRoute = route, navController = navController)
            }
        },
    ) { innerPadding ->
        NavHost(
            navController = navController,
            startDestination = HomeRoute,
            modifier = Modifier
                .padding(innerPadding)
                .windowInsetsPadding(WindowInsets.statusBars),
        ) {
            composable<HomeRoute> {
                HomeScreen(
                    onOpenSearch = { navController.navigate(SearchRoute) },
                    onOpenTechnique = { slug -> navController.navigate(TechniqueRoute(slug)) },
                    onOpenExplore = { navController.switchTab(ExploreRoute) },
                    onOpenBelts = { navController.switchTab(BeltsRoute) },
                )
            }
            composable<TechniquesRoute> {
                TechniquesScreen(
                    onOpenSearch = { navController.navigate(SearchRoute) },
                    onOpenTechnique = { slug -> navController.navigate(TechniqueRoute(slug)) },
                )
            }
            composable<ExploreRoute> {
                ExploreScreen(
                    onOpenTechnique = { slug -> navController.navigate(TechniqueRoute(slug)) },
                )
            }
            composable<BeltsRoute> {
                BeltsScreen(
                    onOpenTechnique = { slug -> navController.navigate(TechniqueRoute(slug)) },
                )
            }
            composable<ProfileRoute> {
                ProfileScreen(onOpenLogin = { navController.navigate(LoginRoute) })
            }
            composable<LoginRoute> {
                LoginScreen(
                    onBack = { navController.popBackStack() },
                    onSignedIn = { navController.popBackStack() },
                )
            }
            composable<SearchRoute> {
                SearchScreen(
                    onOpenTechnique = { slug -> navController.navigate(TechniqueRoute(slug)) },
                    onBack = { navController.popBackStack() },
                )
            }
            composable<TechniqueRoute> {
                TechniqueScreen(
                    onBack = { navController.popBackStack() },
                    onOpenTechnique = { slug -> navController.navigate(TechniqueRoute(slug)) },
                    onOpenPosition = { slug -> navController.navigate(PositionRoute(slug)) },
                )
            }
            composable<PositionRoute> {
                PositionScreen(
                    onBack = { navController.popBackStack() },
                    onOpenTechnique = { slug -> navController.navigate(TechniqueRoute(slug)) },
                )
            }
        }
    }
}

/** Tab switching keeps each tab's scroll position and stack, as the design assumes. */
private fun NavHostController.switchTab(route: Any) {
    navigate(route) {
        popUpTo(graph.findStartDestination().id) { saveState = true }
        launchSingleTop = true
        restoreState = true
    }
}

@Composable
private fun TabBar(currentRoute: String?, navController: NavHostController) {
    val ext = MaterialTheme.extended
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .background(ext.tabBar)
            .border(1.dp, ext.line)
            .navigationBarsPadding()
            .padding(horizontal = 6.dp, vertical = 9.dp),
        horizontalArrangement = Arrangement.spacedBy(0.dp),
    ) {
        tabs.forEach { tab ->
            val selected = currentRoute?.contains(tab.routeName) == true
            Column(
                modifier = Modifier
                    .weight(1f)
                    .clickable { navController.switchTab(tab.route) }
                    .padding(vertical = 3.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Icon(
                    imageVector = tab.icon,
                    contentDescription = tab.label,
                    tint = if (selected) ext.brand else ext.text3,
                    modifier = Modifier.size(21.dp),
                )
                Spacer(Modifier.height(4.dp))
                Text(
                    text = tab.label,
                    style = MaterialTheme.typography.labelSmall.copy(
                        fontSize = 9.5.sp,
                        letterSpacing = 0.05.sp,
                    ),
                    color = if (selected) ext.brand else ext.text3,
                )
            }
        }
    }
}
