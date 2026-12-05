package dev.rollsense.app.di;

import dagger.internal.DaggerGenerated;
import dagger.internal.Factory;
import dagger.internal.Preconditions;
import dagger.internal.QualifierMetadata;
import dagger.internal.ScopeMetadata;
import dev.rollsense.app.core.database.CatalogueDao;
import dev.rollsense.app.core.database.RollSenseDatabase;
import javax.annotation.processing.Generated;
import javax.inject.Provider;

@ScopeMetadata
@QualifierMetadata
@DaggerGenerated
@Generated(
    value = "dagger.internal.codegen.ComponentProcessor",
    comments = "https://dagger.dev"
)
@SuppressWarnings({
    "unchecked",
    "rawtypes",
    "KotlinInternal",
    "KotlinInternalInJava",
    "cast",
    "deprecation",
    "nullness:initialization.field.uninitialized"
})
public final class DatabaseModule_CatalogueDaoFactory implements Factory<CatalogueDao> {
  private final Provider<RollSenseDatabase> databaseProvider;

  public DatabaseModule_CatalogueDaoFactory(Provider<RollSenseDatabase> databaseProvider) {
    this.databaseProvider = databaseProvider;
  }

  @Override
  public CatalogueDao get() {
    return catalogueDao(databaseProvider.get());
  }

  public static DatabaseModule_CatalogueDaoFactory create(
      Provider<RollSenseDatabase> databaseProvider) {
    return new DatabaseModule_CatalogueDaoFactory(databaseProvider);
  }

  public static CatalogueDao catalogueDao(RollSenseDatabase database) {
    return Preconditions.checkNotNullFromProvides(DatabaseModule.INSTANCE.catalogueDao(database));
  }
}
