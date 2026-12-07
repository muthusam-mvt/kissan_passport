package com.kisanpassport.farmer

import android.content.Context
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.annotation.StringRes
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.res.stringResource
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.compose.*
import com.kisanpassport.farmer.ui.screens.*
import com.kisanpassport.farmer.ui.theme.GreenDark
import com.kisanpassport.farmer.ui.theme.GreenPrimary
import com.kisanpassport.farmer.ui.theme.KisanPassportTheme
import com.kisanpassport.farmer.ui.viewmodels.*
import com.kisanpassport.farmer.util.LocaleHelper

sealed class Screen(val route: String, @StringRes val titleRes: Int, val icon: ImageVector) {
    object Home : Screen("home", R.string.nav_home, Icons.Default.Home)
    object Farms : Screen("farms", R.string.nav_farms, Icons.Default.Landscape)
    object Harvest : Screen("harvest", R.string.nav_harvest, Icons.Default.Inventory2)
    object AIAssistant : Screen("ai_assistant", R.string.nav_ai_assistant, Icons.Default.SmartToy)
    object Transactions : Screen("transactions", R.string.nav_transactions, Icons.Default.AccountBalance)
    object Profile : Screen("profile", R.string.nav_profile, Icons.Default.Person)

    // Sub-routes
    object AddFarm : Screen("add_farm", R.string.home_add_farm, Icons.Default.Add)
    object AddHarvest : Screen("add_harvest", R.string.home_record_harvest, Icons.Default.Add)
    object Login : Screen("login", R.string.login_title, Icons.Default.Lock)
    object Register : Screen("register", R.string.register_title, Icons.Default.PersonAdd)
}

class MainActivity : ComponentActivity() {
    override fun attachBaseContext(newBase: Context) {
        super.attachBaseContext(LocaleHelper.setLanguage(newBase, LocaleHelper.getLanguage(newBase)))
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val app = application as KisanApplication

        // Apply saved locale preference
        LocaleHelper.setLanguage(this, LocaleHelper.getLanguage(this))

        setContent {
            KisanPassportTheme {
                val authViewModel = remember { AuthViewModel(app.authRepository) }
                val homeViewModel = remember { HomeViewModel(app.authRepository, app.farmRepository, app.harvestRepository) }
                val farmViewModel = remember { FarmViewModel(app.farmRepository) }
                val harvestViewModel = remember { HarvestViewModel(app.harvestRepository) }

                val authState by authViewModel.uiState.collectAsState()
                val navController = rememberNavController()
                var isRegistering by remember { mutableStateOf(false) }

                val bottomNavItems = listOf(
                    Screen.Home,
                    Screen.Farms,
                    Screen.Harvest,
                    Screen.AIAssistant,
                    Screen.Transactions,
                    Screen.Profile
                )

                if (!authState.isLoggedIn) {
                    if (isRegistering) {
                        RegisterScreen(
                            authViewModel = authViewModel,
                            onRegisterSuccess = {
                                isRegistering = false
                            },
                            onNavigateToLogin = {
                                isRegistering = false
                            }
                        )
                    } else {
                        LoginScreen(
                            authViewModel = authViewModel,
                            onLoginSuccess = {
                                navController.navigate(Screen.Home.route) {
                                    popUpTo(Screen.Login.route) { inclusive = true }
                                }
                            },
                            onNavigateToRegister = {
                                isRegistering = true
                            }
                        )
                    }
                } else {
                    val navBackStackEntry by navController.currentBackStackEntryAsState()
                    val currentDestination = navBackStackEntry?.destination
                    val showBottomBar = bottomNavItems.any { it.route == currentDestination?.route }

                    Scaffold(
                        bottomBar = {
                            if (showBottomBar) {
                                NavigationBar(containerColor = MaterialTheme.colorScheme.surface) {
                                    bottomNavItems.forEach { screen ->
                                        val isSelected = currentDestination?.route == screen.route
                                        val labelText = stringResource(screen.titleRes)
                                        NavigationBarItem(
                                            icon = { Icon(screen.icon, contentDescription = labelText) },
                                            label = { Text(labelText, maxLines = 1) },
                                            selected = isSelected,
                                            colors = NavigationBarItemDefaults.colors(
                                                selectedIconColor = GreenPrimary,
                                                selectedTextColor = GreenDark,
                                                indicatorColor = MaterialTheme.colorScheme.primaryContainer
                                            ),
                                            onClick = {
                                                navController.navigate(screen.route) {
                                                    popUpTo(navController.graph.findStartDestination().id) {
                                                        saveState = true
                                                    }
                                                    launchSingleTop = true
                                                    restoreState = true
                                                }
                                            }
                                        )
                                    }
                                }
                            }
                        }
                    ) { innerPadding ->
                        NavHost(
                            navController = navController,
                            startDestination = Screen.Home.route,
                            modifier = Modifier.padding(innerPadding)
                        ) {
                            composable(Screen.Home.route) {
                                HomeScreen(
                                    homeViewModel = homeViewModel,
                                    authViewModel = authViewModel,
                                    onNavigateToHarvest = { navController.navigate(Screen.AddHarvest.route) },
                                    onNavigateToFarms = { navController.navigate(Screen.AddFarm.route) },
                                    onNavigateToTransactions = { navController.navigate(Screen.Transactions.route) },
                                    onNavigateToAI = { navController.navigate(Screen.AIAssistant.route) }
                                )
                            }
                            composable(Screen.Farms.route) {
                                FarmListScreen(
                                    farmViewModel = farmViewModel,
                                    onNavigateToAddFarm = { navController.navigate(Screen.AddFarm.route) }
                                )
                            }
                            composable(Screen.AddFarm.route) {
                                AddFarmScreen(
                                    farmViewModel = farmViewModel,
                                    onNavigateBack = { navController.popBackStack() }
                                )
                            }
                            composable(Screen.Harvest.route) {
                                HarvestListScreen(
                                    harvestViewModel = harvestViewModel,
                                    onNavigateToAddHarvest = { navController.navigate(Screen.AddHarvest.route) }
                                )
                            }
                            composable(Screen.AddHarvest.route) {
                                AddHarvestScreen(
                                    harvestViewModel = harvestViewModel,
                                    farmViewModel = farmViewModel,
                                    onNavigateBack = { navController.popBackStack() }
                                )
                            }
                            composable(Screen.AIAssistant.route) {
                                AIAssistantScreen(
                                    authRepository = app.authRepository,
                                    harvestViewModel = harvestViewModel,
                                    onNavigateBack = { navController.popBackStack() }
                                )
                            }
                            composable(Screen.Transactions.route) {
                                TransactionsScreen(authRepository = app.authRepository)
                            }
                            composable(Screen.Profile.route) {
                                ProfileScreen(
                                    authRepository = app.authRepository,
                                    onLogout = { authViewModel.logout() }
                                )
                            }
                        }
                    }
                }
            }
        }
    }
}
