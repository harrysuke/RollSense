package dev.rollsense.app.core.database;

import android.database.Cursor;
import android.os.CancellationSignal;
import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.room.CoroutinesRoom;
import androidx.room.EntityDeletionOrUpdateAdapter;
import androidx.room.EntityInsertionAdapter;
import androidx.room.EntityUpsertionAdapter;
import androidx.room.RoomDatabase;
import androidx.room.RoomSQLiteQuery;
import androidx.room.SharedSQLiteStatement;
import androidx.room.util.CursorUtil;
import androidx.room.util.DBUtil;
import androidx.room.util.StringUtil;
import androidx.sqlite.db.SupportSQLiteStatement;
import java.lang.Class;
import java.lang.Exception;
import java.lang.Integer;
import java.lang.Long;
import java.lang.Object;
import java.lang.Override;
import java.lang.String;
import java.lang.StringBuilder;
import java.lang.SuppressWarnings;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.concurrent.Callable;
import javax.annotation.processing.Generated;
import kotlin.Unit;
import kotlin.coroutines.Continuation;
import kotlinx.coroutines.flow.Flow;

@Generated("androidx.room.RoomProcessor")
@SuppressWarnings({"unchecked", "deprecation"})
public final class CatalogueDao_Impl implements CatalogueDao {
  private final RoomDatabase __db;

  private final EntityInsertionAdapter<TechniqueFtsEntity> __insertionAdapterOfTechniqueFtsEntity;

  private final SharedSQLiteStatement __preparedStmtOfDeleteTechnique;

  private final SharedSQLiteStatement __preparedStmtOfClearAliases;

  private final SharedSQLiteStatement __preparedStmtOfClearSteps;

  private final SharedSQLiteStatement __preparedStmtOfClearTransitions;

  private final SharedSQLiteStatement __preparedStmtOfClearVideos;

  private final SharedSQLiteStatement __preparedStmtOfClearLinks;

  private final SharedSQLiteStatement __preparedStmtOfClearRuleSets;

  private final SharedSQLiteStatement __preparedStmtOfDeleteFts;

  private final EntityUpsertionAdapter<TechniqueEntity> __upsertionAdapterOfTechniqueEntity;

  private final EntityUpsertionAdapter<AliasEntity> __upsertionAdapterOfAliasEntity;

  private final EntityUpsertionAdapter<StepEntity> __upsertionAdapterOfStepEntity;

  private final EntityUpsertionAdapter<TransitionEntity> __upsertionAdapterOfTransitionEntity;

  private final EntityUpsertionAdapter<VideoEntity> __upsertionAdapterOfVideoEntity;

  private final EntityUpsertionAdapter<LinkEntity> __upsertionAdapterOfLinkEntity;

  private final EntityUpsertionAdapter<RuleSetEntity> __upsertionAdapterOfRuleSetEntity;

  private final EntityUpsertionAdapter<PositionEntity> __upsertionAdapterOfPositionEntity;

  private final EntityUpsertionAdapter<SyncStateEntity> __upsertionAdapterOfSyncStateEntity;

  public CatalogueDao_Impl(@NonNull final RoomDatabase __db) {
    this.__db = __db;
    this.__insertionAdapterOfTechniqueFtsEntity = new EntityInsertionAdapter<TechniqueFtsEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "INSERT OR REPLACE INTO `technique_fts` (`rowid`,`techniqueId`,`name`,`aliases`,`summary`) VALUES (nullif(?, 0),?,?,?,?)";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final TechniqueFtsEntity entity) {
        statement.bindLong(1, entity.getRowId());
        statement.bindString(2, entity.getTechniqueId());
        statement.bindString(3, entity.getName());
        statement.bindString(4, entity.getAliases());
        statement.bindString(5, entity.getSummary());
      }
    };
    this.__preparedStmtOfDeleteTechnique = new SharedSQLiteStatement(__db) {
      @Override
      @NonNull
      public String createQuery() {
        final String _query = "DELETE FROM techniques WHERE slug = ?";
        return _query;
      }
    };
    this.__preparedStmtOfClearAliases = new SharedSQLiteStatement(__db) {
      @Override
      @NonNull
      public String createQuery() {
        final String _query = "DELETE FROM technique_aliases WHERE techniqueId = ?";
        return _query;
      }
    };
    this.__preparedStmtOfClearSteps = new SharedSQLiteStatement(__db) {
      @Override
      @NonNull
      public String createQuery() {
        final String _query = "DELETE FROM steps WHERE techniqueId = ?";
        return _query;
      }
    };
    this.__preparedStmtOfClearTransitions = new SharedSQLiteStatement(__db) {
      @Override
      @NonNull
      public String createQuery() {
        final String _query = "DELETE FROM transitions WHERE techniqueId = ?";
        return _query;
      }
    };
    this.__preparedStmtOfClearVideos = new SharedSQLiteStatement(__db) {
      @Override
      @NonNull
      public String createQuery() {
        final String _query = "DELETE FROM videos WHERE techniqueId = ?";
        return _query;
      }
    };
    this.__preparedStmtOfClearLinks = new SharedSQLiteStatement(__db) {
      @Override
      @NonNull
      public String createQuery() {
        final String _query = "DELETE FROM technique_links WHERE techniqueId = ?";
        return _query;
      }
    };
    this.__preparedStmtOfClearRuleSets = new SharedSQLiteStatement(__db) {
      @Override
      @NonNull
      public String createQuery() {
        final String _query = "DELETE FROM rule_sets WHERE techniqueId = ?";
        return _query;
      }
    };
    this.__preparedStmtOfDeleteFts = new SharedSQLiteStatement(__db) {
      @Override
      @NonNull
      public String createQuery() {
        final String _query = "DELETE FROM technique_fts WHERE techniqueId = ?";
        return _query;
      }
    };
    this.__upsertionAdapterOfTechniqueEntity = new EntityUpsertionAdapter<TechniqueEntity>(new EntityInsertionAdapter<TechniqueEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "INSERT INTO `techniques` (`id`,`slug`,`name`,`summary`,`descriptionMd`,`difficulty`,`riskLevel`,`beltCategory`,`stylesCsv`,`mechanicsCsv`,`updatedAt`,`detailFetchedAt`) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final TechniqueEntity entity) {
        statement.bindString(1, entity.getId());
        statement.bindString(2, entity.getSlug());
        statement.bindString(3, entity.getName());
        statement.bindString(4, entity.getSummary());
        statement.bindString(5, entity.getDescriptionMd());
        statement.bindString(6, entity.getDifficulty());
        statement.bindString(7, entity.getRiskLevel());
        statement.bindString(8, entity.getBeltCategory());
        statement.bindString(9, entity.getStylesCsv());
        statement.bindString(10, entity.getMechanicsCsv());
        statement.bindString(11, entity.getUpdatedAt());
        if (entity.getDetailFetchedAt() == null) {
          statement.bindNull(12);
        } else {
          statement.bindLong(12, entity.getDetailFetchedAt());
        }
      }
    }, new EntityDeletionOrUpdateAdapter<TechniqueEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "UPDATE `techniques` SET `id` = ?,`slug` = ?,`name` = ?,`summary` = ?,`descriptionMd` = ?,`difficulty` = ?,`riskLevel` = ?,`beltCategory` = ?,`stylesCsv` = ?,`mechanicsCsv` = ?,`updatedAt` = ?,`detailFetchedAt` = ? WHERE `id` = ?";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final TechniqueEntity entity) {
        statement.bindString(1, entity.getId());
        statement.bindString(2, entity.getSlug());
        statement.bindString(3, entity.getName());
        statement.bindString(4, entity.getSummary());
        statement.bindString(5, entity.getDescriptionMd());
        statement.bindString(6, entity.getDifficulty());
        statement.bindString(7, entity.getRiskLevel());
        statement.bindString(8, entity.getBeltCategory());
        statement.bindString(9, entity.getStylesCsv());
        statement.bindString(10, entity.getMechanicsCsv());
        statement.bindString(11, entity.getUpdatedAt());
        if (entity.getDetailFetchedAt() == null) {
          statement.bindNull(12);
        } else {
          statement.bindLong(12, entity.getDetailFetchedAt());
        }
        statement.bindString(13, entity.getId());
      }
    });
    this.__upsertionAdapterOfAliasEntity = new EntityUpsertionAdapter<AliasEntity>(new EntityInsertionAdapter<AliasEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "INSERT INTO `technique_aliases` (`techniqueId`,`text`,`language`,`style`) VALUES (?,?,?,?)";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final AliasEntity entity) {
        statement.bindString(1, entity.getTechniqueId());
        statement.bindString(2, entity.getText());
        statement.bindString(3, entity.getLanguage());
        statement.bindString(4, entity.getStyle());
      }
    }, new EntityDeletionOrUpdateAdapter<AliasEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "UPDATE `technique_aliases` SET `techniqueId` = ?,`text` = ?,`language` = ?,`style` = ? WHERE `techniqueId` = ? AND `text` = ? AND `language` = ? AND `style` = ?";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final AliasEntity entity) {
        statement.bindString(1, entity.getTechniqueId());
        statement.bindString(2, entity.getText());
        statement.bindString(3, entity.getLanguage());
        statement.bindString(4, entity.getStyle());
        statement.bindString(5, entity.getTechniqueId());
        statement.bindString(6, entity.getText());
        statement.bindString(7, entity.getLanguage());
        statement.bindString(8, entity.getStyle());
      }
    });
    this.__upsertionAdapterOfStepEntity = new EntityUpsertionAdapter<StepEntity>(new EntityInsertionAdapter<StepEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "INSERT INTO `steps` (`techniqueId`,`ordinal`,`textMd`) VALUES (?,?,?)";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final StepEntity entity) {
        statement.bindString(1, entity.getTechniqueId());
        statement.bindLong(2, entity.getOrdinal());
        statement.bindString(3, entity.getTextMd());
      }
    }, new EntityDeletionOrUpdateAdapter<StepEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "UPDATE `steps` SET `techniqueId` = ?,`ordinal` = ?,`textMd` = ? WHERE `techniqueId` = ? AND `ordinal` = ?";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final StepEntity entity) {
        statement.bindString(1, entity.getTechniqueId());
        statement.bindLong(2, entity.getOrdinal());
        statement.bindString(3, entity.getTextMd());
        statement.bindString(4, entity.getTechniqueId());
        statement.bindLong(5, entity.getOrdinal());
      }
    });
    this.__upsertionAdapterOfTransitionEntity = new EntityUpsertionAdapter<TransitionEntity>(new EntityInsertionAdapter<TransitionEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "INSERT INTO `transitions` (`id`,`techniqueId`,`fromSlug`,`toSlug`,`fromName`,`toName`,`type`) VALUES (?,?,?,?,?,?,?)";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final TransitionEntity entity) {
        statement.bindString(1, entity.getId());
        statement.bindString(2, entity.getTechniqueId());
        statement.bindString(3, entity.getFromSlug());
        statement.bindString(4, entity.getToSlug());
        statement.bindString(5, entity.getFromName());
        statement.bindString(6, entity.getToName());
        statement.bindString(7, entity.getType());
      }
    }, new EntityDeletionOrUpdateAdapter<TransitionEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "UPDATE `transitions` SET `id` = ?,`techniqueId` = ?,`fromSlug` = ?,`toSlug` = ?,`fromName` = ?,`toName` = ?,`type` = ? WHERE `id` = ?";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final TransitionEntity entity) {
        statement.bindString(1, entity.getId());
        statement.bindString(2, entity.getTechniqueId());
        statement.bindString(3, entity.getFromSlug());
        statement.bindString(4, entity.getToSlug());
        statement.bindString(5, entity.getFromName());
        statement.bindString(6, entity.getToName());
        statement.bindString(7, entity.getType());
        statement.bindString(8, entity.getId());
      }
    });
    this.__upsertionAdapterOfVideoEntity = new EntityUpsertionAdapter<VideoEntity>(new EntityInsertionAdapter<VideoEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "INSERT INTO `videos` (`techniqueId`,`externalId`,`title`,`channelName`,`startSeconds`,`durationSeconds`,`thumbnailUrl`,`isPrimary`) VALUES (?,?,?,?,?,?,?,?)";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final VideoEntity entity) {
        statement.bindString(1, entity.getTechniqueId());
        statement.bindString(2, entity.getExternalId());
        statement.bindString(3, entity.getTitle());
        statement.bindString(4, entity.getChannelName());
        statement.bindLong(5, entity.getStartSeconds());
        if (entity.getDurationSeconds() == null) {
          statement.bindNull(6);
        } else {
          statement.bindLong(6, entity.getDurationSeconds());
        }
        if (entity.getThumbnailUrl() == null) {
          statement.bindNull(7);
        } else {
          statement.bindString(7, entity.getThumbnailUrl());
        }
        final int _tmp = entity.isPrimary() ? 1 : 0;
        statement.bindLong(8, _tmp);
      }
    }, new EntityDeletionOrUpdateAdapter<VideoEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "UPDATE `videos` SET `techniqueId` = ?,`externalId` = ?,`title` = ?,`channelName` = ?,`startSeconds` = ?,`durationSeconds` = ?,`thumbnailUrl` = ?,`isPrimary` = ? WHERE `techniqueId` = ? AND `externalId` = ?";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final VideoEntity entity) {
        statement.bindString(1, entity.getTechniqueId());
        statement.bindString(2, entity.getExternalId());
        statement.bindString(3, entity.getTitle());
        statement.bindString(4, entity.getChannelName());
        statement.bindLong(5, entity.getStartSeconds());
        if (entity.getDurationSeconds() == null) {
          statement.bindNull(6);
        } else {
          statement.bindLong(6, entity.getDurationSeconds());
        }
        if (entity.getThumbnailUrl() == null) {
          statement.bindNull(7);
        } else {
          statement.bindString(7, entity.getThumbnailUrl());
        }
        final int _tmp = entity.isPrimary() ? 1 : 0;
        statement.bindLong(8, _tmp);
        statement.bindString(9, entity.getTechniqueId());
        statement.bindString(10, entity.getExternalId());
      }
    });
    this.__upsertionAdapterOfLinkEntity = new EntityUpsertionAdapter<LinkEntity>(new EntityInsertionAdapter<LinkEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "INSERT INTO `technique_links` (`techniqueId`,`targetSlug`,`targetName`,`relation`,`weight`) VALUES (?,?,?,?,?)";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final LinkEntity entity) {
        statement.bindString(1, entity.getTechniqueId());
        statement.bindString(2, entity.getTargetSlug());
        statement.bindString(3, entity.getTargetName());
        statement.bindString(4, entity.getRelation());
        statement.bindDouble(5, entity.getWeight());
      }
    }, new EntityDeletionOrUpdateAdapter<LinkEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "UPDATE `technique_links` SET `techniqueId` = ?,`targetSlug` = ?,`targetName` = ?,`relation` = ?,`weight` = ? WHERE `techniqueId` = ? AND `targetSlug` = ?";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final LinkEntity entity) {
        statement.bindString(1, entity.getTechniqueId());
        statement.bindString(2, entity.getTargetSlug());
        statement.bindString(3, entity.getTargetName());
        statement.bindString(4, entity.getRelation());
        statement.bindDouble(5, entity.getWeight());
        statement.bindString(6, entity.getTechniqueId());
        statement.bindString(7, entity.getTargetSlug());
      }
    });
    this.__upsertionAdapterOfRuleSetEntity = new EntityUpsertionAdapter<RuleSetEntity>(new EntityInsertionAdapter<RuleSetEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "INSERT INTO `rule_sets` (`techniqueId`,`code`,`legality`,`minBelt`,`notes`) VALUES (?,?,?,?,?)";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final RuleSetEntity entity) {
        statement.bindString(1, entity.getTechniqueId());
        statement.bindString(2, entity.getCode());
        statement.bindString(3, entity.getLegality());
        statement.bindString(4, entity.getMinBelt());
        if (entity.getNotes() == null) {
          statement.bindNull(5);
        } else {
          statement.bindString(5, entity.getNotes());
        }
      }
    }, new EntityDeletionOrUpdateAdapter<RuleSetEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "UPDATE `rule_sets` SET `techniqueId` = ?,`code` = ?,`legality` = ?,`minBelt` = ?,`notes` = ? WHERE `techniqueId` = ? AND `code` = ?";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final RuleSetEntity entity) {
        statement.bindString(1, entity.getTechniqueId());
        statement.bindString(2, entity.getCode());
        statement.bindString(3, entity.getLegality());
        statement.bindString(4, entity.getMinBelt());
        if (entity.getNotes() == null) {
          statement.bindNull(5);
        } else {
          statement.bindString(5, entity.getNotes());
        }
        statement.bindString(6, entity.getTechniqueId());
        statement.bindString(7, entity.getCode());
      }
    });
    this.__upsertionAdapterOfPositionEntity = new EntityUpsertionAdapter<PositionEntity>(new EntityInsertionAdapter<PositionEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "INSERT INTO `positions` (`id`,`slug`,`name`,`category`,`context`,`description`,`incoming`,`outgoing`) VALUES (?,?,?,?,?,?,?,?)";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final PositionEntity entity) {
        statement.bindString(1, entity.getId());
        statement.bindString(2, entity.getSlug());
        statement.bindString(3, entity.getName());
        statement.bindString(4, entity.getCategory());
        statement.bindString(5, entity.getContext());
        statement.bindString(6, entity.getDescription());
        statement.bindLong(7, entity.getIncoming());
        statement.bindLong(8, entity.getOutgoing());
      }
    }, new EntityDeletionOrUpdateAdapter<PositionEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "UPDATE `positions` SET `id` = ?,`slug` = ?,`name` = ?,`category` = ?,`context` = ?,`description` = ?,`incoming` = ?,`outgoing` = ? WHERE `id` = ?";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final PositionEntity entity) {
        statement.bindString(1, entity.getId());
        statement.bindString(2, entity.getSlug());
        statement.bindString(3, entity.getName());
        statement.bindString(4, entity.getCategory());
        statement.bindString(5, entity.getContext());
        statement.bindString(6, entity.getDescription());
        statement.bindLong(7, entity.getIncoming());
        statement.bindLong(8, entity.getOutgoing());
        statement.bindString(9, entity.getId());
      }
    });
    this.__upsertionAdapterOfSyncStateEntity = new EntityUpsertionAdapter<SyncStateEntity>(new EntityInsertionAdapter<SyncStateEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "INSERT INTO `sync_state` (`key`,`value`) VALUES (?,?)";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final SyncStateEntity entity) {
        statement.bindString(1, entity.getKey());
        statement.bindString(2, entity.getValue());
      }
    }, new EntityDeletionOrUpdateAdapter<SyncStateEntity>(__db) {
      @Override
      @NonNull
      protected String createQuery() {
        return "UPDATE `sync_state` SET `key` = ?,`value` = ? WHERE `key` = ?";
      }

      @Override
      protected void bind(@NonNull final SupportSQLiteStatement statement,
          @NonNull final SyncStateEntity entity) {
        statement.bindString(1, entity.getKey());
        statement.bindString(2, entity.getValue());
        statement.bindString(3, entity.getKey());
      }
    });
  }

  @Override
  public Object upsertFts(final List<TechniqueFtsEntity> items,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        __db.beginTransaction();
        try {
          __insertionAdapterOfTechniqueFtsEntity.insert(items);
          __db.setTransactionSuccessful();
          return Unit.INSTANCE;
        } finally {
          __db.endTransaction();
        }
      }
    }, $completion);
  }

  @Override
  public Object deleteTechnique(final String slug, final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        final SupportSQLiteStatement _stmt = __preparedStmtOfDeleteTechnique.acquire();
        int _argIndex = 1;
        _stmt.bindString(_argIndex, slug);
        try {
          __db.beginTransaction();
          try {
            _stmt.executeUpdateDelete();
            __db.setTransactionSuccessful();
            return Unit.INSTANCE;
          } finally {
            __db.endTransaction();
          }
        } finally {
          __preparedStmtOfDeleteTechnique.release(_stmt);
        }
      }
    }, $completion);
  }

  @Override
  public Object clearAliases(final String techniqueId,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        final SupportSQLiteStatement _stmt = __preparedStmtOfClearAliases.acquire();
        int _argIndex = 1;
        _stmt.bindString(_argIndex, techniqueId);
        try {
          __db.beginTransaction();
          try {
            _stmt.executeUpdateDelete();
            __db.setTransactionSuccessful();
            return Unit.INSTANCE;
          } finally {
            __db.endTransaction();
          }
        } finally {
          __preparedStmtOfClearAliases.release(_stmt);
        }
      }
    }, $completion);
  }

  @Override
  public Object clearSteps(final String techniqueId, final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        final SupportSQLiteStatement _stmt = __preparedStmtOfClearSteps.acquire();
        int _argIndex = 1;
        _stmt.bindString(_argIndex, techniqueId);
        try {
          __db.beginTransaction();
          try {
            _stmt.executeUpdateDelete();
            __db.setTransactionSuccessful();
            return Unit.INSTANCE;
          } finally {
            __db.endTransaction();
          }
        } finally {
          __preparedStmtOfClearSteps.release(_stmt);
        }
      }
    }, $completion);
  }

  @Override
  public Object clearTransitions(final String techniqueId,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        final SupportSQLiteStatement _stmt = __preparedStmtOfClearTransitions.acquire();
        int _argIndex = 1;
        _stmt.bindString(_argIndex, techniqueId);
        try {
          __db.beginTransaction();
          try {
            _stmt.executeUpdateDelete();
            __db.setTransactionSuccessful();
            return Unit.INSTANCE;
          } finally {
            __db.endTransaction();
          }
        } finally {
          __preparedStmtOfClearTransitions.release(_stmt);
        }
      }
    }, $completion);
  }

  @Override
  public Object clearVideos(final String techniqueId,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        final SupportSQLiteStatement _stmt = __preparedStmtOfClearVideos.acquire();
        int _argIndex = 1;
        _stmt.bindString(_argIndex, techniqueId);
        try {
          __db.beginTransaction();
          try {
            _stmt.executeUpdateDelete();
            __db.setTransactionSuccessful();
            return Unit.INSTANCE;
          } finally {
            __db.endTransaction();
          }
        } finally {
          __preparedStmtOfClearVideos.release(_stmt);
        }
      }
    }, $completion);
  }

  @Override
  public Object clearLinks(final String techniqueId, final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        final SupportSQLiteStatement _stmt = __preparedStmtOfClearLinks.acquire();
        int _argIndex = 1;
        _stmt.bindString(_argIndex, techniqueId);
        try {
          __db.beginTransaction();
          try {
            _stmt.executeUpdateDelete();
            __db.setTransactionSuccessful();
            return Unit.INSTANCE;
          } finally {
            __db.endTransaction();
          }
        } finally {
          __preparedStmtOfClearLinks.release(_stmt);
        }
      }
    }, $completion);
  }

  @Override
  public Object clearRuleSets(final String techniqueId,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        final SupportSQLiteStatement _stmt = __preparedStmtOfClearRuleSets.acquire();
        int _argIndex = 1;
        _stmt.bindString(_argIndex, techniqueId);
        try {
          __db.beginTransaction();
          try {
            _stmt.executeUpdateDelete();
            __db.setTransactionSuccessful();
            return Unit.INSTANCE;
          } finally {
            __db.endTransaction();
          }
        } finally {
          __preparedStmtOfClearRuleSets.release(_stmt);
        }
      }
    }, $completion);
  }

  @Override
  public Object deleteFts(final String techniqueId, final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        final SupportSQLiteStatement _stmt = __preparedStmtOfDeleteFts.acquire();
        int _argIndex = 1;
        _stmt.bindString(_argIndex, techniqueId);
        try {
          __db.beginTransaction();
          try {
            _stmt.executeUpdateDelete();
            __db.setTransactionSuccessful();
            return Unit.INSTANCE;
          } finally {
            __db.endTransaction();
          }
        } finally {
          __preparedStmtOfDeleteFts.release(_stmt);
        }
      }
    }, $completion);
  }

  @Override
  public Object upsertTechniques(final List<TechniqueEntity> items,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        __db.beginTransaction();
        try {
          __upsertionAdapterOfTechniqueEntity.upsert(items);
          __db.setTransactionSuccessful();
          return Unit.INSTANCE;
        } finally {
          __db.endTransaction();
        }
      }
    }, $completion);
  }

  @Override
  public Object upsertAliases(final List<AliasEntity> items,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        __db.beginTransaction();
        try {
          __upsertionAdapterOfAliasEntity.upsert(items);
          __db.setTransactionSuccessful();
          return Unit.INSTANCE;
        } finally {
          __db.endTransaction();
        }
      }
    }, $completion);
  }

  @Override
  public Object upsertSteps(final List<StepEntity> items,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        __db.beginTransaction();
        try {
          __upsertionAdapterOfStepEntity.upsert(items);
          __db.setTransactionSuccessful();
          return Unit.INSTANCE;
        } finally {
          __db.endTransaction();
        }
      }
    }, $completion);
  }

  @Override
  public Object upsertTransitions(final List<TransitionEntity> items,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        __db.beginTransaction();
        try {
          __upsertionAdapterOfTransitionEntity.upsert(items);
          __db.setTransactionSuccessful();
          return Unit.INSTANCE;
        } finally {
          __db.endTransaction();
        }
      }
    }, $completion);
  }

  @Override
  public Object upsertVideos(final List<VideoEntity> items,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        __db.beginTransaction();
        try {
          __upsertionAdapterOfVideoEntity.upsert(items);
          __db.setTransactionSuccessful();
          return Unit.INSTANCE;
        } finally {
          __db.endTransaction();
        }
      }
    }, $completion);
  }

  @Override
  public Object upsertLinks(final List<LinkEntity> items,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        __db.beginTransaction();
        try {
          __upsertionAdapterOfLinkEntity.upsert(items);
          __db.setTransactionSuccessful();
          return Unit.INSTANCE;
        } finally {
          __db.endTransaction();
        }
      }
    }, $completion);
  }

  @Override
  public Object upsertRuleSets(final List<RuleSetEntity> items,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        __db.beginTransaction();
        try {
          __upsertionAdapterOfRuleSetEntity.upsert(items);
          __db.setTransactionSuccessful();
          return Unit.INSTANCE;
        } finally {
          __db.endTransaction();
        }
      }
    }, $completion);
  }

  @Override
  public Object upsertPositions(final List<PositionEntity> items,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        __db.beginTransaction();
        try {
          __upsertionAdapterOfPositionEntity.upsert(items);
          __db.setTransactionSuccessful();
          return Unit.INSTANCE;
        } finally {
          __db.endTransaction();
        }
      }
    }, $completion);
  }

  @Override
  public Object putSyncValue(final SyncStateEntity entity,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        __db.beginTransaction();
        try {
          __upsertionAdapterOfSyncStateEntity.upsert(entity);
          __db.setTransactionSuccessful();
          return Unit.INSTANCE;
        } finally {
          __db.endTransaction();
        }
      }
    }, $completion);
  }

  @Override
  public Flow<List<TechniqueEntity>> observeTechniques() {
    final String _sql = "SELECT * FROM techniques ORDER BY name";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 0);
    return CoroutinesRoom.createFlow(__db, false, new String[] {"techniques"}, new Callable<List<TechniqueEntity>>() {
      @Override
      @NonNull
      public List<TechniqueEntity> call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final int _cursorIndexOfId = CursorUtil.getColumnIndexOrThrow(_cursor, "id");
          final int _cursorIndexOfSlug = CursorUtil.getColumnIndexOrThrow(_cursor, "slug");
          final int _cursorIndexOfName = CursorUtil.getColumnIndexOrThrow(_cursor, "name");
          final int _cursorIndexOfSummary = CursorUtil.getColumnIndexOrThrow(_cursor, "summary");
          final int _cursorIndexOfDescriptionMd = CursorUtil.getColumnIndexOrThrow(_cursor, "descriptionMd");
          final int _cursorIndexOfDifficulty = CursorUtil.getColumnIndexOrThrow(_cursor, "difficulty");
          final int _cursorIndexOfRiskLevel = CursorUtil.getColumnIndexOrThrow(_cursor, "riskLevel");
          final int _cursorIndexOfBeltCategory = CursorUtil.getColumnIndexOrThrow(_cursor, "beltCategory");
          final int _cursorIndexOfStylesCsv = CursorUtil.getColumnIndexOrThrow(_cursor, "stylesCsv");
          final int _cursorIndexOfMechanicsCsv = CursorUtil.getColumnIndexOrThrow(_cursor, "mechanicsCsv");
          final int _cursorIndexOfUpdatedAt = CursorUtil.getColumnIndexOrThrow(_cursor, "updatedAt");
          final int _cursorIndexOfDetailFetchedAt = CursorUtil.getColumnIndexOrThrow(_cursor, "detailFetchedAt");
          final List<TechniqueEntity> _result = new ArrayList<TechniqueEntity>(_cursor.getCount());
          while (_cursor.moveToNext()) {
            final TechniqueEntity _item;
            final String _tmpId;
            _tmpId = _cursor.getString(_cursorIndexOfId);
            final String _tmpSlug;
            _tmpSlug = _cursor.getString(_cursorIndexOfSlug);
            final String _tmpName;
            _tmpName = _cursor.getString(_cursorIndexOfName);
            final String _tmpSummary;
            _tmpSummary = _cursor.getString(_cursorIndexOfSummary);
            final String _tmpDescriptionMd;
            _tmpDescriptionMd = _cursor.getString(_cursorIndexOfDescriptionMd);
            final String _tmpDifficulty;
            _tmpDifficulty = _cursor.getString(_cursorIndexOfDifficulty);
            final String _tmpRiskLevel;
            _tmpRiskLevel = _cursor.getString(_cursorIndexOfRiskLevel);
            final String _tmpBeltCategory;
            _tmpBeltCategory = _cursor.getString(_cursorIndexOfBeltCategory);
            final String _tmpStylesCsv;
            _tmpStylesCsv = _cursor.getString(_cursorIndexOfStylesCsv);
            final String _tmpMechanicsCsv;
            _tmpMechanicsCsv = _cursor.getString(_cursorIndexOfMechanicsCsv);
            final String _tmpUpdatedAt;
            _tmpUpdatedAt = _cursor.getString(_cursorIndexOfUpdatedAt);
            final Long _tmpDetailFetchedAt;
            if (_cursor.isNull(_cursorIndexOfDetailFetchedAt)) {
              _tmpDetailFetchedAt = null;
            } else {
              _tmpDetailFetchedAt = _cursor.getLong(_cursorIndexOfDetailFetchedAt);
            }
            _item = new TechniqueEntity(_tmpId,_tmpSlug,_tmpName,_tmpSummary,_tmpDescriptionMd,_tmpDifficulty,_tmpRiskLevel,_tmpBeltCategory,_tmpStylesCsv,_tmpMechanicsCsv,_tmpUpdatedAt,_tmpDetailFetchedAt);
            _result.add(_item);
          }
          return _result;
        } finally {
          _cursor.close();
        }
      }

      @Override
      protected void finalize() {
        _statement.release();
      }
    });
  }

  @Override
  public Flow<TechniqueEntity> observeTechnique(final String slug) {
    final String _sql = "SELECT * FROM techniques WHERE slug = ? LIMIT 1";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 1);
    int _argIndex = 1;
    _statement.bindString(_argIndex, slug);
    return CoroutinesRoom.createFlow(__db, false, new String[] {"techniques"}, new Callable<TechniqueEntity>() {
      @Override
      @Nullable
      public TechniqueEntity call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final int _cursorIndexOfId = CursorUtil.getColumnIndexOrThrow(_cursor, "id");
          final int _cursorIndexOfSlug = CursorUtil.getColumnIndexOrThrow(_cursor, "slug");
          final int _cursorIndexOfName = CursorUtil.getColumnIndexOrThrow(_cursor, "name");
          final int _cursorIndexOfSummary = CursorUtil.getColumnIndexOrThrow(_cursor, "summary");
          final int _cursorIndexOfDescriptionMd = CursorUtil.getColumnIndexOrThrow(_cursor, "descriptionMd");
          final int _cursorIndexOfDifficulty = CursorUtil.getColumnIndexOrThrow(_cursor, "difficulty");
          final int _cursorIndexOfRiskLevel = CursorUtil.getColumnIndexOrThrow(_cursor, "riskLevel");
          final int _cursorIndexOfBeltCategory = CursorUtil.getColumnIndexOrThrow(_cursor, "beltCategory");
          final int _cursorIndexOfStylesCsv = CursorUtil.getColumnIndexOrThrow(_cursor, "stylesCsv");
          final int _cursorIndexOfMechanicsCsv = CursorUtil.getColumnIndexOrThrow(_cursor, "mechanicsCsv");
          final int _cursorIndexOfUpdatedAt = CursorUtil.getColumnIndexOrThrow(_cursor, "updatedAt");
          final int _cursorIndexOfDetailFetchedAt = CursorUtil.getColumnIndexOrThrow(_cursor, "detailFetchedAt");
          final TechniqueEntity _result;
          if (_cursor.moveToFirst()) {
            final String _tmpId;
            _tmpId = _cursor.getString(_cursorIndexOfId);
            final String _tmpSlug;
            _tmpSlug = _cursor.getString(_cursorIndexOfSlug);
            final String _tmpName;
            _tmpName = _cursor.getString(_cursorIndexOfName);
            final String _tmpSummary;
            _tmpSummary = _cursor.getString(_cursorIndexOfSummary);
            final String _tmpDescriptionMd;
            _tmpDescriptionMd = _cursor.getString(_cursorIndexOfDescriptionMd);
            final String _tmpDifficulty;
            _tmpDifficulty = _cursor.getString(_cursorIndexOfDifficulty);
            final String _tmpRiskLevel;
            _tmpRiskLevel = _cursor.getString(_cursorIndexOfRiskLevel);
            final String _tmpBeltCategory;
            _tmpBeltCategory = _cursor.getString(_cursorIndexOfBeltCategory);
            final String _tmpStylesCsv;
            _tmpStylesCsv = _cursor.getString(_cursorIndexOfStylesCsv);
            final String _tmpMechanicsCsv;
            _tmpMechanicsCsv = _cursor.getString(_cursorIndexOfMechanicsCsv);
            final String _tmpUpdatedAt;
            _tmpUpdatedAt = _cursor.getString(_cursorIndexOfUpdatedAt);
            final Long _tmpDetailFetchedAt;
            if (_cursor.isNull(_cursorIndexOfDetailFetchedAt)) {
              _tmpDetailFetchedAt = null;
            } else {
              _tmpDetailFetchedAt = _cursor.getLong(_cursorIndexOfDetailFetchedAt);
            }
            _result = new TechniqueEntity(_tmpId,_tmpSlug,_tmpName,_tmpSummary,_tmpDescriptionMd,_tmpDifficulty,_tmpRiskLevel,_tmpBeltCategory,_tmpStylesCsv,_tmpMechanicsCsv,_tmpUpdatedAt,_tmpDetailFetchedAt);
          } else {
            _result = null;
          }
          return _result;
        } finally {
          _cursor.close();
        }
      }

      @Override
      protected void finalize() {
        _statement.release();
      }
    });
  }

  @Override
  public Object technique(final String slug,
      final Continuation<? super TechniqueEntity> $completion) {
    final String _sql = "SELECT * FROM techniques WHERE slug = ? LIMIT 1";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 1);
    int _argIndex = 1;
    _statement.bindString(_argIndex, slug);
    final CancellationSignal _cancellationSignal = DBUtil.createCancellationSignal();
    return CoroutinesRoom.execute(__db, false, _cancellationSignal, new Callable<TechniqueEntity>() {
      @Override
      @Nullable
      public TechniqueEntity call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final int _cursorIndexOfId = CursorUtil.getColumnIndexOrThrow(_cursor, "id");
          final int _cursorIndexOfSlug = CursorUtil.getColumnIndexOrThrow(_cursor, "slug");
          final int _cursorIndexOfName = CursorUtil.getColumnIndexOrThrow(_cursor, "name");
          final int _cursorIndexOfSummary = CursorUtil.getColumnIndexOrThrow(_cursor, "summary");
          final int _cursorIndexOfDescriptionMd = CursorUtil.getColumnIndexOrThrow(_cursor, "descriptionMd");
          final int _cursorIndexOfDifficulty = CursorUtil.getColumnIndexOrThrow(_cursor, "difficulty");
          final int _cursorIndexOfRiskLevel = CursorUtil.getColumnIndexOrThrow(_cursor, "riskLevel");
          final int _cursorIndexOfBeltCategory = CursorUtil.getColumnIndexOrThrow(_cursor, "beltCategory");
          final int _cursorIndexOfStylesCsv = CursorUtil.getColumnIndexOrThrow(_cursor, "stylesCsv");
          final int _cursorIndexOfMechanicsCsv = CursorUtil.getColumnIndexOrThrow(_cursor, "mechanicsCsv");
          final int _cursorIndexOfUpdatedAt = CursorUtil.getColumnIndexOrThrow(_cursor, "updatedAt");
          final int _cursorIndexOfDetailFetchedAt = CursorUtil.getColumnIndexOrThrow(_cursor, "detailFetchedAt");
          final TechniqueEntity _result;
          if (_cursor.moveToFirst()) {
            final String _tmpId;
            _tmpId = _cursor.getString(_cursorIndexOfId);
            final String _tmpSlug;
            _tmpSlug = _cursor.getString(_cursorIndexOfSlug);
            final String _tmpName;
            _tmpName = _cursor.getString(_cursorIndexOfName);
            final String _tmpSummary;
            _tmpSummary = _cursor.getString(_cursorIndexOfSummary);
            final String _tmpDescriptionMd;
            _tmpDescriptionMd = _cursor.getString(_cursorIndexOfDescriptionMd);
            final String _tmpDifficulty;
            _tmpDifficulty = _cursor.getString(_cursorIndexOfDifficulty);
            final String _tmpRiskLevel;
            _tmpRiskLevel = _cursor.getString(_cursorIndexOfRiskLevel);
            final String _tmpBeltCategory;
            _tmpBeltCategory = _cursor.getString(_cursorIndexOfBeltCategory);
            final String _tmpStylesCsv;
            _tmpStylesCsv = _cursor.getString(_cursorIndexOfStylesCsv);
            final String _tmpMechanicsCsv;
            _tmpMechanicsCsv = _cursor.getString(_cursorIndexOfMechanicsCsv);
            final String _tmpUpdatedAt;
            _tmpUpdatedAt = _cursor.getString(_cursorIndexOfUpdatedAt);
            final Long _tmpDetailFetchedAt;
            if (_cursor.isNull(_cursorIndexOfDetailFetchedAt)) {
              _tmpDetailFetchedAt = null;
            } else {
              _tmpDetailFetchedAt = _cursor.getLong(_cursorIndexOfDetailFetchedAt);
            }
            _result = new TechniqueEntity(_tmpId,_tmpSlug,_tmpName,_tmpSummary,_tmpDescriptionMd,_tmpDifficulty,_tmpRiskLevel,_tmpBeltCategory,_tmpStylesCsv,_tmpMechanicsCsv,_tmpUpdatedAt,_tmpDetailFetchedAt);
          } else {
            _result = null;
          }
          return _result;
        } finally {
          _cursor.close();
          _statement.release();
        }
      }
    }, $completion);
  }

  @Override
  public Object techniqueCount(final Continuation<? super Integer> $completion) {
    final String _sql = "SELECT COUNT(*) FROM techniques";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 0);
    final CancellationSignal _cancellationSignal = DBUtil.createCancellationSignal();
    return CoroutinesRoom.execute(__db, false, _cancellationSignal, new Callable<Integer>() {
      @Override
      @NonNull
      public Integer call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final Integer _result;
          if (_cursor.moveToFirst()) {
            final int _tmp;
            _tmp = _cursor.getInt(0);
            _result = _tmp;
          } else {
            _result = 0;
          }
          return _result;
        } finally {
          _cursor.close();
          _statement.release();
        }
      }
    }, $completion);
  }

  @Override
  public Object aliases(final String techniqueId,
      final Continuation<? super List<AliasEntity>> $completion) {
    final String _sql = "SELECT * FROM technique_aliases WHERE techniqueId = ? ORDER BY style, text";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 1);
    int _argIndex = 1;
    _statement.bindString(_argIndex, techniqueId);
    final CancellationSignal _cancellationSignal = DBUtil.createCancellationSignal();
    return CoroutinesRoom.execute(__db, false, _cancellationSignal, new Callable<List<AliasEntity>>() {
      @Override
      @NonNull
      public List<AliasEntity> call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final int _cursorIndexOfTechniqueId = CursorUtil.getColumnIndexOrThrow(_cursor, "techniqueId");
          final int _cursorIndexOfText = CursorUtil.getColumnIndexOrThrow(_cursor, "text");
          final int _cursorIndexOfLanguage = CursorUtil.getColumnIndexOrThrow(_cursor, "language");
          final int _cursorIndexOfStyle = CursorUtil.getColumnIndexOrThrow(_cursor, "style");
          final List<AliasEntity> _result = new ArrayList<AliasEntity>(_cursor.getCount());
          while (_cursor.moveToNext()) {
            final AliasEntity _item;
            final String _tmpTechniqueId;
            _tmpTechniqueId = _cursor.getString(_cursorIndexOfTechniqueId);
            final String _tmpText;
            _tmpText = _cursor.getString(_cursorIndexOfText);
            final String _tmpLanguage;
            _tmpLanguage = _cursor.getString(_cursorIndexOfLanguage);
            final String _tmpStyle;
            _tmpStyle = _cursor.getString(_cursorIndexOfStyle);
            _item = new AliasEntity(_tmpTechniqueId,_tmpText,_tmpLanguage,_tmpStyle);
            _result.add(_item);
          }
          return _result;
        } finally {
          _cursor.close();
          _statement.release();
        }
      }
    }, $completion);
  }

  @Override
  public Object steps(final String techniqueId,
      final Continuation<? super List<StepEntity>> $completion) {
    final String _sql = "SELECT * FROM steps WHERE techniqueId = ? ORDER BY ordinal";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 1);
    int _argIndex = 1;
    _statement.bindString(_argIndex, techniqueId);
    final CancellationSignal _cancellationSignal = DBUtil.createCancellationSignal();
    return CoroutinesRoom.execute(__db, false, _cancellationSignal, new Callable<List<StepEntity>>() {
      @Override
      @NonNull
      public List<StepEntity> call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final int _cursorIndexOfTechniqueId = CursorUtil.getColumnIndexOrThrow(_cursor, "techniqueId");
          final int _cursorIndexOfOrdinal = CursorUtil.getColumnIndexOrThrow(_cursor, "ordinal");
          final int _cursorIndexOfTextMd = CursorUtil.getColumnIndexOrThrow(_cursor, "textMd");
          final List<StepEntity> _result = new ArrayList<StepEntity>(_cursor.getCount());
          while (_cursor.moveToNext()) {
            final StepEntity _item;
            final String _tmpTechniqueId;
            _tmpTechniqueId = _cursor.getString(_cursorIndexOfTechniqueId);
            final int _tmpOrdinal;
            _tmpOrdinal = _cursor.getInt(_cursorIndexOfOrdinal);
            final String _tmpTextMd;
            _tmpTextMd = _cursor.getString(_cursorIndexOfTextMd);
            _item = new StepEntity(_tmpTechniqueId,_tmpOrdinal,_tmpTextMd);
            _result.add(_item);
          }
          return _result;
        } finally {
          _cursor.close();
          _statement.release();
        }
      }
    }, $completion);
  }

  @Override
  public Object transitions(final String techniqueId,
      final Continuation<? super List<TransitionEntity>> $completion) {
    final String _sql = "SELECT * FROM transitions WHERE techniqueId = ?";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 1);
    int _argIndex = 1;
    _statement.bindString(_argIndex, techniqueId);
    final CancellationSignal _cancellationSignal = DBUtil.createCancellationSignal();
    return CoroutinesRoom.execute(__db, false, _cancellationSignal, new Callable<List<TransitionEntity>>() {
      @Override
      @NonNull
      public List<TransitionEntity> call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final int _cursorIndexOfId = CursorUtil.getColumnIndexOrThrow(_cursor, "id");
          final int _cursorIndexOfTechniqueId = CursorUtil.getColumnIndexOrThrow(_cursor, "techniqueId");
          final int _cursorIndexOfFromSlug = CursorUtil.getColumnIndexOrThrow(_cursor, "fromSlug");
          final int _cursorIndexOfToSlug = CursorUtil.getColumnIndexOrThrow(_cursor, "toSlug");
          final int _cursorIndexOfFromName = CursorUtil.getColumnIndexOrThrow(_cursor, "fromName");
          final int _cursorIndexOfToName = CursorUtil.getColumnIndexOrThrow(_cursor, "toName");
          final int _cursorIndexOfType = CursorUtil.getColumnIndexOrThrow(_cursor, "type");
          final List<TransitionEntity> _result = new ArrayList<TransitionEntity>(_cursor.getCount());
          while (_cursor.moveToNext()) {
            final TransitionEntity _item;
            final String _tmpId;
            _tmpId = _cursor.getString(_cursorIndexOfId);
            final String _tmpTechniqueId;
            _tmpTechniqueId = _cursor.getString(_cursorIndexOfTechniqueId);
            final String _tmpFromSlug;
            _tmpFromSlug = _cursor.getString(_cursorIndexOfFromSlug);
            final String _tmpToSlug;
            _tmpToSlug = _cursor.getString(_cursorIndexOfToSlug);
            final String _tmpFromName;
            _tmpFromName = _cursor.getString(_cursorIndexOfFromName);
            final String _tmpToName;
            _tmpToName = _cursor.getString(_cursorIndexOfToName);
            final String _tmpType;
            _tmpType = _cursor.getString(_cursorIndexOfType);
            _item = new TransitionEntity(_tmpId,_tmpTechniqueId,_tmpFromSlug,_tmpToSlug,_tmpFromName,_tmpToName,_tmpType);
            _result.add(_item);
          }
          return _result;
        } finally {
          _cursor.close();
          _statement.release();
        }
      }
    }, $completion);
  }

  @Override
  public Object videos(final String techniqueId,
      final Continuation<? super List<VideoEntity>> $completion) {
    final String _sql = "SELECT * FROM videos WHERE techniqueId = ? ORDER BY isPrimary DESC, externalId";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 1);
    int _argIndex = 1;
    _statement.bindString(_argIndex, techniqueId);
    final CancellationSignal _cancellationSignal = DBUtil.createCancellationSignal();
    return CoroutinesRoom.execute(__db, false, _cancellationSignal, new Callable<List<VideoEntity>>() {
      @Override
      @NonNull
      public List<VideoEntity> call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final int _cursorIndexOfTechniqueId = CursorUtil.getColumnIndexOrThrow(_cursor, "techniqueId");
          final int _cursorIndexOfExternalId = CursorUtil.getColumnIndexOrThrow(_cursor, "externalId");
          final int _cursorIndexOfTitle = CursorUtil.getColumnIndexOrThrow(_cursor, "title");
          final int _cursorIndexOfChannelName = CursorUtil.getColumnIndexOrThrow(_cursor, "channelName");
          final int _cursorIndexOfStartSeconds = CursorUtil.getColumnIndexOrThrow(_cursor, "startSeconds");
          final int _cursorIndexOfDurationSeconds = CursorUtil.getColumnIndexOrThrow(_cursor, "durationSeconds");
          final int _cursorIndexOfThumbnailUrl = CursorUtil.getColumnIndexOrThrow(_cursor, "thumbnailUrl");
          final int _cursorIndexOfIsPrimary = CursorUtil.getColumnIndexOrThrow(_cursor, "isPrimary");
          final List<VideoEntity> _result = new ArrayList<VideoEntity>(_cursor.getCount());
          while (_cursor.moveToNext()) {
            final VideoEntity _item;
            final String _tmpTechniqueId;
            _tmpTechniqueId = _cursor.getString(_cursorIndexOfTechniqueId);
            final String _tmpExternalId;
            _tmpExternalId = _cursor.getString(_cursorIndexOfExternalId);
            final String _tmpTitle;
            _tmpTitle = _cursor.getString(_cursorIndexOfTitle);
            final String _tmpChannelName;
            _tmpChannelName = _cursor.getString(_cursorIndexOfChannelName);
            final int _tmpStartSeconds;
            _tmpStartSeconds = _cursor.getInt(_cursorIndexOfStartSeconds);
            final Integer _tmpDurationSeconds;
            if (_cursor.isNull(_cursorIndexOfDurationSeconds)) {
              _tmpDurationSeconds = null;
            } else {
              _tmpDurationSeconds = _cursor.getInt(_cursorIndexOfDurationSeconds);
            }
            final String _tmpThumbnailUrl;
            if (_cursor.isNull(_cursorIndexOfThumbnailUrl)) {
              _tmpThumbnailUrl = null;
            } else {
              _tmpThumbnailUrl = _cursor.getString(_cursorIndexOfThumbnailUrl);
            }
            final boolean _tmpIsPrimary;
            final int _tmp;
            _tmp = _cursor.getInt(_cursorIndexOfIsPrimary);
            _tmpIsPrimary = _tmp != 0;
            _item = new VideoEntity(_tmpTechniqueId,_tmpExternalId,_tmpTitle,_tmpChannelName,_tmpStartSeconds,_tmpDurationSeconds,_tmpThumbnailUrl,_tmpIsPrimary);
            _result.add(_item);
          }
          return _result;
        } finally {
          _cursor.close();
          _statement.release();
        }
      }
    }, $completion);
  }

  @Override
  public Object links(final String techniqueId,
      final Continuation<? super List<LinkEntity>> $completion) {
    final String _sql = "SELECT * FROM technique_links WHERE techniqueId = ? ORDER BY weight DESC";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 1);
    int _argIndex = 1;
    _statement.bindString(_argIndex, techniqueId);
    final CancellationSignal _cancellationSignal = DBUtil.createCancellationSignal();
    return CoroutinesRoom.execute(__db, false, _cancellationSignal, new Callable<List<LinkEntity>>() {
      @Override
      @NonNull
      public List<LinkEntity> call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final int _cursorIndexOfTechniqueId = CursorUtil.getColumnIndexOrThrow(_cursor, "techniqueId");
          final int _cursorIndexOfTargetSlug = CursorUtil.getColumnIndexOrThrow(_cursor, "targetSlug");
          final int _cursorIndexOfTargetName = CursorUtil.getColumnIndexOrThrow(_cursor, "targetName");
          final int _cursorIndexOfRelation = CursorUtil.getColumnIndexOrThrow(_cursor, "relation");
          final int _cursorIndexOfWeight = CursorUtil.getColumnIndexOrThrow(_cursor, "weight");
          final List<LinkEntity> _result = new ArrayList<LinkEntity>(_cursor.getCount());
          while (_cursor.moveToNext()) {
            final LinkEntity _item;
            final String _tmpTechniqueId;
            _tmpTechniqueId = _cursor.getString(_cursorIndexOfTechniqueId);
            final String _tmpTargetSlug;
            _tmpTargetSlug = _cursor.getString(_cursorIndexOfTargetSlug);
            final String _tmpTargetName;
            _tmpTargetName = _cursor.getString(_cursorIndexOfTargetName);
            final String _tmpRelation;
            _tmpRelation = _cursor.getString(_cursorIndexOfRelation);
            final double _tmpWeight;
            _tmpWeight = _cursor.getDouble(_cursorIndexOfWeight);
            _item = new LinkEntity(_tmpTechniqueId,_tmpTargetSlug,_tmpTargetName,_tmpRelation,_tmpWeight);
            _result.add(_item);
          }
          return _result;
        } finally {
          _cursor.close();
          _statement.release();
        }
      }
    }, $completion);
  }

  @Override
  public Object ruleSets(final String techniqueId,
      final Continuation<? super List<RuleSetEntity>> $completion) {
    final String _sql = "SELECT * FROM rule_sets WHERE techniqueId = ?";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 1);
    int _argIndex = 1;
    _statement.bindString(_argIndex, techniqueId);
    final CancellationSignal _cancellationSignal = DBUtil.createCancellationSignal();
    return CoroutinesRoom.execute(__db, false, _cancellationSignal, new Callable<List<RuleSetEntity>>() {
      @Override
      @NonNull
      public List<RuleSetEntity> call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final int _cursorIndexOfTechniqueId = CursorUtil.getColumnIndexOrThrow(_cursor, "techniqueId");
          final int _cursorIndexOfCode = CursorUtil.getColumnIndexOrThrow(_cursor, "code");
          final int _cursorIndexOfLegality = CursorUtil.getColumnIndexOrThrow(_cursor, "legality");
          final int _cursorIndexOfMinBelt = CursorUtil.getColumnIndexOrThrow(_cursor, "minBelt");
          final int _cursorIndexOfNotes = CursorUtil.getColumnIndexOrThrow(_cursor, "notes");
          final List<RuleSetEntity> _result = new ArrayList<RuleSetEntity>(_cursor.getCount());
          while (_cursor.moveToNext()) {
            final RuleSetEntity _item;
            final String _tmpTechniqueId;
            _tmpTechniqueId = _cursor.getString(_cursorIndexOfTechniqueId);
            final String _tmpCode;
            _tmpCode = _cursor.getString(_cursorIndexOfCode);
            final String _tmpLegality;
            _tmpLegality = _cursor.getString(_cursorIndexOfLegality);
            final String _tmpMinBelt;
            _tmpMinBelt = _cursor.getString(_cursorIndexOfMinBelt);
            final String _tmpNotes;
            if (_cursor.isNull(_cursorIndexOfNotes)) {
              _tmpNotes = null;
            } else {
              _tmpNotes = _cursor.getString(_cursorIndexOfNotes);
            }
            _item = new RuleSetEntity(_tmpTechniqueId,_tmpCode,_tmpLegality,_tmpMinBelt,_tmpNotes);
            _result.add(_item);
          }
          return _result;
        } finally {
          _cursor.close();
          _statement.release();
        }
      }
    }, $completion);
  }

  @Override
  public Flow<List<PositionEntity>> observePositions() {
    final String _sql = "SELECT * FROM positions ORDER BY name";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 0);
    return CoroutinesRoom.createFlow(__db, false, new String[] {"positions"}, new Callable<List<PositionEntity>>() {
      @Override
      @NonNull
      public List<PositionEntity> call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final int _cursorIndexOfId = CursorUtil.getColumnIndexOrThrow(_cursor, "id");
          final int _cursorIndexOfSlug = CursorUtil.getColumnIndexOrThrow(_cursor, "slug");
          final int _cursorIndexOfName = CursorUtil.getColumnIndexOrThrow(_cursor, "name");
          final int _cursorIndexOfCategory = CursorUtil.getColumnIndexOrThrow(_cursor, "category");
          final int _cursorIndexOfContext = CursorUtil.getColumnIndexOrThrow(_cursor, "context");
          final int _cursorIndexOfDescription = CursorUtil.getColumnIndexOrThrow(_cursor, "description");
          final int _cursorIndexOfIncoming = CursorUtil.getColumnIndexOrThrow(_cursor, "incoming");
          final int _cursorIndexOfOutgoing = CursorUtil.getColumnIndexOrThrow(_cursor, "outgoing");
          final List<PositionEntity> _result = new ArrayList<PositionEntity>(_cursor.getCount());
          while (_cursor.moveToNext()) {
            final PositionEntity _item;
            final String _tmpId;
            _tmpId = _cursor.getString(_cursorIndexOfId);
            final String _tmpSlug;
            _tmpSlug = _cursor.getString(_cursorIndexOfSlug);
            final String _tmpName;
            _tmpName = _cursor.getString(_cursorIndexOfName);
            final String _tmpCategory;
            _tmpCategory = _cursor.getString(_cursorIndexOfCategory);
            final String _tmpContext;
            _tmpContext = _cursor.getString(_cursorIndexOfContext);
            final String _tmpDescription;
            _tmpDescription = _cursor.getString(_cursorIndexOfDescription);
            final int _tmpIncoming;
            _tmpIncoming = _cursor.getInt(_cursorIndexOfIncoming);
            final int _tmpOutgoing;
            _tmpOutgoing = _cursor.getInt(_cursorIndexOfOutgoing);
            _item = new PositionEntity(_tmpId,_tmpSlug,_tmpName,_tmpCategory,_tmpContext,_tmpDescription,_tmpIncoming,_tmpOutgoing);
            _result.add(_item);
          }
          return _result;
        } finally {
          _cursor.close();
        }
      }

      @Override
      protected void finalize() {
        _statement.release();
      }
    });
  }

  @Override
  public Object positions(final Continuation<? super List<PositionEntity>> $completion) {
    final String _sql = "SELECT * FROM positions ORDER BY name";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 0);
    final CancellationSignal _cancellationSignal = DBUtil.createCancellationSignal();
    return CoroutinesRoom.execute(__db, false, _cancellationSignal, new Callable<List<PositionEntity>>() {
      @Override
      @NonNull
      public List<PositionEntity> call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final int _cursorIndexOfId = CursorUtil.getColumnIndexOrThrow(_cursor, "id");
          final int _cursorIndexOfSlug = CursorUtil.getColumnIndexOrThrow(_cursor, "slug");
          final int _cursorIndexOfName = CursorUtil.getColumnIndexOrThrow(_cursor, "name");
          final int _cursorIndexOfCategory = CursorUtil.getColumnIndexOrThrow(_cursor, "category");
          final int _cursorIndexOfContext = CursorUtil.getColumnIndexOrThrow(_cursor, "context");
          final int _cursorIndexOfDescription = CursorUtil.getColumnIndexOrThrow(_cursor, "description");
          final int _cursorIndexOfIncoming = CursorUtil.getColumnIndexOrThrow(_cursor, "incoming");
          final int _cursorIndexOfOutgoing = CursorUtil.getColumnIndexOrThrow(_cursor, "outgoing");
          final List<PositionEntity> _result = new ArrayList<PositionEntity>(_cursor.getCount());
          while (_cursor.moveToNext()) {
            final PositionEntity _item;
            final String _tmpId;
            _tmpId = _cursor.getString(_cursorIndexOfId);
            final String _tmpSlug;
            _tmpSlug = _cursor.getString(_cursorIndexOfSlug);
            final String _tmpName;
            _tmpName = _cursor.getString(_cursorIndexOfName);
            final String _tmpCategory;
            _tmpCategory = _cursor.getString(_cursorIndexOfCategory);
            final String _tmpContext;
            _tmpContext = _cursor.getString(_cursorIndexOfContext);
            final String _tmpDescription;
            _tmpDescription = _cursor.getString(_cursorIndexOfDescription);
            final int _tmpIncoming;
            _tmpIncoming = _cursor.getInt(_cursorIndexOfIncoming);
            final int _tmpOutgoing;
            _tmpOutgoing = _cursor.getInt(_cursorIndexOfOutgoing);
            _item = new PositionEntity(_tmpId,_tmpSlug,_tmpName,_tmpCategory,_tmpContext,_tmpDescription,_tmpIncoming,_tmpOutgoing);
            _result.add(_item);
          }
          return _result;
        } finally {
          _cursor.close();
          _statement.release();
        }
      }
    }, $completion);
  }

  @Override
  public Object allTransitions(final Continuation<? super List<TransitionEntity>> $completion) {
    final String _sql = "SELECT * FROM transitions";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 0);
    final CancellationSignal _cancellationSignal = DBUtil.createCancellationSignal();
    return CoroutinesRoom.execute(__db, false, _cancellationSignal, new Callable<List<TransitionEntity>>() {
      @Override
      @NonNull
      public List<TransitionEntity> call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final int _cursorIndexOfId = CursorUtil.getColumnIndexOrThrow(_cursor, "id");
          final int _cursorIndexOfTechniqueId = CursorUtil.getColumnIndexOrThrow(_cursor, "techniqueId");
          final int _cursorIndexOfFromSlug = CursorUtil.getColumnIndexOrThrow(_cursor, "fromSlug");
          final int _cursorIndexOfToSlug = CursorUtil.getColumnIndexOrThrow(_cursor, "toSlug");
          final int _cursorIndexOfFromName = CursorUtil.getColumnIndexOrThrow(_cursor, "fromName");
          final int _cursorIndexOfToName = CursorUtil.getColumnIndexOrThrow(_cursor, "toName");
          final int _cursorIndexOfType = CursorUtil.getColumnIndexOrThrow(_cursor, "type");
          final List<TransitionEntity> _result = new ArrayList<TransitionEntity>(_cursor.getCount());
          while (_cursor.moveToNext()) {
            final TransitionEntity _item;
            final String _tmpId;
            _tmpId = _cursor.getString(_cursorIndexOfId);
            final String _tmpTechniqueId;
            _tmpTechniqueId = _cursor.getString(_cursorIndexOfTechniqueId);
            final String _tmpFromSlug;
            _tmpFromSlug = _cursor.getString(_cursorIndexOfFromSlug);
            final String _tmpToSlug;
            _tmpToSlug = _cursor.getString(_cursorIndexOfToSlug);
            final String _tmpFromName;
            _tmpFromName = _cursor.getString(_cursorIndexOfFromName);
            final String _tmpToName;
            _tmpToName = _cursor.getString(_cursorIndexOfToName);
            final String _tmpType;
            _tmpType = _cursor.getString(_cursorIndexOfType);
            _item = new TransitionEntity(_tmpId,_tmpTechniqueId,_tmpFromSlug,_tmpToSlug,_tmpFromName,_tmpToName,_tmpType);
            _result.add(_item);
          }
          return _result;
        } finally {
          _cursor.close();
          _statement.release();
        }
      }
    }, $completion);
  }

  @Override
  public Object searchFts(final String query, final int limit,
      final Continuation<? super List<TechniqueEntity>> $completion) {
    final String _sql = "\n"
            + "        SELECT t.* FROM techniques t\n"
            + "        JOIN technique_fts ON t.id = technique_fts.techniqueId\n"
            + "        WHERE technique_fts MATCH ?\n"
            + "        ORDER BY t.name\n"
            + "        LIMIT ?\n"
            + "        ";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 2);
    int _argIndex = 1;
    _statement.bindString(_argIndex, query);
    _argIndex = 2;
    _statement.bindLong(_argIndex, limit);
    final CancellationSignal _cancellationSignal = DBUtil.createCancellationSignal();
    return CoroutinesRoom.execute(__db, false, _cancellationSignal, new Callable<List<TechniqueEntity>>() {
      @Override
      @NonNull
      public List<TechniqueEntity> call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final int _cursorIndexOfId = CursorUtil.getColumnIndexOrThrow(_cursor, "id");
          final int _cursorIndexOfSlug = CursorUtil.getColumnIndexOrThrow(_cursor, "slug");
          final int _cursorIndexOfName = CursorUtil.getColumnIndexOrThrow(_cursor, "name");
          final int _cursorIndexOfSummary = CursorUtil.getColumnIndexOrThrow(_cursor, "summary");
          final int _cursorIndexOfDescriptionMd = CursorUtil.getColumnIndexOrThrow(_cursor, "descriptionMd");
          final int _cursorIndexOfDifficulty = CursorUtil.getColumnIndexOrThrow(_cursor, "difficulty");
          final int _cursorIndexOfRiskLevel = CursorUtil.getColumnIndexOrThrow(_cursor, "riskLevel");
          final int _cursorIndexOfBeltCategory = CursorUtil.getColumnIndexOrThrow(_cursor, "beltCategory");
          final int _cursorIndexOfStylesCsv = CursorUtil.getColumnIndexOrThrow(_cursor, "stylesCsv");
          final int _cursorIndexOfMechanicsCsv = CursorUtil.getColumnIndexOrThrow(_cursor, "mechanicsCsv");
          final int _cursorIndexOfUpdatedAt = CursorUtil.getColumnIndexOrThrow(_cursor, "updatedAt");
          final int _cursorIndexOfDetailFetchedAt = CursorUtil.getColumnIndexOrThrow(_cursor, "detailFetchedAt");
          final List<TechniqueEntity> _result = new ArrayList<TechniqueEntity>(_cursor.getCount());
          while (_cursor.moveToNext()) {
            final TechniqueEntity _item;
            final String _tmpId;
            _tmpId = _cursor.getString(_cursorIndexOfId);
            final String _tmpSlug;
            _tmpSlug = _cursor.getString(_cursorIndexOfSlug);
            final String _tmpName;
            _tmpName = _cursor.getString(_cursorIndexOfName);
            final String _tmpSummary;
            _tmpSummary = _cursor.getString(_cursorIndexOfSummary);
            final String _tmpDescriptionMd;
            _tmpDescriptionMd = _cursor.getString(_cursorIndexOfDescriptionMd);
            final String _tmpDifficulty;
            _tmpDifficulty = _cursor.getString(_cursorIndexOfDifficulty);
            final String _tmpRiskLevel;
            _tmpRiskLevel = _cursor.getString(_cursorIndexOfRiskLevel);
            final String _tmpBeltCategory;
            _tmpBeltCategory = _cursor.getString(_cursorIndexOfBeltCategory);
            final String _tmpStylesCsv;
            _tmpStylesCsv = _cursor.getString(_cursorIndexOfStylesCsv);
            final String _tmpMechanicsCsv;
            _tmpMechanicsCsv = _cursor.getString(_cursorIndexOfMechanicsCsv);
            final String _tmpUpdatedAt;
            _tmpUpdatedAt = _cursor.getString(_cursorIndexOfUpdatedAt);
            final Long _tmpDetailFetchedAt;
            if (_cursor.isNull(_cursorIndexOfDetailFetchedAt)) {
              _tmpDetailFetchedAt = null;
            } else {
              _tmpDetailFetchedAt = _cursor.getLong(_cursorIndexOfDetailFetchedAt);
            }
            _item = new TechniqueEntity(_tmpId,_tmpSlug,_tmpName,_tmpSummary,_tmpDescriptionMd,_tmpDifficulty,_tmpRiskLevel,_tmpBeltCategory,_tmpStylesCsv,_tmpMechanicsCsv,_tmpUpdatedAt,_tmpDetailFetchedAt);
            _result.add(_item);
          }
          return _result;
        } finally {
          _cursor.close();
          _statement.release();
        }
      }
    }, $completion);
  }

  @Override
  public Object searchLike(final String query, final int limit,
      final Continuation<? super List<TechniqueEntity>> $completion) {
    final String _sql = "SELECT * FROM techniques WHERE name LIKE '%' || ? || '%' ORDER BY name LIMIT ?";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 2);
    int _argIndex = 1;
    _statement.bindString(_argIndex, query);
    _argIndex = 2;
    _statement.bindLong(_argIndex, limit);
    final CancellationSignal _cancellationSignal = DBUtil.createCancellationSignal();
    return CoroutinesRoom.execute(__db, false, _cancellationSignal, new Callable<List<TechniqueEntity>>() {
      @Override
      @NonNull
      public List<TechniqueEntity> call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final int _cursorIndexOfId = CursorUtil.getColumnIndexOrThrow(_cursor, "id");
          final int _cursorIndexOfSlug = CursorUtil.getColumnIndexOrThrow(_cursor, "slug");
          final int _cursorIndexOfName = CursorUtil.getColumnIndexOrThrow(_cursor, "name");
          final int _cursorIndexOfSummary = CursorUtil.getColumnIndexOrThrow(_cursor, "summary");
          final int _cursorIndexOfDescriptionMd = CursorUtil.getColumnIndexOrThrow(_cursor, "descriptionMd");
          final int _cursorIndexOfDifficulty = CursorUtil.getColumnIndexOrThrow(_cursor, "difficulty");
          final int _cursorIndexOfRiskLevel = CursorUtil.getColumnIndexOrThrow(_cursor, "riskLevel");
          final int _cursorIndexOfBeltCategory = CursorUtil.getColumnIndexOrThrow(_cursor, "beltCategory");
          final int _cursorIndexOfStylesCsv = CursorUtil.getColumnIndexOrThrow(_cursor, "stylesCsv");
          final int _cursorIndexOfMechanicsCsv = CursorUtil.getColumnIndexOrThrow(_cursor, "mechanicsCsv");
          final int _cursorIndexOfUpdatedAt = CursorUtil.getColumnIndexOrThrow(_cursor, "updatedAt");
          final int _cursorIndexOfDetailFetchedAt = CursorUtil.getColumnIndexOrThrow(_cursor, "detailFetchedAt");
          final List<TechniqueEntity> _result = new ArrayList<TechniqueEntity>(_cursor.getCount());
          while (_cursor.moveToNext()) {
            final TechniqueEntity _item;
            final String _tmpId;
            _tmpId = _cursor.getString(_cursorIndexOfId);
            final String _tmpSlug;
            _tmpSlug = _cursor.getString(_cursorIndexOfSlug);
            final String _tmpName;
            _tmpName = _cursor.getString(_cursorIndexOfName);
            final String _tmpSummary;
            _tmpSummary = _cursor.getString(_cursorIndexOfSummary);
            final String _tmpDescriptionMd;
            _tmpDescriptionMd = _cursor.getString(_cursorIndexOfDescriptionMd);
            final String _tmpDifficulty;
            _tmpDifficulty = _cursor.getString(_cursorIndexOfDifficulty);
            final String _tmpRiskLevel;
            _tmpRiskLevel = _cursor.getString(_cursorIndexOfRiskLevel);
            final String _tmpBeltCategory;
            _tmpBeltCategory = _cursor.getString(_cursorIndexOfBeltCategory);
            final String _tmpStylesCsv;
            _tmpStylesCsv = _cursor.getString(_cursorIndexOfStylesCsv);
            final String _tmpMechanicsCsv;
            _tmpMechanicsCsv = _cursor.getString(_cursorIndexOfMechanicsCsv);
            final String _tmpUpdatedAt;
            _tmpUpdatedAt = _cursor.getString(_cursorIndexOfUpdatedAt);
            final Long _tmpDetailFetchedAt;
            if (_cursor.isNull(_cursorIndexOfDetailFetchedAt)) {
              _tmpDetailFetchedAt = null;
            } else {
              _tmpDetailFetchedAt = _cursor.getLong(_cursorIndexOfDetailFetchedAt);
            }
            _item = new TechniqueEntity(_tmpId,_tmpSlug,_tmpName,_tmpSummary,_tmpDescriptionMd,_tmpDifficulty,_tmpRiskLevel,_tmpBeltCategory,_tmpStylesCsv,_tmpMechanicsCsv,_tmpUpdatedAt,_tmpDetailFetchedAt);
            _result.add(_item);
          }
          return _result;
        } finally {
          _cursor.close();
          _statement.release();
        }
      }
    }, $completion);
  }

  @Override
  public Object syncValue(final String key, final Continuation<? super String> $completion) {
    final String _sql = "SELECT value FROM sync_state WHERE key = ?";
    final RoomSQLiteQuery _statement = RoomSQLiteQuery.acquire(_sql, 1);
    int _argIndex = 1;
    _statement.bindString(_argIndex, key);
    final CancellationSignal _cancellationSignal = DBUtil.createCancellationSignal();
    return CoroutinesRoom.execute(__db, false, _cancellationSignal, new Callable<String>() {
      @Override
      @Nullable
      public String call() throws Exception {
        final Cursor _cursor = DBUtil.query(__db, _statement, false, null);
        try {
          final String _result;
          if (_cursor.moveToFirst()) {
            if (_cursor.isNull(0)) {
              _result = null;
            } else {
              _result = _cursor.getString(0);
            }
          } else {
            _result = null;
          }
          return _result;
        } finally {
          _cursor.close();
          _statement.release();
        }
      }
    }, $completion);
  }

  @Override
  public Object deleteTechniquesNotIn(final List<String> slugs,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        final StringBuilder _stringBuilder = StringUtil.newStringBuilder();
        _stringBuilder.append("DELETE FROM techniques WHERE slug NOT IN (");
        final int _inputSize = slugs.size();
        StringUtil.appendPlaceholders(_stringBuilder, _inputSize);
        _stringBuilder.append(")");
        final String _sql = _stringBuilder.toString();
        final SupportSQLiteStatement _stmt = __db.compileStatement(_sql);
        int _argIndex = 1;
        for (String _item : slugs) {
          _stmt.bindString(_argIndex, _item);
          _argIndex++;
        }
        __db.beginTransaction();
        try {
          _stmt.executeUpdateDelete();
          __db.setTransactionSuccessful();
          return Unit.INSTANCE;
        } finally {
          __db.endTransaction();
        }
      }
    }, $completion);
  }

  @Override
  public Object deletePositionsNotIn(final List<String> slugs,
      final Continuation<? super Unit> $completion) {
    return CoroutinesRoom.execute(__db, true, new Callable<Unit>() {
      @Override
      @NonNull
      public Unit call() throws Exception {
        final StringBuilder _stringBuilder = StringUtil.newStringBuilder();
        _stringBuilder.append("DELETE FROM positions WHERE slug NOT IN (");
        final int _inputSize = slugs.size();
        StringUtil.appendPlaceholders(_stringBuilder, _inputSize);
        _stringBuilder.append(")");
        final String _sql = _stringBuilder.toString();
        final SupportSQLiteStatement _stmt = __db.compileStatement(_sql);
        int _argIndex = 1;
        for (String _item : slugs) {
          _stmt.bindString(_argIndex, _item);
          _argIndex++;
        }
        __db.beginTransaction();
        try {
          _stmt.executeUpdateDelete();
          __db.setTransactionSuccessful();
          return Unit.INSTANCE;
        } finally {
          __db.endTransaction();
        }
      }
    }, $completion);
  }

  @NonNull
  public static List<Class<?>> getRequiredConverters() {
    return Collections.emptyList();
  }
}
