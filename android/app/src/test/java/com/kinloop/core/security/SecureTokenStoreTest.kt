package com.kinloop.core.security

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.emptyPreferences
import androidx.datastore.preferences.core.stringPreferencesKey
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import javax.crypto.spec.SecretKeySpec

/**
 * The "never writes plaintext" requirement: the store must persist ciphertext
 * only, whatever the underlying DataStore holds.
 */
class SecureTokenStoreTest {
  private class FakeDataStore : DataStore<Preferences> {
    val state = MutableStateFlow(emptyPreferences())

    override val data: Flow<Preferences> = state

    override suspend fun updateData(transform: suspend (t: Preferences) -> Preferences): Preferences {
      val updated = transform(state.value)
      state.value = updated
      return updated
    }

    fun storedStrings(): List<String> = state.value.asMap().values.filterIsInstance<String>()
  }

  private val keyProvider =
    KeyProvider { SecretKeySpec(ByteArray(32) { it.toByte() }, "AES") }
  private val fake = FakeDataStore()
  private val store = SecureTokenStore(fake, TokenCipher(keyProvider))

  @Test
  fun saveThenReadBack() {
    runBlocking {
      store.save("access-token-value", "refresh-token-value")
      assertEquals("access-token-value", store.accessToken())
      assertEquals("refresh-token-value", store.refreshToken())
    }
  }

  @Test
  fun persistsCiphertextOnly() {
    runBlocking {
      store.save("access-token-value", "refresh-token-value")
      val persisted = fake.storedStrings()
      assertEquals(2, persisted.size)
      persisted.forEach { value ->
        assertFalse(value.contains("access-token-value"))
        assertFalse(value.contains("refresh-token-value"))
      }
      // And the stored values still decrypt back to the originals.
      assertEquals("access-token-value", store.accessToken())
    }
  }

  @Test
  fun clearRemovesEverything() {
    runBlocking {
      store.save("access-token-value", "refresh-token-value")
      store.clear()
      assertNull(store.accessToken())
      assertNull(store.refreshToken())
      assertTrue(fake.storedStrings().isEmpty())
    }
  }

  @Test
  fun undecryptableValueIsTreatedAsAbsent() {
    runBlocking {
      store.save("access-token-value", "refresh-token-value")
      // Simulate a Keystore key loss: the stored blob no longer decrypts.
      fake.state.value =
        fake.state.value.toMutablePreferences().apply {
          this[stringPreferencesKey("access_token")] = "not-valid-ciphertext"
        }
      assertNull(store.accessToken())
      assertEquals("refresh-token-value", store.refreshToken())
    }
  }
}
