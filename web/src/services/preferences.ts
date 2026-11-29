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
  pushAsked: false,
  showOnBoard: true,
  showBio: true,
};

/**
 * Coerce anything from outside to the shape the UI switches on. Storage
 * and the Restore file both land here, and both can hold whatever an
 * earlier version wrote or a hand edit left behind: a string where a
 * switch is read, or a dailyGoal of null that turns the goal ring into
 * NaN%. Each key is taken only when it is already the right type.
 */
function sanitise(saved: unknown): Preferences {
  const out = { ...DEFAULT_PREFERENCES };
  if (!saved || typeof saved !== 'object' || Array.isArray(saved)) return out;
  const input = saved as Record<string, unknown>;
  for (const key of Object.keys(DEFAULT_PREFERENCES) as Array<keyof Preferences>) {
    const value = input[key];
    const expected = typeof DEFAULT_PREFERENCES[key];
    if (expected === 'boolean' && typeof value === 'boolean') {
      (out[key] as boolean) = value;
    } else if (expected === 'number' && typeof value === 'number' && Number.isFinite(value)) {
      (out[key] as number) = value;
    }
  }
  /* the goal drives a division, so it can never be zero or negative */
  out.dailyGoal = Math.max(1, Math.round(out.dailyGoal));
  return out;
}

function read(): Preferences {
  const raw = safeStorage.get(KEY);
  if (!raw) return { ...DEFAULT_PREFERENCES };
  try { return sanitise(JSON.parse(raw)); }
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
  /** Puts back preferences read from an export file, ignoring junk. */
  restore(saved: unknown): Preferences {
    const next = sanitise(saved);
    safeStorage.set(KEY, JSON.stringify(next));
    store.set(next);
    return next;
  },
  clear(): void {
    safeStorage.remove(KEY);
    store.set({ ...DEFAULT_PREFERENCES });
  },
};
