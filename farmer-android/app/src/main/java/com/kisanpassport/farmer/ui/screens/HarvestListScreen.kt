package com.kisanpassport.farmer.ui.screens

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.kisanpassport.farmer.R
import com.kisanpassport.farmer.data.local.HarvestEntity
import com.kisanpassport.farmer.ui.theme.*
import com.kisanpassport.farmer.ui.viewmodels.HarvestViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HarvestListScreen(
    harvestViewModel: HarvestViewModel,
    onNavigateToAddHarvest: () -> Unit
) {
    val harvests by harvestViewModel.harvestsList.collectAsState()
    val pendingCount by harvestViewModel.pendingCount.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(stringResource(R.string.harvest_title), fontWeight = FontWeight.Bold, fontSize = 18.sp, color = SurfaceWhite) },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = GreenPrimary),
                actions = {
                    IconButton(onClick = { harvestViewModel.refreshHarvests() }) {
                        Icon(Icons.Default.Refresh, contentDescription = "Refresh", tint = SurfaceWhite)
                    }
                }
            )
        },
        floatingActionButton = {
            FloatingActionButton(
                onClick = onNavigateToAddHarvest,
                containerColor = GreenPrimary,
                contentColor = SurfaceWhite
            ) {
                Icon(Icons.Default.Add, contentDescription = "Record Harvest")
            }
        }
    ) { paddingValues ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues)
                .background(NeutralLight)
        ) {
            // Offline Status Summary Bar
            Surface(
                color = if (pendingCount > 0) Color(0xFFFFF3CD) else GreenBackground,
                modifier = Modifier.fillMaxWidth()
            ) {
                Row(
                    modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Icon(
                        if (pendingCount > 0) Icons.Default.CloudQueue else Icons.Default.CloudDone,
                        contentDescription = null,
                        tint = if (pendingCount > 0) Color(0xFF856404) else GreenDark,
                        modifier = Modifier.size(18.dp)
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(
                        text = if (pendingCount > 0) stringResource(R.string.harvest_pending_sync_banner, pendingCount) else stringResource(R.string.harvest_all_synced_banner),
                        fontSize = 12.sp,
                        color = if (pendingCount > 0) Color(0xFF856404) else GreenDark,
                        fontWeight = FontWeight.Medium
                    )
                }
            }

            if (harvests.isEmpty()) {
                Box(
                    modifier = Modifier.fillMaxSize(),
                    contentAlignment = Alignment.Center
                ) {
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Icon(Icons.Default.Inventory, contentDescription = null, tint = NeutralMedium, modifier = Modifier.size(56.dp))
                        Spacer(modifier = Modifier.height(12.dp))
                        Text(stringResource(R.string.harvest_empty), fontWeight = FontWeight.Bold, color = NeutralDark)
                    }
                }
            } else {
                LazyColumn(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    items(harvests) { harvest ->
                        HarvestCard(harvest = harvest)
                    }
                }
            }
        }
    }
}

@Composable
fun HarvestCard(harvest: HarvestEntity) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = SurfaceWhite),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            // Header with Harvest ID and Sync Badge
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = harvest.harvestIdCode ?: stringResource(R.string.harvest_offline_pending_id),
                    fontWeight = FontWeight.Bold,
                    fontSize = 15.sp,
                    color = GreenDark
                )

                // Sync status pill
                SyncStatusPill(status = harvest.syncStatus)
            }

            Spacer(modifier = Modifier.height(8.dp))

            // Crop Name & Quantity
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column {
                    Text(
                        text = "${harvest.cropName} ${if (!harvest.variety.isNullOrBlank()) "(${harvest.variety})" else ""}",
                        fontSize = 16.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = NeutralDark
                    )
                    Text(stringResource(R.string.harvest_farm_plot_prefix, harvest.farmName), fontSize = 12.sp, color = NeutralMedium)
                }

                Text(
                    text = "${harvest.quantity} ${harvest.measurementUnit}",
                    fontSize = 18.sp,
                    fontWeight = FontWeight.Bold,
                    color = GreenPrimary
                )
            }

            Spacer(modifier = Modifier.height(10.dp))
            HorizontalDivider(color = NeutralLight)
            Spacer(modifier = Modifier.height(10.dp))

            // Footer with Verification Status
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                FpoStatusBadge(serverStatus = harvest.serverStatus, grade = harvest.qualityGrade)

                if (harvest.latitude != null && harvest.longitude != null) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(Icons.Default.GpsFixed, contentDescription = null, tint = GreenPrimary, modifier = Modifier.size(14.dp))
                        Spacer(modifier = Modifier.width(4.dp))
                        Text(stringResource(R.string.harvest_geo_tagged), fontSize = 11.sp, color = GreenPrimary)
                    }
                }
            }

            if (!harvest.publicTraceUrl.isNullOrBlank()) {
                val context = LocalContext.current
                Spacer(modifier = Modifier.height(8.dp))
                AssistChip(
                    onClick = {
                        val intent = Intent(Intent.ACTION_VIEW, Uri.parse(harvest.publicTraceUrl))
                        context.startActivity(intent)
                    },
                    leadingIcon = {
                        Icon(Icons.Default.QrCode, contentDescription = null, tint = GreenDark, modifier = Modifier.size(16.dp))
                    },
                    label = {
                        Text(
                            text = stringResource(R.string.harvest_qr_trace_prefix, harvest.batchId ?: stringResource(R.string.harvest_view_certificate)),
                            fontSize = 11.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = GreenDark
                        )
                    },
                    colors = AssistChipDefaults.assistChipColors(containerColor = GreenBackground)
                )
            }
        }
    }
}

@Composable
fun SyncStatusPill(status: String) {
    val (bgColor, textColor, label) = when (status) {
        "SYNCED" -> Triple(Color(0xFFD4EDDA), Color(0xFF155724), stringResource(R.string.status_synced))
        "PENDING_SYNC" -> Triple(Color(0xFFFFF3CD), Color(0xFF856404), stringResource(R.string.status_pending_sync))
        else -> Triple(Color(0xFFF8D7DA), Color(0xFF721C24), stringResource(R.string.status_sync_failed))
    }

    Surface(
        color = bgColor,
        shape = RoundedCornerShape(12.dp)
    ) {
        Text(
            text = label,
            color = textColor,
            fontSize = 11.sp,
            fontWeight = FontWeight.Medium,
            modifier = Modifier.padding(horizontal = 8.dp, vertical = 3.dp)
        )
    }
}

@Composable
fun FpoStatusBadge(serverStatus: String, grade: String?) {
    val (badgeColor, text) = when (serverStatus) {
        "VERIFIED" -> Pair(StatusVerified, "${stringResource(R.string.status_verified)} ${if (!grade.isNullOrBlank()) "($grade)" else ""}")
        "REJECTED" -> Pair(StatusRejected, stringResource(R.string.status_rejected))
        else -> Pair(StatusPending, stringResource(R.string.status_under_review))
    }

    Row(verticalAlignment = Alignment.CenterVertically) {
        Box(
            modifier = Modifier
                .size(8.dp)
                .background(badgeColor, shape = RoundedCornerShape(4.dp))
        )
        Spacer(modifier = Modifier.width(6.dp))
        Text(text = text, fontSize = 12.sp, fontWeight = FontWeight.Medium, color = NeutralDark)
    }
}
