package com.kinloop.core.session

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Set when a token refresh fails so the UI can return to login. The refresh
 * itself (clearing tokens) happens in
 * [com.kinloop.core.network.TokenAuthenticator]; this only carries the signal.
 */
@Singleton
class SessionState
  @Inject
  constructor() {
    private val _loggedOut = MutableStateFlow(false)

    /** True once the session ended and the app should show login again. */
    val loggedOut: StateFlow<Boolean> = _loggedOut.asStateFlow()

    fun signalLoggedOut() {
      _loggedOut.value = true
    }

    /** Called after the UI has reacted (e.g. navigated to Login). */
    fun acknowledge() {
      _loggedOut.value = false
    }
  }
