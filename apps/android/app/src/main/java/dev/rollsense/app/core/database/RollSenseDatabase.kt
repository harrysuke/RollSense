package dev.rollsense.app.core.database

import androidx.room.Database
import androidx.room.RoomDatabase

@Database(
    entities = [
        TechniqueEntity::class,
        AliasEntity::class,
        StepEntity::class,
        TransitionEntity::class,
        VideoEntity::class,
        LinkEntity::class,
        RuleSetEntity::class,
        PositionEntity::class,
        TechniqueFtsEntity::class,
        SyncStateEntity::class,
        BeltEntity::class,
        TechniqueProgressEntity::class,
        ProgressActivityEntity::class,
    ],
    version = 2,
    exportSchema = true,
)
abstract class RollSenseDatabase : RoomDatabase() {
    abstract fun catalogueDao(): CatalogueDao
    abstract fun progressDao(): ProgressDao
}
