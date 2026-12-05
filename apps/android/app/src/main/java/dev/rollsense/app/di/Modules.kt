package dev.rollsense.app.di

import android.content.Context
import androidx.room.Room
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import dev.rollsense.app.BuildConfig
import dev.rollsense.app.core.database.CatalogueDao
import dev.rollsense.app.core.database.RollSenseDatabase
import dev.rollsense.app.core.network.ApiJson
import dev.rollsense.app.core.network.RollSenseApi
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
    fun okHttpClient(): OkHttpClient = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(20, TimeUnit.SECONDS)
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
            // Seed build only. Replace with real migrations before the first
            // release: destroying the cache is acceptable now, not later.
            .fallbackToDestructiveMigration()
            .build()

    @Provides
    fun catalogueDao(database: RollSenseDatabase): CatalogueDao = database.catalogueDao()
}
