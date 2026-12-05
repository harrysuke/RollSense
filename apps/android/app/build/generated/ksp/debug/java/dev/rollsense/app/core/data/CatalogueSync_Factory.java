package dev.rollsense.app.core.data;

import dagger.internal.DaggerGenerated;
import dagger.internal.Factory;
import dagger.internal.QualifierMetadata;
import dagger.internal.ScopeMetadata;
import dev.rollsense.app.core.database.CatalogueDao;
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
public final class CatalogueSync_Factory implements Factory<CatalogueSync> {
  private final Provider<RollSenseApi> apiProvider;

  private final Provider<CatalogueDao> daoProvider;

  private final Provider<CatalogueRepository> repositoryProvider;

  public CatalogueSync_Factory(Provider<RollSenseApi> apiProvider,
      Provider<CatalogueDao> daoProvider, Provider<CatalogueRepository> repositoryProvider) {
    this.apiProvider = apiProvider;
    this.daoProvider = daoProvider;
    this.repositoryProvider = repositoryProvider;
  }

  @Override
  public CatalogueSync get() {
    return newInstance(apiProvider.get(), daoProvider.get(), repositoryProvider.get());
  }

  public static CatalogueSync_Factory create(Provider<RollSenseApi> apiProvider,
      Provider<CatalogueDao> daoProvider, Provider<CatalogueRepository> repositoryProvider) {
    return new CatalogueSync_Factory(apiProvider, daoProvider, repositoryProvider);
  }

  public static CatalogueSync newInstance(RollSenseApi api, CatalogueDao dao,
      CatalogueRepository repository) {
    return new CatalogueSync(api, dao, repository);
  }
}
