package com.kisanpassport.farmer.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.kisanpassport.farmer.data.local.HarvestEntity
import com.kisanpassport.farmer.data.repository.HarvestRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

data class AddHarvestUiState(
    val isSaving: Boolean = false,
    val isSuccess: Boolean = false,
    val errorMessage: String? = null
)

class HarvestViewModel(private val harvestRepository: HarvestRepository) : ViewModel() {
    val harvestsList: StateFlow<List<HarvestEntity>> = harvestRepository.harvestsFlow
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    val pendingCount: StateFlow<Int> = harvestRepository.pendingSyncCountFlow
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), 0)

    private val _addHarvestState = MutableStateFlow(AddHarvestUiState())
    val addHarvestState: StateFlow<AddHarvestUiState> = _addHarvestState.asStateFlow()

    init {
        refreshHarvests()
    }

    fun refreshHarvests() {
        viewModelScope.launch {
            harvestRepository.refreshRemoteHarvests()
        }
    }

    fun recordHarvestOffline(
        farmId: Int,
        farmName: String,
        cropName: String,
        variety: String?,
        quantity: Double,
        unit: String,
        harvestDate: String,
        latitude: Double?,
        longitude: Double?,
        notes: String?
    ) {
        viewModelScope.launch {
            _addHarvestState.value = AddHarvestUiState(isSaving = true)
            try {
                harvestRepository.recordHarvestOffline(
                    farmId = farmId,
                    farmName = farmName,
                    cropName = cropName,
                    variety = variety,
                    quantity = quantity,
                    measurementUnit = unit,
                    harvestDate = harvestDate,
                    latitude = latitude,
                    longitude = longitude,
                    notes = notes
                )
                _addHarvestState.value = AddHarvestUiState(isSaving = false, isSuccess = true)
            } catch (e: Exception) {
                _addHarvestState.value = AddHarvestUiState(
                    isSaving = false,
                    errorMessage = e.localizedMessage ?: "Failed to record harvest"
                )
            }
        }
    }

    fun resetAddState() {
        _addHarvestState.value = AddHarvestUiState()
    }
}
