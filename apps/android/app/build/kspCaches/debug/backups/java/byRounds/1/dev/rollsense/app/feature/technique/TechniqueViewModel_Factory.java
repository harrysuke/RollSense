package dev.rollsense.app.feature.technique;

import androidx.lifecycle.SavedStateHandle;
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
public final class TechniqueViewModel_Factory implements Factory<TechniqueViewModel> {
  private final Provider<CatalogueRepository> repositoryProvider;

  private final Provider<SavedStateHandle> savedStateHandleProvider;

  public TechniqueViewModel_Factory(Provider<CatalogueRepository> repositoryProvider,
      Provider<SavedStateHandle> savedStateHandleProvider) {
    this.repositoryProvider = repositoryProvider;
    this.savedStateHandleProvider = savedStateHandleProvider;
  }

  @Override
  public TechniqueViewModel get() {
    return newInstance(repositoryProvider.get(), savedStateHandleProvider.get());
  }

  public static TechniqueViewModel_Factory create(Provider<CatalogueRepository> repositoryProvider,
      Provider<SavedStateHandle> savedStateHandleProvider) {
    return new TechniqueViewModel_Factory(repositoryProvider, savedStateHandleProvider);
  }

  public static TechniqueViewModel newInstance(CatalogueRepository repository,
      SavedStateHandle savedStateHandle) {
    return new TechniqueViewModel(repository, savedStateHandle);
  }
}
