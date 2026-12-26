/* ============================================================
   DEMLX — session
   Who is signed in, as one observable state the routes and pages read.

   With the API (VITE_AUTH_API=on, services/auth.ts) the server decides:
   the state starts as "loading", GET /auth/session settles it, and the
   only proof of a session is the HttpOnly cookie the page never sees.
   Nothing about it is written to localStorage, and a stale preview
   session found there is deleted rather than believed. The session is
   checked again when the tab comes back after a while, so one that ended
   on the server (seven days, or "sign out everywhere") ends here too.

   Without the API (the static Pages preview) there is no server to ask.
   The preview keeps its old, labelled demo session so the product can be
   explored: it is entered only through "Explore the preview", never by a
   code that pretends to have been checked, and it holds no credential.

   Account isolation: this build still keeps learning progress in the
   browser (services/progress.ts). Each real sign-in is compared with the
   last account that used this browser (a one-way hash of the address,
   never the address); when it is someone else, the previous learner's
   progress, preferences, notices and Mentor thread are cleared first.
   The same learner signing back in keeps what they had.
   ============================================================ */
import type { Session } from '@/types';
import { createStore, safeStorage } from '@/lib/store';
import { AUTH_API, authApi, passwordApi } from '@/services/auth';
import type { AuthResult, VerifyInput } from '@/services/auth';

export type SessionState =
  | { status: 'loading' }
  /** the server could not be asked (offline, or it did not answer) */
  | { status: 'unknown' }
  | { status: 'in'; session: Session; preview: boolean }
  | { status: 'out'; reason?: 'expired' };

const DEMO_KEY = 'demlx.session.v1';
const OWNER_KEY = 'demlx.owner.v1';
/* how stale a confirmed session may get before a returning tab asks again */
const RECHECK_MS = 5 * 60 * 1000;

function readDemo(): Session | null {
  const raw = safeStorage.get(DEMO_KEY);
  if (!raw) return null;
  try { return JSON.parse(raw) as Session; } catch { return null; }
}

function initial(): SessionState {
  if (AUTH_API) {
    /* a preview session is not a session: never trust it on a live build */
    safeStorage.remove(DEMO_KEY);
    return { status: 'loading' };
  }
  const demo = readDemo();
  return demo ? { status: 'in', session: demo, preview: true } : { status: 'out' };
}

const store = createStore<SessionState>(initial());
let checkedAt = 0;
let inflight: Promise<void> | null = null;

export const sessionStore = { subscribe: store.subscribe, get: store.get };

/** The private data one learner leaves in this browser. Loaded on demand,
    so a visitor who never signs in never downloads these stores. */
async function clearPrivateData(): Promise<void> {
  const [{ progress }, { preferences }, { mentor }, { notices }] = await Promise.all([
    import('@/services/progress'),
    import('@/services/preferences'),
    import('@/services/mentor'),
    import('@/services/notifications'),
  ]);
  progress.reset();
  preferences.clear();
  mentor.clear();
  notices.reset();
}

async function fingerprint(email: string): Promise<string> {
  const text = `demlx-owner:${email.trim().toLowerCase()}`;
  if (globalThis.crypto?.subtle) {
    const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
    return Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, '0')).join('');
  }
  /* no SubtleCrypto (an insecure origin): FNV-1a is enough to tell two
     addresses apart, and still never stores the address itself */
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) { h ^= text.charCodeAt(i); h = Math.imul(h, 0x01000193); }
  return `fnv-${(h >>> 0).toString(16)}`;
}

/** Before a learner's first screen: clear what someone else left here. */
async function claimBrowser(email: string): Promise<void> {
  const mine = await fingerprint(email);
  const last = safeStorage.get(OWNER_KEY);
  if (last && last !== mine) await clearPrivateData();
  safeStorage.set(OWNER_KEY, mine);
}

async function signedIn(s: Session): Promise<void> {
  await claimBrowser(s.email);
  checkedAt = Date.now();
  store.set({ status: 'in', session: s, preview: false });
}

function refresh(): Promise<void> {
  if (!AUTH_API) return Promise.resolve();
  inflight ??= authApi.current().then(async r => {
    if (r.ok) await signedIn(r.data);
    else if (r.problem.kind === 'signed-out') {
      const was = store.get().status === 'in';
      store.set(was ? { status: 'out', reason: 'expired' } : { status: 'out' });
    } else if (store.get().status === 'loading') store.set({ status: 'unknown' });
  }).finally(() => { inflight = null; });
  return inflight;
}

if (AUTH_API && typeof window !== 'undefined') {
  void refresh();
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible' && store.get().status === 'in' && Date.now() - checkedAt > RECHECK_MS) {
      void refresh();
    }
  });
}

export const session = {
  /** the signed-in learner, or null */
  get(): Session | null {
    const s = store.get();
    return s.status === 'in' ? s.session : null;
  },
  isPreview: () => !AUTH_API,

  /** Ask the server again (the retry on the "can't reach DEMLX" screen). */
  refresh,

  async verify(input: VerifyInput): Promise<AuthResult<Session>> {
    const r = await authApi.verifyCode(input);
    if (r.ok) await signedIn(r.data);
    return r;
  },

  /** Email and password (proposed; refused unless the password switch is on). */
  async withPassword(email: string, password: string): Promise<AuthResult<Session>> {
    const r = await passwordApi.login(email, password);
    if (r.ok) await signedIn(r.data);
    return r;
  },

  /**
   * The static preview's way in: a demo session with no credential, entered
   * by a button that says it is a preview. Refused on a live build.
   */
  enterPreview(info: { email?: string; name?: string } = {}): Session | null {
    if (AUTH_API) return null;
    const who: Session = { email: info.email ?? '', name: info.name ?? '', role: 'student', verified: false, at: Date.now() };
    safeStorage.set(DEMO_KEY, JSON.stringify(who));
    store.set({ status: 'in', session: who, preview: true });
    return who;
  },

  /** A call elsewhere was refused with 401: the session has ended. */
  expire(): void {
    if (store.get().status === 'in') store.set({ status: 'out', reason: 'expired' });
  },

  /** Ends the session on the server; only then is it over here. */
  async signOut(): Promise<AuthResult<void>> {
    if (!AUTH_API) {
      safeStorage.remove(DEMO_KEY);
      store.set({ status: 'out' });
      return { ok: true, data: undefined };
    }
    const r = await authApi.logout();
    if (!r.ok && r.problem.kind !== 'signed-out') return r;
    /* the conversation is not kept on the server either (contract) */
    const { mentor } = await import('@/services/mentor');
    mentor.clear();
    store.set({ status: 'out' });
    return { ok: true, data: undefined };
  },

  /** Deletes the account on the server, then everything it left here. */
  async deleteAccount(): Promise<AuthResult<void>> {
    if (AUTH_API) {
      const r = await authApi.deleteAccount();
      if (!r.ok) return r;
    }
    await clearPrivateData();
    safeStorage.remove(OWNER_KEY);
    safeStorage.remove(DEMO_KEY);
    store.set({ status: 'out' });
    return { ok: true, data: undefined };
  },
};
