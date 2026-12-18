package com.kinloop.core.di

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.preferencesDataStore
import com.jakewharton.retrofit2.converter.kotlinx.serialization.asConverterFactory
import com.kinloop.BuildConfig
import com.kinloop.core.network.AuthApi
import com.kinloop.core.network.AuthInterceptor
import com.kinloop.core.network.CertificatePinning
import com.kinloop.core.network.DeviceSignatureInterceptor
import com.kinloop.core.network.DevicesApi
import com.kinloop.core.network.HealthApi
import com.kinloop.core.network.RefreshApi
import com.kinloop.core.network.TokenAuthenticator
import com.kinloop.core.network.UsersApi
import com.kinloop.core.network.dto.RefreshRequest
import com.kinloop.core.network.dto.TokenPair
import com.kinloop.core.security.DeviceIdentity
import com.kinloop.core.security.KeyProvider
import com.kinloop.core.security.KeystoreDeviceIdentity
import com.kinloop.core.security.KeystoreKeyProvider
import com.kinloop.core.security.SecureTokenStore
import com.kinloop.core.security.TokenCipher
import com.kinloop.core.security.TokenStore
import com.kinloop.core.session.SessionState
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import kotlinx.serialization.SerializationException
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.HttpException
import retrofit2.Retrofit
import java.io.IOException
import java.util.concurrent.TimeUnit
import javax.inject.Singleton

private val Context.tokenDataStore: DataStore<Preferences> by
  preferencesDataStore(name = "secure_tokens")

@Module
@InstallIn(SingletonComponent::class)
object NetworkModule {
  @Provides
  @Singleton
  fun json(): Json = Json { ignoreUnknownKeys = true }

  // --- Token persistence: AES-GCM ciphertext in DataStore, key in the Keystore ---

  @Provides
  @Singleton
  fun dataStore(
    @ApplicationContext context: Context,
  ): DataStore<Preferences> = context.tokenDataStore

  @Provides
  @Singleton
  fun keyProvider(): KeyProvider = KeystoreKeyProvider()

  @Provides
  @Singleton
  fun tokenCipher(keyProvider: KeyProvider): TokenCipher = TokenCipher(keyProvider)

  @Provides
  @Singleton
  fun tokenStore(
    dataStore: DataStore<Preferences>,
    cipher: TokenCipher,
  ): TokenStore = SecureTokenStore(dataStore, cipher)

  // --- Device identity (Keystore ECDSA P-256) ---

  @Provides
  @Singleton
  fun deviceIdentity(
    @ApplicationContext context: Context,
  ): DeviceIdentity = KeystoreDeviceIdentity(context)

  // --- Token refresh: a bare client that never authenticates or signs ---

  @Provides
  @Singleton
  fun refreshApi(json: Json): RefreshApi =
    Retrofit.Builder()
      .baseUrl(BuildConfig.API_BASE_URL)
      .client(OkHttpClient())
      .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
      .build()
      .create(RefreshApi::class.java)

  private fun refreshCall(
    refreshApi: RefreshApi,
    tokenStore: TokenStore,
  ): suspend () -> TokenPair? =
    {
      val current = tokenStore.refreshToken()
      if (current == null) {
        null
      } else {
        try {
          refreshApi.refresh(RefreshRequest(current))
        } catch (error: HttpException) {
          null // 4xx/5xx: the refresh token is dead - the authenticator logs out.
        } catch (error: IOException) {
          null // Network failure: stay signed in and let the next attempt decide.
        } catch (error: SerializationException) {
          null
        }
      }
    }

  // --- Interceptors and the main client ---

  @Provides
  @Singleton
  fun authInterceptor(tokenStore: TokenStore): AuthInterceptor = AuthInterceptor(tokenStore)

  @Provides
  @Singleton
  fun deviceSignatureInterceptor(identity: DeviceIdentity): DeviceSignatureInterceptor = DeviceSignatureInterceptor(identity)

  @Provides
  @Singleton
  fun okHttp(
    authInterceptor: AuthInterceptor,
    deviceSignatureInterceptor: DeviceSignatureInterceptor,
    tokenStore: TokenStore,
    refreshApi: RefreshApi,
    sessionState: SessionState,
  ): OkHttpClient {
    val builder =
      OkHttpClient.Builder()
        .connectTimeout(10, TimeUnit.SECONDS)
        .readTimeout(15, TimeUnit.SECONDS)
        .addInterceptor(authInterceptor)
        .addInterceptor(deviceSignatureInterceptor)
        .authenticator(
          TokenAuthenticator(
            tokenStore = tokenStore,
            refresh = refreshCall(refreshApi, tokenStore),
            onLoggedOut = { sessionState.signalLoggedOut() },
          ),
        )

    // Debug builds without pins skip pinning; release builds fail closed inside build().
    CertificatePinning.build(BuildConfig.CERT_PINS.split(","), isRelease = !BuildConfig.DEBUG)
      ?.let(builder::certificatePinner)

    if (BuildConfig.DEBUG) {
      // BASIC only: never log bodies or headers (they carry tokens and signatures).
      builder.addInterceptor(HttpLoggingInterceptor().setLevel(HttpLoggingInterceptor.Level.BASIC))
    }
    return builder.build()
  }

  @Provides
  @Singleton
  fun retrofit(
    client: OkHttpClient,
    json: Json,
  ): Retrofit =
    Retrofit.Builder()
      .baseUrl(BuildConfig.API_BASE_URL)
      .client(client)
      .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
      .build()

  @Provides
  @Singleton
  fun healthApi(retrofit: Retrofit): HealthApi = retrofit.create(HealthApi::class.java)

  @Provides
  @Singleton
  fun authApi(retrofit: Retrofit): AuthApi = retrofit.create(AuthApi::class.java)

  @Provides
  @Singleton
  fun usersApi(retrofit: Retrofit): UsersApi = retrofit.create(UsersApi::class.java)

  @Provides
  @Singleton
  fun devicesApi(retrofit: Retrofit): DevicesApi = retrofit.create(DevicesApi::class.java)
}
