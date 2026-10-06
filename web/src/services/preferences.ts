/* ============================================================
   DEMLX — account preferences
   Local for now; they move to the account record on the server.
   ============================================================ */
import type { Preferences } from '@/types';
import { createStore, safeStorage } from '@/lib/store';

const KEY = 'demlx.prefs.v1';

export const DEFAULT_PREFERENCES: Preferences = {
  dailyGoal: 1,
  sidebarHidden: false,
  notifyReleases: true,
  notifyEvents: true,
  notifyDigest: false,
  showOnBoard: true,
  showBio: true,
};

function read(): Preferences {
  const raw = safeStorage.get(KEY);
  if (!raw) return { ...DEFAULT_PREFERENCES };
  try { return { ...DEFAULT_PREFERENCES, ...(JSON.parse(raw) as Partial<Preferences>) }; }
  catch { return { ...DEFAULT_PREFERENCES }; }
}

const store = createStore<Preferences>(read());

export const preferencesStore = { subscribe: store.subscribe, get: store.get };

export const preferences = {
  get: store.get,
  set(patch: Partial<Preferences>): Preferences {
    const next = { ...store.get(), ...patch };
    safeStorage.set(KEY, JSON.stringify(next));
    store.set(next);
    return next;
  },
  clear(): void {
    safeStorage.remove(KEY);
    store.set({ ...DEFAULT_PREFERENCES });
  },
};
