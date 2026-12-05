package dev.rollsense.app.feature.search;

import dagger.internal.DaggerGenerated;
import dagger.internal.Factory;
import dagger.internal.QualifierMetadata;
import dagger.internal.ScopeMetadata;
import dev.rollsense.app.core.data.CatalogueRepository;
import dev.rollsense.app.core.data.CatalogueSync;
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
public final class SearchViewModel_Factory implements Factory<SearchViewModel> {
  private final Provider<CatalogueRepository> repositoryProvider;

  private final Provider<CatalogueSync> syncProvider;

  public SearchViewModel_Factory(Provider<CatalogueRepository> repositoryProvider,
      Provider<CatalogueSync> syncProvider) {
    this.repositoryProvider = repositoryProvider;
    this.syncProvider = syncProvider;
  }

  @Override
  public SearchViewModel get() {
    return newInstance(repositoryProvider.get(), syncProvider.get());
  }

  public static SearchViewModel_Factory create(Provider<CatalogueRepository> repositoryProvider,
      Provider<CatalogueSync> syncProvider) {
    return new SearchViewModel_Factory(repositoryProvider, syncProvider);
  }

  public static SearchViewModel newInstance(CatalogueRepository repository, CatalogueSync sync) {
    return new SearchViewModel(repository, sync);
  }
}
