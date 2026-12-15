package com.kinloop.home

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.kinloop.core.network.HealthApi
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

sealed interface ServerStatus {
    data object Checking : ServerStatus

    data class Online(val version: String?) : ServerStatus

    data class Offline(val reason: String) : ServerStatus
}

@HiltViewModel
class HomeViewModel
    @Inject
    constructor(
        private val api: HealthApi,
    ) : ViewModel() {
        private val _status = MutableStateFlow<ServerStatus>(ServerStatus.Checking)
        val status: StateFlow<ServerStatus> = _status.asStateFlow()

        init {
            check()
        }

        fun check() {
            _status.value = ServerStatus.Checking
            viewModelScope.launch {
                _status.value =
                    try {
                        val r = api.health()
                        if (r.status == "ok") ServerStatus.Online(r.version) else ServerStatus.Offline(r.status)
                    } catch (e: Exception) {
                        ServerStatus.Offline(e.javaClass.simpleName)
                    }
            }
        }
    }
