package com.kisanpassport.farmer.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.kisanpassport.farmer.data.remote.models.FarmerRegisterRequest
import com.kisanpassport.farmer.data.repository.AuthRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class AuthUiState(
    val isLoading: Boolean = false,
    val isLoggedIn: Boolean = false,
    val farmerName: String? = null,
    val farmerId: String? = null,
    val errorMessage: String? = null
)

class AuthViewModel(private val authRepository: AuthRepository) : ViewModel() {
    private val _uiState = MutableStateFlow(
        AuthUiState(
            isLoggedIn = authRepository.getToken() != null,
            farmerName = authRepository.getFarmerName(),
            farmerId = authRepository.getFarmerId()
        )
    )
    val uiState: StateFlow<AuthUiState> = _uiState.asStateFlow()

    fun login(phone: String, password: String) {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true, errorMessage = null)
            val result = authRepository.login(phone, password)
            result.onSuccess { tokenResp ->
                _uiState.value = AuthUiState(
                    isLoading = false,
                    isLoggedIn = true,
                    farmerName = tokenResp.fullName,
                    farmerId = tokenResp.farmerId
                )
            }.onFailure { err ->
                _uiState.value = _uiState.value.copy(
                    isLoading = false,
                    errorMessage = err.localizedMessage ?: "Invalid phone number or password"
                )
            }
        }
    }

    fun registerFarmer(
        fullName: String,
        phone: String,
        password: String,
        village: String,
        district: String,
        state: String = "Maharashtra",
        language: String = "mr",
        organizationId: Int? = 1
    ) {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true, errorMessage = null)
            val request = FarmerRegisterRequest(
                phoneNumber = phone,
                password = password,
                fullName = fullName,
                village = village,
                district = district,
                state = state,
                preferredLanguage = language,
                organizationId = organizationId
            )
            val result = authRepository.registerFarmer(request)
            result.onSuccess { tokenResp ->
                _uiState.value = AuthUiState(
                    isLoading = false,
                    isLoggedIn = true,
                    farmerName = tokenResp.fullName,
                    farmerId = tokenResp.farmerId
                )
            }.onFailure { err ->
                _uiState.value = _uiState.value.copy(
                    isLoading = false,
                    errorMessage = err.localizedMessage ?: "Registration failed. Please check inputs."
                )
            }
        }
    }

    fun clearError() {
        _uiState.value = _uiState.value.copy(errorMessage = null)
    }

    fun logout() {
        authRepository.clearSession()
        _uiState.value = AuthUiState(isLoggedIn = false)
    }
}
