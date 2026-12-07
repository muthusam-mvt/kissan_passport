package com.kisanpassport.farmer.util

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.os.Bundle
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.widget.Toast
import com.kisanpassport.farmer.R
import java.util.Locale

class VoiceInputManager(private val context: Context) {

    private var speechRecognizer: SpeechRecognizer? = null

    fun isSpeechAvailable(): Boolean {
        return SpeechRecognizer.isRecognitionAvailable(context)
    }

    fun startListening(
        languageCode: String = "en",
        onResult: (String) -> Unit,
        onError: (String) -> Unit = {}
    ) {
        if (!isSpeechAvailable()) {
            onError(context.getString(R.string.voice_unavailable))
            Toast.makeText(context, context.getString(R.string.voice_service_unavailable), Toast.LENGTH_SHORT).show()
            return
        }

        stopListening()

        speechRecognizer = SpeechRecognizer.createSpeechRecognizer(context).apply {
            setRecognitionListener(object : RecognitionListener {
                override fun onReadyForSpeech(params: Bundle?) {}
                override fun onBeginningOfSpeech() {}
                override fun onRmsChanged(rmsdB: Float) {}
                override fun onBufferReceived(buffer: ByteArray?) {}
                override fun onEndOfSpeech() {}

                override fun onError(error: Int) {
                    val message = when (error) {
                        SpeechRecognizer.ERROR_NO_MATCH -> context.getString(R.string.voice_no_match)
                        SpeechRecognizer.ERROR_NETWORK -> context.getString(R.string.voice_network_error)
                        SpeechRecognizer.ERROR_AUDIO -> context.getString(R.string.voice_audio_error)
                        SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS -> context.getString(R.string.voice_permission_required)
                        else -> context.getString(R.string.voice_paused)
                    }
                    onError(message)
                }

                override fun onResults(results: Bundle?) {
                    val matches = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                    if (!matches.isNullOrEmpty()) {
                        val recognizedText = matches[0]
                        onResult(recognizedText)
                    } else {
                        onError(context.getString(R.string.voice_unrecognized))
                    }
                }

                override fun onPartialResults(partialResults: Bundle?) {}
                override fun onEvent(eventType: Int, params: Bundle?) {}
            })
        }

        val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            val localeTag = when (languageCode.split("-", "_").firstOrNull()?.lowercase(Locale.ROOT)) {
                "hi" -> "hi-IN"
                "mr" -> "mr-IN"
                "ta" -> "ta-IN"
                "te" -> "te-IN"
                "kn" -> "kn-IN"
                "ml" -> "ml-IN"
                "bn" -> "bn-IN"
                "gu" -> "gu-IN"
                "pa" -> "pa-IN"
                else -> "en-IN"
            }
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, localeTag)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, localeTag)
            putExtra(RecognizerIntent.EXTRA_ONLY_RETURN_LANGUAGE_PREFERENCE, localeTag)
            putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
        }

        try {
            speechRecognizer?.startListening(intent)
        } catch (e: Exception) {
            onError(e.localizedMessage ?: context.getString(R.string.voice_start_failed))
        }
    }

    fun stopListening() {
        try {
            speechRecognizer?.stopListening()
            speechRecognizer?.destroy()
        } catch (ignored: Exception) {}
        speechRecognizer = null
    }
}
