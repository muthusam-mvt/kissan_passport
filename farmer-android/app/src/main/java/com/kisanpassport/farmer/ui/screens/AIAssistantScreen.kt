package com.kisanpassport.farmer.ui.screens

import android.Manifest
import android.widget.Toast
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.RoundedCornerShape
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
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import com.kisanpassport.farmer.R
import com.kisanpassport.farmer.data.remote.RetrofitClient
import com.kisanpassport.farmer.data.remote.models.AIChatRequest
import com.kisanpassport.farmer.data.remote.models.AIDraftHarvest
import com.kisanpassport.farmer.data.repository.AuthRepository
import com.kisanpassport.farmer.ui.theme.*
import com.kisanpassport.farmer.ui.viewmodels.HarvestViewModel
import com.kisanpassport.farmer.util.LocaleHelper
import com.kisanpassport.farmer.util.VoiceInputManager
import kotlinx.coroutines.launch
import java.text.SimpleDateFormat
import java.util.*

data class ChatMessage(
    val id: String = UUID.randomUUID().toString(),
    val isUser: Boolean,
    val text: String,
    val draftHarvest: AIDraftHarvest? = null,
    val isReadyForConfirm: Boolean = false
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AIAssistantScreen(
    authRepository: AuthRepository,
    harvestViewModel: HarvestViewModel,
    onNavigateBack: () -> Unit
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val userLang = remember { LocaleHelper.getLanguage(context) }

    val welcomeText = context.getString(R.string.ai_welcome)

    var messages by remember {
        mutableStateOf(listOf(ChatMessage(isUser = false, text = welcomeText)))
    }
    var inputText by remember { mutableStateOf("") }
    var isLoading by remember { mutableStateOf(false) }
    var isListening by remember { mutableStateOf(false) }

    val voiceManager = remember { VoiceInputManager(context) }
    val listState = rememberLazyListState()

    val permissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { isGranted ->
        if (isGranted) {
            isListening = true
            voiceManager.startListening(
                languageCode = userLang,
                onResult = { result ->
                    isListening = false
                    inputText = result
                    Toast.makeText(context, context.getString(R.string.harvest_voice_recognized), Toast.LENGTH_SHORT).show()
                },
                onError = { err ->
                    isListening = false
                    Toast.makeText(context, err, Toast.LENGTH_SHORT).show()
                }
            )
        } else {
            Toast.makeText(context, context.getString(R.string.voice_permission_required), Toast.LENGTH_SHORT).show()
        }
    }

    fun sendMessage(msgText: String) {
        if (msgText.isBlank()) return
        val userMsg = ChatMessage(isUser = true, text = msgText.trim())
        messages = messages + userMsg
        inputText = ""
        isLoading = true

        scope.launch {
            listState.animateScrollToItem(messages.size - 1)
            try {
                val token = authRepository.getToken()
                val authHeader = if (!token.isNullOrBlank()) "Bearer $token" else null
                val req = AIChatRequest(
                    message = userMsg.text,
                    language = userLang
                )
                val resp = RetrofitClient.apiService.aiChat(authHeader, req)

                if (resp.isSuccessful && resp.body() != null) {
                    val body = resp.body()!!
                    val aiMsg = ChatMessage(
                        isUser = false,
                        text = body.reply,
                        draftHarvest = body.draftHarvest,
                        isReadyForConfirm = body.readyForConfirmation
                    )
                    messages = messages + aiMsg
                } else {
                    messages = messages + ChatMessage(isUser = false, text = context.getString(R.string.ai_connection_error))
                }
            } catch (e: Exception) {
                messages = messages + ChatMessage(isUser = false, text = context.getString(R.string.ai_offline_fallback))
            } finally {
                isLoading = false
                listState.animateScrollToItem(messages.size - 1)
            }
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Column {
                        Text(stringResource(R.string.ai_title), fontWeight = FontWeight.Bold, fontSize = 18.sp, color = SurfaceWhite)
                        Text(stringResource(R.string.ai_subtitle), fontSize = 11.sp, color = GreenLight)
                    }
                },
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
        ) {
            // Quick Suggestion Chips
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 12.dp, vertical = 8.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                AssistChip(
                    onClick = { sendMessage("What is Kisan Passport?") },
                    label = { Text(stringResource(R.string.ai_chip_what_is_kp), fontSize = 11.sp) }
                )
                AssistChip(
                    onClick = { sendMessage("How does FPO verification work?") },
                    label = { Text(stringResource(R.string.ai_chip_verification), fontSize = 11.sp) }
                )
                AssistChip(
                    onClick = { sendMessage("I harvested 40 quintals of Soybean today") },
                    label = { Text(stringResource(R.string.ai_chip_record_sample), fontSize = 11.sp) }
                )
            }

            // Message Stream
            LazyColumn(
                state = listState,
                modifier = Modifier
                    .weight(1f)
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                items(messages) { msg ->
                    ChatBubble(
                        message = msg,
                        onConfirmHarvest = { draft ->
                            val isoFormat = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss'Z'", Locale.US).apply {
                                timeZone = TimeZone.getTimeZone("UTC")
                            }
                            harvestViewModel.recordHarvestOffline(
                                farmId = draft.farmId ?: 1,
                                farmName = draft.farmName ?: "Primary Farm Plot",
                                cropName = draft.cropName,
                                variety = draft.variety ?: "Standard",
                                quantity = draft.quantity ?: 0.0,
                                unit = draft.measurementUnit,
                                harvestDate = isoFormat.format(Date()),
                                latitude = 18.1512,
                                longitude = 74.5786,
                                notes = draft.notes ?: "Recorded via conversational AI assistant"
                            )
                            messages = messages + ChatMessage(
                                isUser = false,
                                text = context.getString(R.string.ai_saved_message)
                            )
                            Toast.makeText(context, context.getString(R.string.ai_saved_toast), Toast.LENGTH_SHORT).show()
                        }
                    )
                }

                if (isLoading) {
                    item {
                        Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.padding(8.dp)) {
                            CircularProgressIndicator(modifier = Modifier.size(16.dp), color = GreenPrimary)
                            Spacer(modifier = Modifier.width(8.dp))
                            Text(stringResource(R.string.ai_processing), fontSize = 12.sp, color = NeutralMedium)
                        }
                    }
                }
            }

            // Bottom Input Bar with Voice Microphone
            Surface(
                color = SurfaceWhite,
                shadowElevation = 8.dp,
                modifier = Modifier.fillMaxWidth()
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(12.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    IconButton(
                        onClick = {
                            if (isListening) {
                                voiceManager.stopListening()
                                isListening = false
                            } else {
                                permissionLauncher.launch(Manifest.permission.RECORD_AUDIO)
                            }
                        }
                    ) {
                        Icon(
                            if (isListening) Icons.Default.MicOff else Icons.Default.Mic,
                            contentDescription = "Voice Input",
                            tint = if (isListening) Color.Red else GreenPrimary
                        )
                    }

                    OutlinedTextField(
                        value = inputText,
                        onValueChange = { inputText = it },
                        placeholder = { Text(stringResource(R.string.ai_placeholder), fontSize = 12.sp) },
                        modifier = Modifier.weight(1f),
                        shape = RoundedCornerShape(20.dp),
                        maxLines = 3
                    )

                    Spacer(modifier = Modifier.width(8.dp))

                    IconButton(
                        onClick = { sendMessage(inputText) },
                        enabled = inputText.isNotBlank()
                    ) {
                        Icon(Icons.Default.Send, contentDescription = "Send", tint = if (inputText.isNotBlank()) GreenPrimary else NeutralMedium)
                    }
                }
            }
        }
    }
}

@Composable
fun ChatBubble(
    message: ChatMessage,
    onConfirmHarvest: (AIDraftHarvest) -> Unit
) {
    val align = if (message.isUser) Alignment.End else Alignment.Start
    val bg = if (message.isUser) GreenPrimary else SurfaceWhite
    val textColor = if (message.isUser) SurfaceWhite else NeutralDark

    Column(
        modifier = Modifier.fillMaxWidth(),
        horizontalAlignment = align
    ) {
        Card(
            colors = CardDefaults.cardColors(containerColor = bg),
            shape = RoundedCornerShape(
                topStart = 16.dp,
                topEnd = 16.dp,
                bottomStart = if (message.isUser) 16.dp else 2.dp,
                bottomEnd = if (message.isUser) 2.dp else 16.dp
            ),
            elevation = CardDefaults.cardElevation(defaultElevation = 1.dp),
            modifier = Modifier.widthIn(max = 300.dp)
        ) {
            Column(modifier = Modifier.padding(12.dp)) {
                Text(
                    text = message.text,
                    color = textColor,
                    fontSize = 13.sp,
                    lineHeight = 18.sp
                )

                // If Draft Harvest is attached
                if (message.draftHarvest != null && message.isReadyForConfirm) {
                    val d = message.draftHarvest
                    Spacer(modifier = Modifier.height(10.dp))
                    Card(
                        colors = CardDefaults.cardColors(containerColor = GreenBackground),
                        shape = RoundedCornerShape(8.dp)
                    ) {
                        Column(modifier = Modifier.padding(10.dp)) {
                            Text("🌾 ${stringResource(R.string.ai_draft_ready)}", fontWeight = FontWeight.Bold, fontSize = 12.sp, color = GreenDark)
                            Spacer(modifier = Modifier.height(4.dp))
                            Text(stringResource(R.string.ai_draft_farm, d.farmName ?: stringResource(R.string.common_unknown)), fontSize = 11.sp, color = GreenDark)
                            Text(stringResource(R.string.ai_draft_crop, d.cropName, d.variety ?: ""), fontSize = 11.sp, color = GreenDark)

                            Spacer(modifier = Modifier.height(8.dp))
                            Button(
                                onClick = { onConfirmHarvest(d) },
                                colors = ButtonDefaults.buttonColors(containerColor = GreenPrimary),
                                shape = RoundedCornerShape(6.dp),
                                contentPadding = PaddingValues(horizontal = 12.dp, vertical = 6.dp)
                            ) {
                                Text(stringResource(R.string.ai_confirm_button), fontSize = 11.sp, fontWeight = FontWeight.Bold)
                            }
                        }
                    }
                }
            }
        }
    }
}
