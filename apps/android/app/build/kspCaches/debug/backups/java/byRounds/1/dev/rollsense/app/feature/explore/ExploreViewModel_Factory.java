package dev.rollsense.app.feature.explore;

import dagger.internal.DaggerGenerated;
import dagger.internal.Factory;
import dagger.internal.QualifierMetadata;
import dagger.internal.ScopeMetadata;
import dev.rollsense.app.core.data.CatalogueRepository;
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
public final class ExploreViewModel_Factory implements Factory<ExploreViewModel> {
  private final Provider<CatalogueRepository> repositoryProvider;

  public ExploreViewModel_Factory(Provider<CatalogueRepository> repositoryProvider) {
    this.repositoryProvider = repositoryProvider;
  }

  @Override
  public ExploreViewModel get() {
    return newInstance(repositoryProvider.get());
  }

  public static ExploreViewModel_Factory create(Provider<CatalogueRepository> repositoryProvider) {
    return new ExploreViewModel_Factory(repositoryProvider);
  }

  public static ExploreViewModel newInstance(CatalogueRepository repository) {
    return new ExploreViewModel(repository);
  }
}
