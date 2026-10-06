import { useSyncExternalStore } from 'react';
import { setupStore } from '@/services/setup';
import type { SetupState } from '@/services/setup';

export function useSetup(): SetupState {
  return useSyncExternalStore(setupStore.subscribe, setupStore.get, setupStore.get);
}
