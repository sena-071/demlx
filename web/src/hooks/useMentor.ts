import { useSyncExternalStore } from 'react';
import { mentorStore } from '@/services/mentor';
import type { Thread } from '@/services/mentor';

/** The Mentor thread, as React state. */
export function useMentor(): Thread {
  return useSyncExternalStore(mentorStore.subscribe, mentorStore.get, mentorStore.get);
}
