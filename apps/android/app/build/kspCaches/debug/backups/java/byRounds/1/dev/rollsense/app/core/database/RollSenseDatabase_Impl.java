package dev.rollsense.app.core.database;

import androidx.annotation.NonNull;
import androidx.room.DatabaseConfiguration;
import androidx.room.InvalidationTracker;
import androidx.room.RoomDatabase;
import androidx.room.RoomOpenHelper;
import androidx.room.migration.AutoMigrationSpec;
import androidx.room.migration.Migration;
import androidx.room.util.DBUtil;
import androidx.room.util.FtsTableInfo;
import androidx.room.util.TableInfo;
import androidx.sqlite.db.SupportSQLiteDatabase;
import androidx.sqlite.db.SupportSQLiteOpenHelper;
import java.lang.Class;
import java.lang.Override;
import java.lang.String;
import java.lang.SuppressWarnings;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import javax.annotation.processing.Generated;

@Generated("androidx.room.RoomProcessor")
@SuppressWarnings({"unchecked", "deprecation"})
public final class RollSenseDatabase_Impl extends RollSenseDatabase {
  private volatile CatalogueDao _catalogueDao;

  @Override
  @NonNull
  protected SupportSQLiteOpenHelper createOpenHelper(@NonNull final DatabaseConfiguration config) {
    final SupportSQLiteOpenHelper.Callback _openCallback = new RoomOpenHelper(config, new RoomOpenHelper.Delegate(1) {
      @Override
      public void createAllTables(@NonNull final SupportSQLiteDatabase db) {
        db.execSQL("CREATE TABLE IF NOT EXISTS `techniques` (`id` TEXT NOT NULL, `slug` TEXT NOT NULL, `name` TEXT NOT NULL, `summary` TEXT NOT NULL, `descriptionMd` TEXT NOT NULL, `difficulty` TEXT NOT NULL, `riskLevel` TEXT NOT NULL, `beltCategory` TEXT NOT NULL, `stylesCsv` TEXT NOT NULL, `mechanicsCsv` TEXT NOT NULL, `updatedAt` TEXT NOT NULL, `detailFetchedAt` INTEGER, PRIMARY KEY(`id`))");
        db.execSQL("CREATE UNIQUE INDEX IF NOT EXISTS `index_techniques_slug` ON `techniques` (`slug`)");
        db.execSQL("CREATE TABLE IF NOT EXISTS `technique_aliases` (`techniqueId` TEXT NOT NULL, `text` TEXT NOT NULL, `language` TEXT NOT NULL, `style` TEXT NOT NULL, PRIMARY KEY(`techniqueId`, `text`, `language`, `style`))");
        db.execSQL("CREATE TABLE IF NOT EXISTS `steps` (`techniqueId` TEXT NOT NULL, `ordinal` INTEGER NOT NULL, `textMd` TEXT NOT NULL, PRIMARY KEY(`techniqueId`, `ordinal`))");
        db.execSQL("CREATE TABLE IF NOT EXISTS `transitions` (`id` TEXT NOT NULL, `techniqueId` TEXT NOT NULL, `fromSlug` TEXT NOT NULL, `toSlug` TEXT NOT NULL, `fromName` TEXT NOT NULL, `toName` TEXT NOT NULL, `type` TEXT NOT NULL, PRIMARY KEY(`id`))");
        db.execSQL("CREATE TABLE IF NOT EXISTS `videos` (`techniqueId` TEXT NOT NULL, `externalId` TEXT NOT NULL, `title` TEXT NOT NULL, `channelName` TEXT NOT NULL, `startSeconds` INTEGER NOT NULL, `durationSeconds` INTEGER, `thumbnailUrl` TEXT, `isPrimary` INTEGER NOT NULL, PRIMARY KEY(`techniqueId`, `externalId`))");
        db.execSQL("CREATE TABLE IF NOT EXISTS `technique_links` (`techniqueId` TEXT NOT NULL, `targetSlug` TEXT NOT NULL, `targetName` TEXT NOT NULL, `relation` TEXT NOT NULL, `weight` REAL NOT NULL, PRIMARY KEY(`techniqueId`, `targetSlug`))");
        db.execSQL("CREATE TABLE IF NOT EXISTS `rule_sets` (`techniqueId` TEXT NOT NULL, `code` TEXT NOT NULL, `legality` TEXT NOT NULL, `minBelt` TEXT NOT NULL, `notes` TEXT, PRIMARY KEY(`techniqueId`, `code`))");
        db.execSQL("CREATE TABLE IF NOT EXISTS `positions` (`id` TEXT NOT NULL, `slug` TEXT NOT NULL, `name` TEXT NOT NULL, `category` TEXT NOT NULL, `context` TEXT NOT NULL, `description` TEXT NOT NULL, `incoming` INTEGER NOT NULL, `outgoing` INTEGER NOT NULL, PRIMARY KEY(`id`))");
        db.execSQL("CREATE UNIQUE INDEX IF NOT EXISTS `index_positions_slug` ON `positions` (`slug`)");
        db.execSQL("CREATE VIRTUAL TABLE IF NOT EXISTS `technique_fts` USING FTS4(`techniqueId` TEXT NOT NULL, `name` TEXT NOT NULL, `aliases` TEXT NOT NULL, `summary` TEXT NOT NULL)");
        db.execSQL("CREATE TABLE IF NOT EXISTS `sync_state` (`key` TEXT NOT NULL, `value` TEXT NOT NULL, PRIMARY KEY(`key`))");
        db.execSQL("CREATE TABLE IF NOT EXISTS room_master_table (id INTEGER PRIMARY KEY,identity_hash TEXT)");
        db.execSQL("INSERT OR REPLACE INTO room_master_table (id,identity_hash) VALUES(42, 'c3aa43465b76be6564ae7217533b6589')");
      }

      @Override
      public void dropAllTables(@NonNull final SupportSQLiteDatabase db) {
        db.execSQL("DROP TABLE IF EXISTS `techniques`");
        db.execSQL("DROP TABLE IF EXISTS `technique_aliases`");
        db.execSQL("DROP TABLE IF EXISTS `steps`");
        db.execSQL("DROP TABLE IF EXISTS `transitions`");
        db.execSQL("DROP TABLE IF EXISTS `videos`");
        db.execSQL("DROP TABLE IF EXISTS `technique_links`");
        db.execSQL("DROP TABLE IF EXISTS `rule_sets`");
        db.execSQL("DROP TABLE IF EXISTS `positions`");
        db.execSQL("DROP TABLE IF EXISTS `technique_fts`");
        db.execSQL("DROP TABLE IF EXISTS `sync_state`");
        final List<? extends RoomDatabase.Callback> _callbacks = mCallbacks;
        if (_callbacks != null) {
          for (RoomDatabase.Callback _callback : _callbacks) {
            _callback.onDestructiveMigration(db);
          }
        }
      }

      @Override
      public void onCreate(@NonNull final SupportSQLiteDatabase db) {
        final List<? extends RoomDatabase.Callback> _callbacks = mCallbacks;
        if (_callbacks != null) {
          for (RoomDatabase.Callback _callback : _callbacks) {
            _callback.onCreate(db);
          }
        }
      }

      @Override
      public void onOpen(@NonNull final SupportSQLiteDatabase db) {
        mDatabase = db;
        internalInitInvalidationTracker(db);
        final List<? extends RoomDatabase.Callback> _callbacks = mCallbacks;
        if (_callbacks != null) {
          for (RoomDatabase.Callback _callback : _callbacks) {
            _callback.onOpen(db);
          }
        }
      }

      @Override
      public void onPreMigrate(@NonNull final SupportSQLiteDatabase db) {
        DBUtil.dropFtsSyncTriggers(db);
      }

      @Override
      public void onPostMigrate(@NonNull final SupportSQLiteDatabase db) {
      }

      @Override
      @NonNull
      public RoomOpenHelper.ValidationResult onValidateSchema(
          @NonNull final SupportSQLiteDatabase db) {
        final HashMap<String, TableInfo.Column> _columnsTechniques = new HashMap<String, TableInfo.Column>(12);
        _columnsTechniques.put("id", new TableInfo.Column("id", "TEXT", true, 1, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniques.put("slug", new TableInfo.Column("slug", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniques.put("name", new TableInfo.Column("name", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniques.put("summary", new TableInfo.Column("summary", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniques.put("descriptionMd", new TableInfo.Column("descriptionMd", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniques.put("difficulty", new TableInfo.Column("difficulty", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniques.put("riskLevel", new TableInfo.Column("riskLevel", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniques.put("beltCategory", new TableInfo.Column("beltCategory", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniques.put("stylesCsv", new TableInfo.Column("stylesCsv", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniques.put("mechanicsCsv", new TableInfo.Column("mechanicsCsv", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniques.put("updatedAt", new TableInfo.Column("updatedAt", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniques.put("detailFetchedAt", new TableInfo.Column("detailFetchedAt", "INTEGER", false, 0, null, TableInfo.CREATED_FROM_ENTITY));
        final HashSet<TableInfo.ForeignKey> _foreignKeysTechniques = new HashSet<TableInfo.ForeignKey>(0);
        final HashSet<TableInfo.Index> _indicesTechniques = new HashSet<TableInfo.Index>(1);
        _indicesTechniques.add(new TableInfo.Index("index_techniques_slug", true, Arrays.asList("slug"), Arrays.asList("ASC")));
        final TableInfo _infoTechniques = new TableInfo("techniques", _columnsTechniques, _foreignKeysTechniques, _indicesTechniques);
        final TableInfo _existingTechniques = TableInfo.read(db, "techniques");
        if (!_infoTechniques.equals(_existingTechniques)) {
          return new RoomOpenHelper.ValidationResult(false, "techniques(dev.rollsense.app.core.database.TechniqueEntity).\n"
                  + " Expected:\n" + _infoTechniques + "\n"
                  + " Found:\n" + _existingTechniques);
        }
        final HashMap<String, TableInfo.Column> _columnsTechniqueAliases = new HashMap<String, TableInfo.Column>(4);
        _columnsTechniqueAliases.put("techniqueId", new TableInfo.Column("techniqueId", "TEXT", true, 1, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniqueAliases.put("text", new TableInfo.Column("text", "TEXT", true, 2, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniqueAliases.put("language", new TableInfo.Column("language", "TEXT", true, 3, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniqueAliases.put("style", new TableInfo.Column("style", "TEXT", true, 4, null, TableInfo.CREATED_FROM_ENTITY));
        final HashSet<TableInfo.ForeignKey> _foreignKeysTechniqueAliases = new HashSet<TableInfo.ForeignKey>(0);
        final HashSet<TableInfo.Index> _indicesTechniqueAliases = new HashSet<TableInfo.Index>(0);
        final TableInfo _infoTechniqueAliases = new TableInfo("technique_aliases", _columnsTechniqueAliases, _foreignKeysTechniqueAliases, _indicesTechniqueAliases);
        final TableInfo _existingTechniqueAliases = TableInfo.read(db, "technique_aliases");
        if (!_infoTechniqueAliases.equals(_existingTechniqueAliases)) {
          return new RoomOpenHelper.ValidationResult(false, "technique_aliases(dev.rollsense.app.core.database.AliasEntity).\n"
                  + " Expected:\n" + _infoTechniqueAliases + "\n"
                  + " Found:\n" + _existingTechniqueAliases);
        }
        final HashMap<String, TableInfo.Column> _columnsSteps = new HashMap<String, TableInfo.Column>(3);
        _columnsSteps.put("techniqueId", new TableInfo.Column("techniqueId", "TEXT", true, 1, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsSteps.put("ordinal", new TableInfo.Column("ordinal", "INTEGER", true, 2, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsSteps.put("textMd", new TableInfo.Column("textMd", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        final HashSet<TableInfo.ForeignKey> _foreignKeysSteps = new HashSet<TableInfo.ForeignKey>(0);
        final HashSet<TableInfo.Index> _indicesSteps = new HashSet<TableInfo.Index>(0);
        final TableInfo _infoSteps = new TableInfo("steps", _columnsSteps, _foreignKeysSteps, _indicesSteps);
        final TableInfo _existingSteps = TableInfo.read(db, "steps");
        if (!_infoSteps.equals(_existingSteps)) {
          return new RoomOpenHelper.ValidationResult(false, "steps(dev.rollsense.app.core.database.StepEntity).\n"
                  + " Expected:\n" + _infoSteps + "\n"
                  + " Found:\n" + _existingSteps);
        }
        final HashMap<String, TableInfo.Column> _columnsTransitions = new HashMap<String, TableInfo.Column>(7);
        _columnsTransitions.put("id", new TableInfo.Column("id", "TEXT", true, 1, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTransitions.put("techniqueId", new TableInfo.Column("techniqueId", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTransitions.put("fromSlug", new TableInfo.Column("fromSlug", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTransitions.put("toSlug", new TableInfo.Column("toSlug", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTransitions.put("fromName", new TableInfo.Column("fromName", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTransitions.put("toName", new TableInfo.Column("toName", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTransitions.put("type", new TableInfo.Column("type", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        final HashSet<TableInfo.ForeignKey> _foreignKeysTransitions = new HashSet<TableInfo.ForeignKey>(0);
        final HashSet<TableInfo.Index> _indicesTransitions = new HashSet<TableInfo.Index>(0);
        final TableInfo _infoTransitions = new TableInfo("transitions", _columnsTransitions, _foreignKeysTransitions, _indicesTransitions);
        final TableInfo _existingTransitions = TableInfo.read(db, "transitions");
        if (!_infoTransitions.equals(_existingTransitions)) {
          return new RoomOpenHelper.ValidationResult(false, "transitions(dev.rollsense.app.core.database.TransitionEntity).\n"
                  + " Expected:\n" + _infoTransitions + "\n"
                  + " Found:\n" + _existingTransitions);
        }
        final HashMap<String, TableInfo.Column> _columnsVideos = new HashMap<String, TableInfo.Column>(8);
        _columnsVideos.put("techniqueId", new TableInfo.Column("techniqueId", "TEXT", true, 1, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsVideos.put("externalId", new TableInfo.Column("externalId", "TEXT", true, 2, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsVideos.put("title", new TableInfo.Column("title", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsVideos.put("channelName", new TableInfo.Column("channelName", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsVideos.put("startSeconds", new TableInfo.Column("startSeconds", "INTEGER", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsVideos.put("durationSeconds", new TableInfo.Column("durationSeconds", "INTEGER", false, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsVideos.put("thumbnailUrl", new TableInfo.Column("thumbnailUrl", "TEXT", false, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsVideos.put("isPrimary", new TableInfo.Column("isPrimary", "INTEGER", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        final HashSet<TableInfo.ForeignKey> _foreignKeysVideos = new HashSet<TableInfo.ForeignKey>(0);
        final HashSet<TableInfo.Index> _indicesVideos = new HashSet<TableInfo.Index>(0);
        final TableInfo _infoVideos = new TableInfo("videos", _columnsVideos, _foreignKeysVideos, _indicesVideos);
        final TableInfo _existingVideos = TableInfo.read(db, "videos");
        if (!_infoVideos.equals(_existingVideos)) {
          return new RoomOpenHelper.ValidationResult(false, "videos(dev.rollsense.app.core.database.VideoEntity).\n"
                  + " Expected:\n" + _infoVideos + "\n"
                  + " Found:\n" + _existingVideos);
        }
        final HashMap<String, TableInfo.Column> _columnsTechniqueLinks = new HashMap<String, TableInfo.Column>(5);
        _columnsTechniqueLinks.put("techniqueId", new TableInfo.Column("techniqueId", "TEXT", true, 1, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniqueLinks.put("targetSlug", new TableInfo.Column("targetSlug", "TEXT", true, 2, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniqueLinks.put("targetName", new TableInfo.Column("targetName", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniqueLinks.put("relation", new TableInfo.Column("relation", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsTechniqueLinks.put("weight", new TableInfo.Column("weight", "REAL", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        final HashSet<TableInfo.ForeignKey> _foreignKeysTechniqueLinks = new HashSet<TableInfo.ForeignKey>(0);
        final HashSet<TableInfo.Index> _indicesTechniqueLinks = new HashSet<TableInfo.Index>(0);
        final TableInfo _infoTechniqueLinks = new TableInfo("technique_links", _columnsTechniqueLinks, _foreignKeysTechniqueLinks, _indicesTechniqueLinks);
        final TableInfo _existingTechniqueLinks = TableInfo.read(db, "technique_links");
        if (!_infoTechniqueLinks.equals(_existingTechniqueLinks)) {
          return new RoomOpenHelper.ValidationResult(false, "technique_links(dev.rollsense.app.core.database.LinkEntity).\n"
                  + " Expected:\n" + _infoTechniqueLinks + "\n"
                  + " Found:\n" + _existingTechniqueLinks);
        }
        final HashMap<String, TableInfo.Column> _columnsRuleSets = new HashMap<String, TableInfo.Column>(5);
        _columnsRuleSets.put("techniqueId", new TableInfo.Column("techniqueId", "TEXT", true, 1, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsRuleSets.put("code", new TableInfo.Column("code", "TEXT", true, 2, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsRuleSets.put("legality", new TableInfo.Column("legality", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsRuleSets.put("minBelt", new TableInfo.Column("minBelt", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsRuleSets.put("notes", new TableInfo.Column("notes", "TEXT", false, 0, null, TableInfo.CREATED_FROM_ENTITY));
        final HashSet<TableInfo.ForeignKey> _foreignKeysRuleSets = new HashSet<TableInfo.ForeignKey>(0);
        final HashSet<TableInfo.Index> _indicesRuleSets = new HashSet<TableInfo.Index>(0);
        final TableInfo _infoRuleSets = new TableInfo("rule_sets", _columnsRuleSets, _foreignKeysRuleSets, _indicesRuleSets);
        final TableInfo _existingRuleSets = TableInfo.read(db, "rule_sets");
        if (!_infoRuleSets.equals(_existingRuleSets)) {
          return new RoomOpenHelper.ValidationResult(false, "rule_sets(dev.rollsense.app.core.database.RuleSetEntity).\n"
                  + " Expected:\n" + _infoRuleSets + "\n"
                  + " Found:\n" + _existingRuleSets);
        }
        final HashMap<String, TableInfo.Column> _columnsPositions = new HashMap<String, TableInfo.Column>(8);
        _columnsPositions.put("id", new TableInfo.Column("id", "TEXT", true, 1, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsPositions.put("slug", new TableInfo.Column("slug", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsPositions.put("name", new TableInfo.Column("name", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsPositions.put("category", new TableInfo.Column("category", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsPositions.put("context", new TableInfo.Column("context", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsPositions.put("description", new TableInfo.Column("description", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsPositions.put("incoming", new TableInfo.Column("incoming", "INTEGER", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsPositions.put("outgoing", new TableInfo.Column("outgoing", "INTEGER", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        final HashSet<TableInfo.ForeignKey> _foreignKeysPositions = new HashSet<TableInfo.ForeignKey>(0);
        final HashSet<TableInfo.Index> _indicesPositions = new HashSet<TableInfo.Index>(1);
        _indicesPositions.add(new TableInfo.Index("index_positions_slug", true, Arrays.asList("slug"), Arrays.asList("ASC")));
        final TableInfo _infoPositions = new TableInfo("positions", _columnsPositions, _foreignKeysPositions, _indicesPositions);
        final TableInfo _existingPositions = TableInfo.read(db, "positions");
        if (!_infoPositions.equals(_existingPositions)) {
          return new RoomOpenHelper.ValidationResult(false, "positions(dev.rollsense.app.core.database.PositionEntity).\n"
                  + " Expected:\n" + _infoPositions + "\n"
                  + " Found:\n" + _existingPositions);
        }
        final HashSet<String> _columnsTechniqueFts = new HashSet<String>(5);
        _columnsTechniqueFts.add("techniqueId");
        _columnsTechniqueFts.add("name");
        _columnsTechniqueFts.add("aliases");
        _columnsTechniqueFts.add("summary");
        final FtsTableInfo _infoTechniqueFts = new FtsTableInfo("technique_fts", _columnsTechniqueFts, "CREATE VIRTUAL TABLE IF NOT EXISTS `technique_fts` USING FTS4(`techniqueId` TEXT NOT NULL, `name` TEXT NOT NULL, `aliases` TEXT NOT NULL, `summary` TEXT NOT NULL)");
        final FtsTableInfo _existingTechniqueFts = FtsTableInfo.read(db, "technique_fts");
        if (!_infoTechniqueFts.equals(_existingTechniqueFts)) {
          return new RoomOpenHelper.ValidationResult(false, "technique_fts(dev.rollsense.app.core.database.TechniqueFtsEntity).\n"
                  + " Expected:\n" + _infoTechniqueFts + "\n"
                  + " Found:\n" + _existingTechniqueFts);
        }
        final HashMap<String, TableInfo.Column> _columnsSyncState = new HashMap<String, TableInfo.Column>(2);
        _columnsSyncState.put("key", new TableInfo.Column("key", "TEXT", true, 1, null, TableInfo.CREATED_FROM_ENTITY));
        _columnsSyncState.put("value", new TableInfo.Column("value", "TEXT", true, 0, null, TableInfo.CREATED_FROM_ENTITY));
        final HashSet<TableInfo.ForeignKey> _foreignKeysSyncState = new HashSet<TableInfo.ForeignKey>(0);
        final HashSet<TableInfo.Index> _indicesSyncState = new HashSet<TableInfo.Index>(0);
        final TableInfo _infoSyncState = new TableInfo("sync_state", _columnsSyncState, _foreignKeysSyncState, _indicesSyncState);
        final TableInfo _existingSyncState = TableInfo.read(db, "sync_state");
        if (!_infoSyncState.equals(_existingSyncState)) {
          return new RoomOpenHelper.ValidationResult(false, "sync_state(dev.rollsense.app.core.database.SyncStateEntity).\n"
                  + " Expected:\n" + _infoSyncState + "\n"
                  + " Found:\n" + _existingSyncState);
        }
        return new RoomOpenHelper.ValidationResult(true, null);
      }
    }, "c3aa43465b76be6564ae7217533b6589", "847df722f2ad040371fa414ffea01483");
    final SupportSQLiteOpenHelper.Configuration _sqliteConfig = SupportSQLiteOpenHelper.Configuration.builder(config.context).name(config.name).callback(_openCallback).build();
    final SupportSQLiteOpenHelper _helper = config.sqliteOpenHelperFactory.create(_sqliteConfig);
    return _helper;
  }

  @Override
  @NonNull
  protected InvalidationTracker createInvalidationTracker() {
    final HashMap<String, String> _shadowTablesMap = new HashMap<String, String>(1);
    _shadowTablesMap.put("technique_fts", "technique_fts_content");
    final HashMap<String, Set<String>> _viewTables = new HashMap<String, Set<String>>(0);
    return new InvalidationTracker(this, _shadowTablesMap, _viewTables, "techniques","technique_aliases","steps","transitions","videos","technique_links","rule_sets","positions","technique_fts","sync_state");
  }

  @Override
  public void clearAllTables() {
    super.assertNotMainThread();
    final SupportSQLiteDatabase _db = super.getOpenHelper().getWritableDatabase();
    try {
      super.beginTransaction();
      _db.execSQL("DELETE FROM `techniques`");
      _db.execSQL("DELETE FROM `technique_aliases`");
      _db.execSQL("DELETE FROM `steps`");
      _db.execSQL("DELETE FROM `transitions`");
      _db.execSQL("DELETE FROM `videos`");
      _db.execSQL("DELETE FROM `technique_links`");
      _db.execSQL("DELETE FROM `rule_sets`");
      _db.execSQL("DELETE FROM `positions`");
      _db.execSQL("DELETE FROM `technique_fts`");
      _db.execSQL("DELETE FROM `sync_state`");
      super.setTransactionSuccessful();
    } finally {
      super.endTransaction();
      _db.query("PRAGMA wal_checkpoint(FULL)").close();
      if (!_db.inTransaction()) {
        _db.execSQL("VACUUM");
      }
    }
  }

  @Override
  @NonNull
  protected Map<Class<?>, List<Class<?>>> getRequiredTypeConverters() {
    final HashMap<Class<?>, List<Class<?>>> _typeConvertersMap = new HashMap<Class<?>, List<Class<?>>>();
    _typeConvertersMap.put(CatalogueDao.class, CatalogueDao_Impl.getRequiredConverters());
    return _typeConvertersMap;
  }

  @Override
  @NonNull
  public Set<Class<? extends AutoMigrationSpec>> getRequiredAutoMigrationSpecs() {
    final HashSet<Class<? extends AutoMigrationSpec>> _autoMigrationSpecsSet = new HashSet<Class<? extends AutoMigrationSpec>>();
    return _autoMigrationSpecsSet;
  }

  @Override
  @NonNull
  public List<Migration> getAutoMigrations(
      @NonNull final Map<Class<? extends AutoMigrationSpec>, AutoMigrationSpec> autoMigrationSpecs) {
    final List<Migration> _autoMigrations = new ArrayList<Migration>();
    return _autoMigrations;
  }

  @Override
  public CatalogueDao catalogueDao() {
    if (_catalogueDao != null) {
      return _catalogueDao;
    } else {
      synchronized(this) {
        if(_catalogueDao == null) {
          _catalogueDao = new CatalogueDao_Impl(this);
        }
        return _catalogueDao;
      }
    }
  }
}
