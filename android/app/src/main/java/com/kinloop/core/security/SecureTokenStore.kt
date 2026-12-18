package com.kinloop.core.security

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import kotlinx.coroutines.flow.first
import java.security.GeneralSecurityException

/** Access/refresh token persistence used by the auth interceptors. */
interface TokenStore {
  suspend fun accessToken(): String?

  suspend fun refreshToken(): String?

  suspend fun save(
    accessToken: String,
    refreshToken: String,
  )

  /** Wipes both tokens (logout or failed refresh). */
  suspend fun clear()
}

/**
 * Tokens are always encrypted with [TokenCipher] before they reach DataStore, so
 * the persisted file never contains plaintext. A value that fails to decrypt (for
 * example after the Keystore key is invalidated) is treated as absent.
 */
class SecureTokenStore(
  private val dataStore: DataStore<Preferences>,
  private val cipher: TokenCipher,
) : TokenStore {
  private val accessKey = stringPreferencesKey("access_token")
  private val refreshKey = stringPreferencesKey("refresh_token")

  override suspend fun accessToken(): String? = decryptOrNull(dataStore.data.first()[accessKey])

  override suspend fun refreshToken(): String? = decryptOrNull(dataStore.data.first()[refreshKey])

  override suspend fun save(
    accessToken: String,
    refreshToken: String,
  ) {
    dataStore.edit { prefs ->
      prefs[accessKey] = cipher.encrypt(accessToken)
      prefs[refreshKey] = cipher.encrypt(refreshToken)
    }
  }

  override suspend fun clear() {
    dataStore.edit { prefs ->
      prefs.remove(accessKey)
      prefs.remove(refreshKey)
    }
  }

  private fun decryptOrNull(stored: String?): String? {
    if (stored == null) return null
    return try {
      cipher.decrypt(stored)
    } catch (error: GeneralSecurityException) {
      null
    } catch (error: IllegalArgumentException) {
      null
    }
  }
}
