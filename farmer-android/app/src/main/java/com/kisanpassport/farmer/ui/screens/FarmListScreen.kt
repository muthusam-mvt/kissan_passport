package com.kisanpassport.farmer.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Landscape
import androidx.compose.material.icons.filled.LocationOn
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import com.kisanpassport.farmer.R
import com.kisanpassport.farmer.data.local.FarmEntity
import com.kisanpassport.farmer.ui.theme.*
import com.kisanpassport.farmer.ui.viewmodels.FarmViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FarmListScreen(
    farmViewModel: FarmViewModel,
    onNavigateToAddFarm: () -> Unit
) {
    val farms by farmViewModel.farmsList.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(stringResource(R.string.farm_title), fontWeight = FontWeight.Bold, fontSize = 18.sp, color = SurfaceWhite) },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = GreenPrimary)
            )
        },
        floatingActionButton = {
            FloatingActionButton(
                onClick = onNavigateToAddFarm,
                containerColor = GreenPrimary,
                contentColor = SurfaceWhite
            ) {
                Icon(Icons.Default.Add, contentDescription = stringResource(R.string.farm_add_fab))
            }
        }
    ) { paddingValues ->
        if (farms.isEmpty()) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(paddingValues)
                    .background(NeutralLight),
                contentAlignment = Alignment.Center
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Icon(Icons.Default.Landscape, contentDescription = null, tint = NeutralMedium, modifier = Modifier.size(56.dp))
                    Spacer(modifier = Modifier.height(12.dp))
                    Text(stringResource(R.string.farm_empty_title), fontWeight = FontWeight.Bold, color = NeutralDark)
                    Text(stringResource(R.string.farm_empty), color = NeutralMedium, fontSize = 13.sp)
                }
            }
        } else {
            LazyColumn(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(paddingValues)
                    .background(NeutralLight)
                    .padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                items(farms) { farm ->
                    FarmCard(farm = farm)
                }
            }
        }
    }
}

@Composable
fun FarmCard(farm: FarmEntity) {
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
                Text(farm.farmName, fontWeight = FontWeight.Bold, fontSize = 16.sp, color = GreenDark)
                AssistChip(
                    onClick = {},
                    label = { Text(farm.cropType, fontSize = 12.sp) },
                    colors = AssistChipDefaults.assistChipColors(containerColor = GreenBackground)
                )
            }

            Spacer(modifier = Modifier.height(6.dp))

            Text(stringResource(R.string.farm_area_value, farm.area.toString(), farm.measurementUnit), fontSize = 14.sp, color = NeutralDark)
            Text(stringResource(R.string.farm_village_value, farm.village, farm.district), fontSize = 13.sp, color = NeutralMedium)

            if (farm.latitude != null && farm.longitude != null) {
                Spacer(modifier = Modifier.height(8.dp))
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.LocationOn, contentDescription = null, tint = GreenPrimary, modifier = Modifier.size(16.dp))
                    Spacer(modifier = Modifier.width(4.dp))
                    Text(
                        text = "GPS: ${"%.4f".format(farm.latitude)}, ${"%.4f".format(farm.longitude)}",
                        fontSize = 12.sp,
                        color = GreenPrimary,
                        fontWeight = FontWeight.Medium
                    )
                }
            }
        }
    }
}
