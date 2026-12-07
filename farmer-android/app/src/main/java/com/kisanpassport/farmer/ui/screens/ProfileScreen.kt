package com.kisanpassport.farmer.ui.screens

import android.app.Activity
import android.widget.Toast
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ExitToApp
import androidx.compose.material.icons.filled.Language
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.Security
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
import com.kisanpassport.farmer.data.remote.models.UserProfileResponse
import com.kisanpassport.farmer.data.repository.AuthRepository
import com.kisanpassport.farmer.ui.theme.*
import com.kisanpassport.farmer.util.LocaleHelper
import kotlinx.coroutines.launch

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ProfileScreen(
    authRepository: AuthRepository,
    onLogout: () -> Unit
) {
    val context = LocalContext.current
    var profile by remember { mutableStateOf<UserProfileResponse?>(null) }
    var selectedLanguage by remember { mutableStateOf(LocaleHelper.getLanguage(context)) }
    val scope = rememberCoroutineScope()

    LaunchedEffect(Unit) {
        scope.launch {
            val res = authRepository.getProfile()
            res.onSuccess { profile = it }
        }
    }

    fun changeLanguage(langCode: String) {
        selectedLanguage = langCode
        val updatedContext = LocaleHelper.setLanguage(context, langCode)
        Toast.makeText(updatedContext, updatedContext.getString(R.string.profile_language_updated), Toast.LENGTH_SHORT).show()
        (context as? Activity)?.recreate()
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(stringResource(R.string.profile_title), fontWeight = FontWeight.Bold, fontSize = 18.sp, color = SurfaceWhite) },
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
            // Farmer Avatar & Name Card
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = SurfaceWhite),
                elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(20.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Box(
                        modifier = Modifier
                            .size(60.dp)
                            .background(GreenBackground, shape = CircleShape),
                        contentAlignment = Alignment.Center
                    ) {
                        Icon(Icons.Default.Person, contentDescription = null, tint = GreenDark, modifier = Modifier.size(36.dp))
                    }

                    Spacer(modifier = Modifier.width(16.dp))

                    Column {
                        Text(
                            text = profile?.fullName ?: authRepository.getFarmerName() ?: "Ramesh Pawar",
                            fontWeight = FontWeight.Bold,
                            fontSize = 18.sp,
                            color = NeutralDark
                        )
                        Text(
                            text = "${stringResource(R.string.profile_farmer_id)}: ${profile?.farmerProfile?.farmerId ?: authRepository.getFarmerId() ?: "KP-FMR-2026-0001"}",
                            fontSize = 12.sp,
                            color = GreenPrimary,
                            fontWeight = FontWeight.SemiBold
                        )
                        Text(
                            text = "FPO: ${profile?.organizationName ?: "Sahyadri Farmers Producer Co."}",
                            fontSize = 12.sp,
                            color = NeutralMedium
                        )
                    }
                }
            }

            // Language Selection Card
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = SurfaceWhite),
                elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
            ) {
                Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(Icons.Default.Language, contentDescription = null, tint = GreenPrimary, modifier = Modifier.size(20.dp))
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(stringResource(R.string.profile_language), fontWeight = FontWeight.Bold, fontSize = 14.sp)
                    }
                    HorizontalDivider(color = NeutralLight)

                    val languages = listOf(
                        "en" to "English",
                        "hi" to "हिन्दी",
                        "mr" to "मराठी",
                        "ta" to "தமிழ்",
                        "te" to "తెలుగు",
                        "kn" to "ಕನ್ನಡ",
                        "ml" to "മലയാളം",
                        "bn" to "বাংলা",
                        "gu" to "ગુજરાતી",
                        "pa" to "ਪੰਜਾਬੀ"
                    )
                    languages.chunked(2).forEach { rowLangs ->
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            rowLangs.forEach { (code, label) ->
                                FilterChip(
                                    selected = selectedLanguage == code,
                                    onClick = { changeLanguage(code) },
                                    label = { Text(label, fontSize = 12.sp, maxLines = 1) },
                                    modifier = Modifier.weight(1f)
                                )
                            }
                        }
                    }
                }
            }

            // Location & Identity Details
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = SurfaceWhite),
                elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
            ) {
                Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Text(stringResource(R.string.profile_personal_details), fontWeight = FontWeight.Bold, fontSize = 14.sp)
                    HorizontalDivider(color = NeutralLight)

                    Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                        Text(stringResource(R.string.login_phone), fontSize = 13.sp, color = NeutralMedium)
                        Text(profile?.phoneNumber ?: "9876543210", fontSize = 13.sp, fontWeight = FontWeight.Medium)
                    }
                    Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                        Text(stringResource(R.string.register_village), fontSize = 13.sp, color = NeutralMedium)
                        Text(profile?.farmerProfile?.village ?: "Baramati", fontSize = 13.sp, fontWeight = FontWeight.Medium)
                    }
                    Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                        Text(stringResource(R.string.register_district), fontSize = 13.sp, color = NeutralMedium)
                        Text("${profile?.farmerProfile?.district ?: "Pune"}, Maharashtra", fontSize = 13.sp, fontWeight = FontWeight.Medium)
                    }
                }
            }

            // Data Sharing & Consent Card
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = SurfaceWhite),
                elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
            ) {
                Column(modifier = Modifier.padding(16.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(Icons.Default.Security, contentDescription = null, tint = GreenPrimary, modifier = Modifier.size(18.dp))
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(stringResource(R.string.profile_consent_title), fontWeight = FontWeight.Bold, fontSize = 14.sp)
                    }
                    Spacer(modifier = Modifier.height(8.dp))
                    Text(
                        text = stringResource(R.string.profile_consent_desc),
                        fontSize = 12.sp,
                        color = NeutralMedium,
                        lineHeight = 16.sp
                    )
                }
            }

            Spacer(modifier = Modifier.height(8.dp))

            // Logout Button
            OutlinedButton(
                onClick = onLogout,
                modifier = Modifier
                    .fillMaxWidth()
                    .height(48.dp),
                shape = RoundedCornerShape(10.dp),
                colors = ButtonDefaults.outlinedButtonColors(contentColor = MaterialTheme.colorScheme.error)
            ) {
                Icon(Icons.Default.ExitToApp, contentDescription = null, modifier = Modifier.size(18.dp))
                Spacer(modifier = Modifier.width(8.dp))
                Text(stringResource(R.string.profile_logout), fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
            }
        }
    }
}
