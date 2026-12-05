package dev.rollsense.app.navigation

import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AccountTree
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Icon
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import dev.rollsense.app.feature.explore.ExploreScreen
import dev.rollsense.app.feature.search.SearchScreen
import dev.rollsense.app.feature.technique.TechniqueScreen
import kotlinx.serialization.Serializable

/**
 * Type-safe routes. `ExploreRoute` mirrors the web query contract
 * (`?from=&to=&depth=&types=`) so a shared link and in-app state are the same
 * object — SAD principle P5.
 *
 * The seed wires three destinations. The full information architecture adds
 * Techniques, Belts and Profile (docs/mobile/android-solution.md §8.1).
 */

@Serializable
data object SearchRoute

@Serializable
data object ExploreRoute

@Serializable
data class TechniqueRoute(val slug: String)

@Composable
fun RollSenseNavHost(modifier: Modifier = Modifier) {
    val navController = rememberNavController()
    val backStackEntry by navController.currentBackStackEntryAsState()
    val route = backStackEntry?.destination?.route

    // Detail screens are full-bleed: the bottom bar would compete with the
    // video facade and the step list.
    val isDetail = route?.contains("TechniqueRoute") == true

    Scaffold(
        modifier = modifier.fillMaxSize(),
        bottomBar = {
            if (!isDetail) {
                NavigationBar {
                    NavigationBarItem(
                        selected = route?.contains("SearchRoute") == true,
                        onClick = {
                            navController.navigate(SearchRoute) {
                                popUpTo(navController.graph.findStartDestination().id) {
                                    saveState = true
                                }
                                launchSingleTop = true
                                restoreState = true
                            }
                        },
                        icon = { Icon(Icons.Filled.Search, contentDescription = null) },
                        label = { Text("Search") },
                    )
                    NavigationBarItem(
                        selected = route?.contains("ExploreRoute") == true,
                        onClick = {
                            navController.navigate(ExploreRoute) {
                                popUpTo(navController.graph.findStartDestination().id) {
                                    saveState = true
                                }
                                launchSingleTop = true
                                restoreState = true
                            }
                        },
                        icon = { Icon(Icons.Filled.AccountTree, contentDescription = null) },
                        label = { Text("Explore") },
                    )
                }
            }
        },
    ) { innerPadding ->
        NavHost(
            navController = navController,
            startDestination = SearchRoute,
            modifier = Modifier.padding(innerPadding),
        ) {
            composable<SearchRoute> {
                SearchScreen(
                    onOpenTechnique = { slug -> navController.navigate(TechniqueRoute(slug)) },
                )
            }
            composable<ExploreRoute> {
                ExploreScreen(
                    onOpenTechnique = { slug -> navController.navigate(TechniqueRoute(slug)) },
                )
            }
            composable<TechniqueRoute> {
                TechniqueScreen(
                    onBack = { navController.popBackStack() },
                    onOpenTechnique = { slug -> navController.navigate(TechniqueRoute(slug)) },
                )
            }
        }
    }
}
