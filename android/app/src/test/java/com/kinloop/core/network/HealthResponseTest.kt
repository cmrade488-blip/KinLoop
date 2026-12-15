package com.kinloop.core.network

import kotlinx.serialization.json.Json
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class HealthResponseTest {
    private val json = Json { ignoreUnknownKeys = true }

    @Test
    fun parsesHealthPayload() {
        val r = json.decodeFromString<HealthResponse>("""{"status":"ok","version":"0.1.0","extra":1}""")
        assertEquals("ok", r.status)
        assertEquals("0.1.0", r.version)
    }

    @Test
    fun versionIsOptional() {
        val r = json.decodeFromString<HealthResponse>("""{"status":"ok"}""")
        assertNull(r.version)
    }
}
