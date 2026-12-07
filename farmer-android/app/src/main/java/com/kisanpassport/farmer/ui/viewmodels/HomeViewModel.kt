package com.kisanpassport.farmer.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.kisanpassport.farmer.data.remote.RetrofitClient
import com.kisanpassport.farmer.data.remote.models.FarmerDashboardStats
import com.kisanpassport.farmer.data.repository.AuthRepository
import com.kisanpassport.farmer.data.repository.FarmRepository
import com.kisanpassport.farmer.data.repository.HarvestRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

data class HomeUiState(
    val isLoading: Boolean = false,
    val totalFarms: Int = 0,
    val totalHarvestQty: Double = 0.0,
    val pendingVerification: Int = 0,
    val verifiedHarvests: Int = 0,
    val recentPayments: Double = 0.0,
    val isOnline: Boolean = true
)

class HomeViewModel(
    private val authRepository: AuthRepository,
    private val farmRepository: FarmRepository,
    private val harvestRepository: HarvestRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(HomeUiState())
    val uiState: StateFlow<HomeUiState> = _uiState.asStateFlow()

    // Real-time offline pending sync count from Room DB
    val pendingSyncCount: StateFlow<Int> = harvestRepository.pendingSyncCountFlow
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), 0)

    init {
        loadDashboardData()
    }

    fun loadDashboardData() {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true)
            val token = authRepository.getToken()
            if (token != null) {
                try {
                    val resp = RetrofitClient.apiService.getDashboardStats("Bearer $token")
                    if (resp.isSuccessful && resp.body() != null) {
                        val stats = resp.body()!!
                        _uiState.value = HomeUiState(
                            isLoading = false,
                            totalFarms = stats.totalFarms,
                            totalHarvestQty = stats.totalHarvestQuantity,
                            pendingVerification = stats.pendingVerificationCount,
                            verifiedHarvests = stats.verifiedHarvestCount,
                            recentPayments = stats.recentPaymentsTotal,
                            isOnline = true
                        )
                    } else {
                        _uiState.value = _uiState.value.copy(isLoading = false, isOnline = false)
                    }
                } catch (e: Exception) {
                    _uiState.value = _uiState.value.copy(isLoading = false, isOnline = false)
                }
            } else {
                _uiState.value = _uiState.value.copy(isLoading = false)
            }
        }
    }

    fun triggerSyncNow() {
        harvestRepository.triggerBackgroundSync()
    }
}
