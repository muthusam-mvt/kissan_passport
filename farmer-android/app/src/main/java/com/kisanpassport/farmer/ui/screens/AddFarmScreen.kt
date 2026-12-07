package com.kisanpassport.farmer.ui.screens

import android.widget.Toast
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.MyLocation
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import com.kisanpassport.farmer.R
import com.kisanpassport.farmer.ui.theme.*
import com.kisanpassport.farmer.ui.viewmodels.FarmViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AddFarmScreen(
    farmViewModel: FarmViewModel,
    onNavigateBack: () -> Unit
) {
    val context = LocalContext.current
    val addState by farmViewModel.addFarmState.collectAsState()

    var farmName by remember { mutableStateOf("") }
    var cropType by remember { mutableStateOf("Soybean") }
    var area by remember { mutableStateOf("") }
    var unit by remember { mutableStateOf("Acres") }
    var village by remember { mutableStateOf("Baramati") }
    var district by remember { mutableStateOf("Pune") }
    var latitude by remember { mutableStateOf<Double?>(null) }
    var longitude by remember { mutableStateOf<Double?>(null) }

    LaunchedEffect(addState.isSuccess) {
        if (addState.isSuccess) {
            farmViewModel.resetAddState()
            onNavigateBack()
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(stringResource(R.string.farm_add_title), fontWeight = FontWeight.Bold, fontSize = 18.sp, color = SurfaceWhite) },
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(Icons.Default.ArrowBack, contentDescription = "Back", tint = SurfaceWhite)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = GreenPrimary)
            )
        }
    ) { paddingValues ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues)
                .background(NeutralLight)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            OutlinedTextField(
                value = farmName,
                onValueChange = { farmName = it },
                label = { Text(stringResource(R.string.farm_name_label)) },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(10.dp)
            )

            OutlinedTextField(
                value = cropType,
                onValueChange = { cropType = it },
                label = { Text(stringResource(R.string.farm_crop_label)) },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(10.dp)
            )

            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                OutlinedTextField(
                    value = area,
                    onValueChange = { area = it },
                    label = { Text(stringResource(R.string.farm_area_label)) },
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(10.dp)
                )

                OutlinedTextField(
                    value = unit,
                    onValueChange = { unit = it },
                    label = { Text(stringResource(R.string.farm_unit_label)) },
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(10.dp)
                )
            }

            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                OutlinedTextField(
                    value = village,
                    onValueChange = { village = it },
                    label = { Text(stringResource(R.string.farm_village_label)) },
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(10.dp)
                )

                OutlinedTextField(
                    value = district,
                    onValueChange = { district = it },
                    label = { Text(stringResource(R.string.farm_district_label)) },
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(10.dp)
                )
            }

            // GPS Capture Card
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = SurfaceWhite)
            ) {
                Column(modifier = Modifier.padding(16.dp)) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Column {
                            Text(stringResource(R.string.farm_gps_title), fontWeight = FontWeight.Bold, fontSize = 14.sp)
                            Text(
                                text = if (latitude != null) "Lat: ${"%.5f".format(latitude)}, Lng: ${"%.5f".format(longitude)}" else stringResource(R.string.farm_gps_not_captured),
                                fontSize = 12.sp,
                                color = if (latitude != null) GreenPrimary else NeutralMedium
                            )
                        }

                        Button(
                            onClick = {
                                latitude = 18.1512 + (Math.random() - 0.5) * 0.01
                                longitude = 74.5786 + (Math.random() - 0.5) * 0.01
                                Toast.makeText(context, context.getString(R.string.farm_gps_tagged), Toast.LENGTH_SHORT).show()
                            },
                            colors = ButtonDefaults.buttonColors(containerColor = GreenPrimary),
                            shape = RoundedCornerShape(8.dp)
                        ) {
                            Icon(Icons.Default.MyLocation, contentDescription = null, modifier = Modifier.size(16.dp))
                            Spacer(modifier = Modifier.width(6.dp))
                            Text(stringResource(R.string.farm_gps_capture), fontSize = 12.sp)
                        }
                    }
                }
            }

            if (addState.errorMessage != null) {
                Text(addState.errorMessage!!, color = MaterialTheme.colorScheme.error, fontSize = 13.sp)
            }

            Spacer(modifier = Modifier.height(8.dp))

            Button(
                onClick = {
                    val areaVal = area.toDoubleOrNull() ?: 0.0
                    farmViewModel.addFarm(
                        farmName = farmName.ifBlank { "Farm Plot 1" },
                        cropType = cropType,
                        area = areaVal,
                        unit = unit,
                        village = village,
                        district = district,
                        lat = latitude ?: 18.1512,
                        lng = longitude ?: 74.5786
                    )
                },
                modifier = Modifier
                    .fillMaxWidth()
                    .height(50.dp),
                shape = RoundedCornerShape(10.dp),
                colors = ButtonDefaults.buttonColors(containerColor = GreenPrimary),
                enabled = !addState.isSaving && farmName.isNotBlank() && area.isNotBlank()
            ) {
                if (addState.isSaving) {
                    CircularProgressIndicator(color = SurfaceWhite, modifier = Modifier.size(24.dp))
                } else {
                    Text(stringResource(R.string.farm_save_button), fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
                }
            }
        }
    }
}
