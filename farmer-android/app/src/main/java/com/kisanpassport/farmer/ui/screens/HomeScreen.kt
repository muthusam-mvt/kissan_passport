package com.kisanpassport.farmer.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.kisanpassport.farmer.R
import com.kisanpassport.farmer.ui.theme.*
import com.kisanpassport.farmer.ui.viewmodels.AuthViewModel
import com.kisanpassport.farmer.ui.viewmodels.HomeViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HomeScreen(
    homeViewModel: HomeViewModel,
    authViewModel: AuthViewModel,
    onNavigateToHarvest: () -> Unit,
    onNavigateToFarms: () -> Unit,
    onNavigateToTransactions: () -> Unit,
    onNavigateToAI: () -> Unit
) {
    val uiState by homeViewModel.uiState.collectAsState()
    val authState by authViewModel.uiState.collectAsState()
    val pendingSyncCount by homeViewModel.pendingSyncCount.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Column {
                        Text(stringResource(R.string.home_greeting), fontWeight = FontWeight.Bold, fontSize = 18.sp, color = SurfaceWhite)
                        Text(
                            text = authState.farmerName ?: "Ramesh Pawar",
                            fontSize = 12.sp,
                            color = GreenLight
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = GreenPrimary),
                actions = {
                    if (pendingSyncCount > 0) {
                        IconButton(onClick = { homeViewModel.triggerSyncNow() }) {
                            BadgedBox(badge = {
                                Badge(containerColor = StatusPending) { Text("$pendingSyncCount") }
                            }) {
                                Icon(Icons.Default.Sync, contentDescription = "Sync", tint = SurfaceWhite)
                            }
                        }
                    } else {
                        IconButton(onClick = { homeViewModel.loadDashboardData() }) {
                            Icon(Icons.Default.Refresh, contentDescription = "Refresh", tint = SurfaceWhite)
                        }
                    }
                }
            )
        }
    ) { paddingValues ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues)
                .background(NeutralLight)
                .verticalScroll(rememberScrollState())
                .padding(16.dp)
        ) {
            // Offline Sync Banner (Visible when items waiting in local Room DB)
            if (pendingSyncCount > 0) {
                Card(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(bottom = 16.dp),
                    colors = CardDefaults.cardColors(containerColor = Color(0xFFFFF3CD)),
                    shape = RoundedCornerShape(12.dp)
                ) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(16.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Icon(Icons.Default.CloudUpload, contentDescription = null, tint = Color(0xFF856404))
                        Spacer(modifier = Modifier.width(12.dp))
                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                text = stringResource(R.string.home_pending_sync_title),
                                fontWeight = FontWeight.Bold,
                                color = Color(0xFF856404),
                                fontSize = 14.sp
                            )
                            Text(
                                text = stringResource(R.string.home_pending_sync_desc, pendingSyncCount),
                                color = Color(0xFF856404),
                                fontSize = 12.sp
                            )
                        }
                        Button(
                            onClick = { homeViewModel.triggerSyncNow() },
                            colors = ButtonDefaults.buttonColors(containerColor = GreenPrimary),
                            contentPadding = PaddingValues(horizontal = 12.dp, vertical = 6.dp)
                        ) {
                            Text(stringResource(R.string.home_sync_now), fontSize = 12.sp)
                        }
                    }
                }
            }

            // Quick Action Buttons
            Text(stringResource(R.string.home_quick_actions), fontWeight = FontWeight.Bold, fontSize = 15.sp, color = NeutralDark)
            Spacer(modifier = Modifier.height(8.dp))
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                Button(
                    onClick = onNavigateToHarvest,
                    modifier = Modifier.weight(1f).height(48.dp),
                    shape = RoundedCornerShape(10.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = GreenPrimary)
                ) {
                    Icon(Icons.Default.AddCircle, contentDescription = null, modifier = Modifier.size(18.dp))
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(stringResource(R.string.home_record_harvest), fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                }

                OutlinedButton(
                    onClick = onNavigateToFarms,
                    modifier = Modifier.weight(1f).height(48.dp),
                    shape = RoundedCornerShape(10.dp)
                ) {
                    Icon(Icons.Default.Landscape, contentDescription = null, tint = GreenPrimary, modifier = Modifier.size(18.dp))
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(stringResource(R.string.home_add_farm), fontSize = 12.sp, color = GreenPrimary, fontWeight = FontWeight.SemiBold)
                }
            }

            Spacer(modifier = Modifier.height(14.dp))

            // Conversational AI Assistant Banner Card
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable { onNavigateToAI() },
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = Color(0xFFE8F5E9)),
                border = CardDefaults.outlinedCardBorder().copy(brush = androidx.compose.ui.graphics.SolidColor(GreenPrimary.copy(alpha = 0.5f)))
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(14.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Box(
                        modifier = Modifier
                            .size(44.dp)
                            .background(GreenPrimary, shape = RoundedCornerShape(10.dp)),
                        contentAlignment = Alignment.Center
                    ) {
                        Icon(Icons.Default.SmartToy, contentDescription = null, tint = SurfaceWhite, modifier = Modifier.size(24.dp))
                    }
                    Spacer(modifier = Modifier.width(12.dp))
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = stringResource(R.string.ai_title),
                            fontWeight = FontWeight.Bold,
                            color = GreenDark,
                            fontSize = 14.sp
                        )
                        Text(
                            text = stringResource(R.string.ai_subtitle),
                            color = NeutralDark,
                            fontSize = 11.sp
                        )
                    }
                    Icon(Icons.Default.ChevronRight, contentDescription = null, tint = GreenPrimary)
                }
            }

            Spacer(modifier = Modifier.height(18.dp))

            // Summary Stats Grid
            Text(stringResource(R.string.home_overview), fontWeight = FontWeight.Bold, fontSize = 15.sp, color = NeutralDark)
            Spacer(modifier = Modifier.height(8.dp))

            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                StatCard(
                    title = stringResource(R.string.home_total_farms),
                    value = "${uiState.totalFarms}",
                    icon = Icons.Default.Agriculture,
                    iconColor = GreenPrimary,
                    modifier = Modifier.weight(1f)
                )
                StatCard(
                    title = stringResource(R.string.home_total_harvest),
                    value = "${uiState.totalHarvestQty} Qtl",
                    icon = Icons.Default.Inventory2,
                    iconColor = GreenPrimary,
                    modifier = Modifier.weight(1f)
                )
            }

            Spacer(modifier = Modifier.height(12.dp))

            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                StatCard(
                    title = stringResource(R.string.home_under_review),
                    value = "${uiState.pendingVerification}",
                    icon = Icons.Default.HourglassTop,
                    iconColor = StatusPending,
                    modifier = Modifier.weight(1f)
                )
                StatCard(
                    title = stringResource(R.string.home_verified),
                    value = "${uiState.verifiedHarvests}",
                    icon = Icons.Default.CheckCircle,
                    iconColor = StatusVerified,
                    modifier = Modifier.weight(1f)
                )
            }

            Spacer(modifier = Modifier.height(20.dp))

            // Recent Transactions Card
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = SurfaceWhite),
                elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
            ) {
                Column(modifier = Modifier.padding(16.dp)) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(stringResource(R.string.home_recent_payments), fontWeight = FontWeight.Bold, fontSize = 14.sp)
                        TextButton(onClick = onNavigateToTransactions) {
                            Text(stringResource(R.string.common_view_all), fontSize = 12.sp, color = GreenPrimary)
                        }
                    }
                    Text(
                        text = "₹ ${"%,.2f".format(uiState.recentPayments)}",
                        fontWeight = FontWeight.Bold,
                        fontSize = 24.sp,
                        color = GreenDark
                    )
                    Text(
                        text = stringResource(R.string.home_payments_desc),
                        fontSize = 12.sp,
                        color = NeutralMedium
                    )
                }
            }
        }
    }
}

@Composable
fun StatCard(
    title: String,
    value: String,
    icon: ImageVector,
    iconColor: Color,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier,
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = SurfaceWhite),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Icon(icon, contentDescription = null, tint = iconColor, modifier = Modifier.size(24.dp))
            Spacer(modifier = Modifier.height(10.dp))
            Text(text = value, fontSize = 20.sp, fontWeight = FontWeight.Bold, color = NeutralDark)
            Spacer(modifier = Modifier.height(4.dp))
            Text(text = title, fontSize = 11.sp, color = NeutralMedium, lineHeight = 14.sp)
        }
    }
}
