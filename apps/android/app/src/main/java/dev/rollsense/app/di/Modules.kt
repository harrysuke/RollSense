package dev.rollsense.app.di

import android.content.Context
import androidx.room.Room
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import dev.rollsense.app.BuildConfig
import dev.rollsense.app.core.data.SessionStore
import dev.rollsense.app.core.database.CatalogueDao
import dev.rollsense.app.core.database.Migrations
import dev.rollsense.app.core.database.ProgressDao
import dev.rollsense.app.core.database.RollSenseDatabase
import dev.rollsense.app.core.network.ApiJson
import dev.rollsense.app.core.network.RollSenseApi
import kotlinx.coroutines.flow.firstOrNull
import kotlinx.coroutines.runBlocking
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory
import java.util.concurrent.TimeUnit
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object NetworkModule {

    @Provides
    @Singleton
    fun json(): Json = ApiJson

    @Provides
    @Singleton
    fun okHttpClient(sessionStore: SessionStore): OkHttpClient = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(20, TimeUnit.SECONDS)
        // Attach the bearer session when present. Public reads still work
        // signed out, so a missing token is not an error.
        .addInterceptor { chain ->
            val token = runBlocking { sessionStore.session.firstOrNull()?.accessToken }
            val request = if (token.isNullOrBlank()) {
                chain.request()
            } else {
                chain.request().newBuilder()
                    .header("Authorization", "Bearer $token")
                    .build()
            }
            chain.proceed(request)
        }
        // The API sets Cache-Control: public, s-maxage=60 on public GETs. OkHttp
        // honours it, so a screen that reopens within a minute does not re-fetch.
        .addInterceptor(
            HttpLoggingInterceptor().apply {
                level = if (BuildConfig.DEBUG) {
                    HttpLoggingInterceptor.Level.BASIC
                } else {
                    HttpLoggingInterceptor.Level.NONE
                }
            },
        )
        .build()

    @Provides
    @Singleton
    fun retrofit(client: OkHttpClient, json: Json): Retrofit = Retrofit.Builder()
        .baseUrl(BuildConfig.API_BASE_URL)
        .client(client)
        .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
        .build()

    @Provides
    @Singleton
    fun api(retrofit: Retrofit): RollSenseApi = retrofit.create(RollSenseApi::class.java)
}

@Module
@InstallIn(SingletonComponent::class)
object DatabaseModule {

    @Provides
    @Singleton
    fun database(@ApplicationContext context: Context): RollSenseDatabase =
        Room.databaseBuilder(context, RollSenseDatabase::class.java, "rollsense.db")
            // Migrations are registered explicitly and destructive fallback is
            // gone. The database holds the learner's marks now, so an
            // unhandled version must fail loudly rather than delete a
            // learner's history (design doc §5.2).
            .addMigrations(*Migrations.ALL)
            .build()

    @Provides
    fun catalogueDao(database: RollSenseDatabase): CatalogueDao = database.catalogueDao()

    @Provides
    fun progressDao(database: RollSenseDatabase): ProgressDao = database.progressDao()
}
