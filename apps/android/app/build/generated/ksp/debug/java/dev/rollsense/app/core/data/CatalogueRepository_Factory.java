package dev.rollsense.app.core.data;

import dagger.internal.DaggerGenerated;
import dagger.internal.Factory;
import dagger.internal.QualifierMetadata;
import dagger.internal.ScopeMetadata;
import dev.rollsense.app.core.database.CatalogueDao;
import dev.rollsense.app.core.database.RollSenseDatabase;
import dev.rollsense.app.core.network.RollSenseApi;
import javax.annotation.processing.Generated;
import javax.inject.Provider;

@ScopeMetadata("javax.inject.Singleton")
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
public final class CatalogueRepository_Factory implements Factory<CatalogueRepository> {
  private final Provider<RollSenseApi> apiProvider;

  private final Provider<CatalogueDao> daoProvider;

  private final Provider<RollSenseDatabase> dbProvider;

  public CatalogueRepository_Factory(Provider<RollSenseApi> apiProvider,
      Provider<CatalogueDao> daoProvider, Provider<RollSenseDatabase> dbProvider) {
    this.apiProvider = apiProvider;
    this.daoProvider = daoProvider;
    this.dbProvider = dbProvider;
  }

  @Override
  public CatalogueRepository get() {
    return newInstance(apiProvider.get(), daoProvider.get(), dbProvider.get());
  }

  public static CatalogueRepository_Factory create(Provider<RollSenseApi> apiProvider,
      Provider<CatalogueDao> daoProvider, Provider<RollSenseDatabase> dbProvider) {
    return new CatalogueRepository_Factory(apiProvider, daoProvider, dbProvider);
  }

  public static CatalogueRepository newInstance(RollSenseApi api, CatalogueDao dao,
      RollSenseDatabase db) {
    return new CatalogueRepository(api, dao, db);
  }
}
