import { useSyncExternalStore } from 'react';
import { progressStore } from '@/services/progress';
import type { Profile } from '@/types';

/** The learner profile, re-rendering whichever component reads it. */
export function useProgress(): Profile {
  return useSyncExternalStore(progressStore.subscribe, progressStore.get, progressStore.get);
}
