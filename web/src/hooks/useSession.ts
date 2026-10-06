import { useSyncExternalStore } from 'react';
import { sessionStore } from '@/services/session';
import type { Session } from '@/types';

/** The simulated session, or null when nobody is signed in. */
export function useSession(): Session | null {
  return useSyncExternalStore(sessionStore.subscribe, sessionStore.get, sessionStore.get);
}
