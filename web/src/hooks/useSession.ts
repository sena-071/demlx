import { useSyncExternalStore } from 'react';
import { sessionStore } from '@/services/session';
import type { SessionState } from '@/services/session';
import type { Session } from '@/types';

const learner = () => {
  const s = sessionStore.get();
  return s.status === 'in' ? s.session : null;
};

/** The signed-in learner, or null (also while the server is being asked). */
export function useSession(): Session | null {
  return useSyncExternalStore(sessionStore.subscribe, learner, learner);
}

/** The whole state, for the places that must tell "not yet known" from "signed out". */
export function useSessionState(): SessionState {
  return useSyncExternalStore(sessionStore.subscribe, sessionStore.get, sessionStore.get);
}
