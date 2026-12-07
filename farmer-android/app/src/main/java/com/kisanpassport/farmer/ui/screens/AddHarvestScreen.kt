package com.kisanpassport.farmer.ui.screens

import android.Manifest
import android.widget.Toast
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.Mic
import androidx.compose.material.icons.filled.MicOff
import androidx.compose.material.icons.filled.MyLocation
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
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
import com.kisanpassport.farmer.ui.viewmodels.HarvestViewModel
import com.kisanpassport.farmer.util.LocaleHelper
import com.kisanpassport.farmer.util.VoiceInputManager
import java.text.SimpleDateFormat
import java.util.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AddHarvestScreen(
    harvestViewModel: HarvestViewModel,
    farmViewModel: FarmViewModel,
    onNavigateBack: () -> Unit
) {
    val context = LocalContext.current
    val addState by harvestViewModel.addHarvestState.collectAsState()
    val farms by farmViewModel.farmsList.collectAsState()
    val userLang = remember { LocaleHelper.getLanguage(context) }

    var selectedFarmId by remember { mutableStateOf<Int?>(null) }
    var selectedFarmName by remember { mutableStateOf("Primary Farm Plot") }
    var cropName by remember { mutableStateOf("Soybean") }
    var variety by remember { mutableStateOf("JS-335") }
    var quantity by remember { mutableStateOf("") }
    var unit by remember { mutableStateOf("Quintals") }
    var notes by remember { mutableStateOf("") }
    var latitude by remember { mutableStateOf<Double?>(18.1512) }
    var longitude by remember { mutableStateOf<Double?>(74.5786) }

    // Voice recognition states
    var isListening by remember { mutableStateOf(false) }
    var activeVoiceField by remember { mutableStateOf<String?>(null) } // "crop", "variety", "notes"
    val voiceManager = remember { VoiceInputManager(context) }

    val permissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { isGranted ->
        if (isGranted && activeVoiceField != null) {
            isListening = true
            voiceManager.startListening(
                languageCode = userLang,
                onResult = { result ->
                    isListening = false
                    when (activeVoiceField) {
                        "crop" -> cropName = result
                        "variety" -> variety = result
                        "notes" -> notes = if (notes.isBlank()) result else "$notes, $result"
                    }
                    activeVoiceField = null
                    Toast.makeText(context, context.getString(R.string.harvest_voice_recognized), Toast.LENGTH_SHORT).show()
                },
                onError = { err ->
                    isListening = false
                    activeVoiceField = null
                    Toast.makeText(context, err, Toast.LENGTH_SHORT).show()
                }
            )
        } else {
            Toast.makeText(context, context.getString(R.string.voice_permission_required), Toast.LENGTH_SHORT).show()
            activeVoiceField = null
        }
    }

    fun triggerVoiceForField(field: String) {
        activeVoiceField = field
        permissionLauncher.launch(Manifest.permission.RECORD_AUDIO)
    }

    // Initialize default farm if available
    LaunchedEffect(farms) {
        if (farms.isNotEmpty() && selectedFarmId == null) {
            val f = farms.first()
            selectedFarmId = f.remoteId ?: f.localId.toInt()
            selectedFarmName = f.farmName
            if (f.latitude != null) latitude = f.latitude
            if (f.longitude != null) longitude = f.longitude
        }
    }

    LaunchedEffect(addState.isSuccess) {
        if (addState.isSuccess) {
            harvestViewModel.resetAddState()
            onNavigateBack()
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(stringResource(R.string.harvest_add_title), fontWeight = FontWeight.Bold, fontSize = 18.sp, color = SurfaceWhite) },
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
            // Offline Notification Banner
            Card(
                colors = CardDefaults.cardColors(containerColor = GreenBackground),
                shape = RoundedCornerShape(10.dp)
            ) {
                Row(modifier = Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        text = stringResource(R.string.harvest_offline_banner),
                        fontSize = 11.sp,
                        color = GreenDark,
                        lineHeight = 15.sp
                    )
                }
            }

            // Voice Listening Live Notification
            AnimatedVisibility(visible = isListening) {
                Card(
                    colors = CardDefaults.cardColors(containerColor = Color(0xFFE8F5E9)),
                    shape = RoundedCornerShape(10.dp),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Row(
                        modifier = Modifier.padding(12.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Icon(Icons.Default.Mic, contentDescription = null, tint = GreenPrimary)
                            Spacer(modifier = Modifier.width(8.dp))
                            Text(
                                text = "${stringResource(R.string.voice_listening)} (${activeVoiceField?.uppercase()})…",
                                color = GreenDark,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Bold
                            )
                        }
                        IconButton(onClick = {
                            voiceManager.stopListening()
                            isListening = false
                            activeVoiceField = null
                        }) {
                            Icon(Icons.Default.MicOff, contentDescription = "Stop", tint = Color.Red)
                        }
                    }
                }
            }

            // Field 1: Crop Name with Voice Microphone Input
            OutlinedTextField(
                value = cropName,
                onValueChange = { cropName = it },
                label = { Text(stringResource(R.string.harvest_crop_label)) },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(10.dp),
                trailingIcon = {
                    IconButton(onClick = { triggerVoiceForField("crop") }) {
                        Icon(
                            Icons.Default.Mic,
                            contentDescription = "Voice Input for Crop",
                            tint = if (activeVoiceField == "crop") GreenPrimary else NeutralMedium
                        )
                    }
                }
            )

            // Field 2: Crop Variety with Voice Microphone Input
            OutlinedTextField(
                value = variety,
                onValueChange = { variety = it },
                label = { Text(stringResource(R.string.harvest_variety_label)) },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(10.dp),
                trailingIcon = {
                    IconButton(onClick = { triggerVoiceForField("variety") }) {
                        Icon(
                            Icons.Default.Mic,
                            contentDescription = "Voice Input for Variety",
                            tint = if (activeVoiceField == "variety") GreenPrimary else NeutralMedium
                        )
                    }
                }
            )

            // Field 3: Quantity and Unit
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                OutlinedTextField(
                    value = quantity,
                    onValueChange = { quantity = it },
                    label = { Text(stringResource(R.string.harvest_quantity_label)) },
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                    modifier = Modifier.weight(1.2f),
                    shape = RoundedCornerShape(10.dp)
                )

                OutlinedTextField(
                    value = unit,
                    onValueChange = { unit = it },
                    label = { Text(stringResource(R.string.harvest_unit_label)) },
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(10.dp)
                )
            }

            // Farm Selection Info
            OutlinedTextField(
                value = selectedFarmName,
                onValueChange = {},
                readOnly = true,
                label = { Text(stringResource(R.string.harvest_farm_label)) },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(10.dp)
            )

            // GPS Location Card
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = SurfaceWhite)
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(16.dp),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Column {
                        Text(stringResource(R.string.harvest_gps_label), fontWeight = FontWeight.Bold, fontSize = 13.sp)
                        Text(
                            text = if (latitude != null) "Lat: ${"%.4f".format(latitude)}, Lng: ${"%.4f".format(longitude)}" else stringResource(R.string.harvest_gps_not_captured),
                            fontSize = 12.sp,
                            color = GreenPrimary
                        )
                    }

                    Button(
                        onClick = {
                            latitude = 18.1512 + (Math.random() - 0.5) * 0.005
                            longitude = 74.5786 + (Math.random() - 0.5) * 0.005
                            Toast.makeText(context, context.getString(R.string.harvest_gps_updated), Toast.LENGTH_SHORT).show()
                        },
                        colors = ButtonDefaults.buttonColors(containerColor = GreenPrimary),
                        shape = RoundedCornerShape(8.dp)
                    ) {
                        Icon(Icons.Default.MyLocation, contentDescription = null, modifier = Modifier.size(16.dp))
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(stringResource(R.string.harvest_gps_tag), fontSize = 12.sp)
                    }
                }
            }

            // Field 4: Additional Notes with Voice Microphone Input
            OutlinedTextField(
                value = notes,
                onValueChange = { notes = it },
                label = { Text(stringResource(R.string.harvest_notes_label)) },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(10.dp),
                minLines = 3,
                trailingIcon = {
                    IconButton(onClick = { triggerVoiceForField("notes") }) {
                        Icon(
                            Icons.Default.Mic,
                            contentDescription = "Voice Input for Notes",
                            tint = if (activeVoiceField == "notes") GreenPrimary else NeutralMedium
                        )
                    }
                }
            )

            if (addState.errorMessage != null) {
                Text(addState.errorMessage!!, color = MaterialTheme.colorScheme.error, fontSize = 13.sp)
            }

            Spacer(modifier = Modifier.height(8.dp))

            // Submit Button
            Button(
                onClick = {
                    val qtyVal = quantity.toDoubleOrNull() ?: 0.0
                    val isoFormat = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss'Z'", Locale.US).apply {
                        timeZone = TimeZone.getTimeZone("UTC")
                    }
                    val harvestDateIso = isoFormat.format(Date())

                    harvestViewModel.recordHarvestOffline(
                        farmId = selectedFarmId ?: 1,
                        farmName = selectedFarmName,
                        cropName = cropName,
                        variety = variety,
                        quantity = qtyVal,
                        unit = unit,
                        harvestDate = harvestDateIso,
                        latitude = latitude,
                        longitude = longitude,
                        notes = notes.ifBlank { "Field harvest logged via mobile" }
                    )
                },
                modifier = Modifier
                    .fillMaxWidth()
                    .height(52.dp),
                shape = RoundedCornerShape(10.dp),
                colors = ButtonDefaults.buttonColors(containerColor = GreenPrimary),
                enabled = !addState.isSaving && quantity.isNotBlank() && cropName.isNotBlank()
            ) {
                if (addState.isSaving) {
                    CircularProgressIndicator(color = SurfaceWhite, modifier = Modifier.size(24.dp))
                } else {
                    Text(stringResource(R.string.harvest_save_button), fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
                }
            }
        }
    }
}
