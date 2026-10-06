import { useSyncExternalStore } from 'react';
import { preferencesStore } from '@/services/preferences';
import type { Preferences } from '@/types';

export function usePreferences(): Preferences {
  return useSyncExternalStore(preferencesStore.subscribe, preferencesStore.get, preferencesStore.get);
}
