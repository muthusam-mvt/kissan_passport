package com.kisanpassport.farmer.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.kisanpassport.farmer.data.local.FarmEntity
import com.kisanpassport.farmer.data.repository.FarmRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

data class AddFarmUiState(
    val isSaving: Boolean = false,
    val isSuccess: Boolean = false,
    val errorMessage: String? = null
)

class FarmViewModel(private val farmRepository: FarmRepository) : ViewModel() {
    val farmsList: StateFlow<List<FarmEntity>> = farmRepository.farmsFlow
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    private val _addFarmState = MutableStateFlow(AddFarmUiState())
    val addFarmState: StateFlow<AddFarmUiState> = _addFarmState.asStateFlow()

    init {
        refreshFarms()
    }

    fun refreshFarms() {
        viewModelScope.launch {
            farmRepository.refreshFarms()
        }
    }

    fun addFarm(
        farmName: String,
        cropType: String,
        area: Double,
        unit: String,
        village: String,
        district: String,
        lat: Double?,
        lng: Double?
    ) {
        viewModelScope.launch {
            _addFarmState.value = AddFarmUiState(isSaving = true)
            val result = farmRepository.addFarm(farmName, cropType, area, unit, village, district, lat, lng)
            if (result.isSuccess) {
                _addFarmState.value = AddFarmUiState(isSaving = false, isSuccess = true)
            } else {
                _addFarmState.value = AddFarmUiState(
                    isSaving = false,
                    errorMessage = result.exceptionOrNull()?.localizedMessage ?: "Failed to save farm"
                )
            }
        }
    }

    fun resetAddState() {
        _addFarmState.value = AddFarmUiState()
    }
}
