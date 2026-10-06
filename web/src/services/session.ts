/* ============================================================
   DEMLX — session
   PHASE NOTE: simulated. It records that someone signed in so the shell
   can switch between the public site and the product. No credential is
   ever stored. [BACKEND] replace with real auth (cookie or token).
   ============================================================ */
import type { Role, Session } from '@/types';
import { createStore, safeStorage } from '@/lib/store';

const KEY = 'demlx.session.v1';

function read(): Session | null {
  const raw = safeStorage.get(KEY);
  if (!raw) return null;
  try { return JSON.parse(raw) as Session; } catch { return null; }
}

const store = createStore<Session | null>(read());

export const sessionStore = { subscribe: store.subscribe, get: store.get };

export interface SignInInput {
  email?: string;
  name?: string;
  role?: Role;
}

export const session = {
  get: store.get,
  isSignedIn: () => store.get() !== null,

  signIn(info: SignInInput = {}): Session {
    const who: Session = {
      email: info.email ?? '',
      name: info.name ?? '',
      role: info.role ?? 'student',
      verified: false,
      at: Date.now(),
    };
    safeStorage.set(KEY, JSON.stringify(who));
    store.set(who);
    return who;
  },

  signOut(): void {
    safeStorage.remove(KEY);
    store.set(null);
  },
};
