/* ============================================================
   DEMLX — signing in with the DEMLX server
   Codex's contract (backend branch, api/docs/contract.md, "Session and
   identity") is passwordless: an eight-digit code goes to the learner's
   inbox and buys a seven-day session cookie.

     POST   /api/v1/auth/request  {email}
            202 {challengeId, expiresIn:600}
     POST   /api/v1/auth/verify   {challengeId, code}
                                  (+ name, acceptTerms:true to register)
            200 {email,name,role,verified:true,at} and an HttpOnly cookie
     GET    /api/v1/auth/session  200 the same shape, or 401
     POST   /api/v1/auth/logout   {}            204
     DELETE /api/v1/account       {confirm:"DELETE"}  204, or 403
                                  reauthenticate after five minutes

   Errors are {error:{code,requestId}}. The codes this file understands:
   invalid_input 400, invalid_code 401 (wrong, expired or spent: five
   wrong guesses spend a code), sign_in_required 401,
   registration_required_or_disabled 403 (the code is spent),
   reauthenticate 403, rate_limited 429 with Retry-After,
   email_unavailable 503. Anything else is a server problem, shown with
   its request ID.

   The session itself is the cookie, which the page never reads. Nothing
   here keeps a session, a code or a password in localStorage; the one
   thing kept between pages is the pending code request (its ID, the
   address and the clock), in this tab's sessionStorage only.

   Switched on per build, once the API answers on the same origin:
     VITE_AUTH_API=on        sign-in, register, verification, sign-out
     VITE_GOOGLE_AUTH=on     the Google button (proposed route, below)
   Without them (the static Pages preview) nothing is sent anywhere and the
   pages say so; see services/session.ts for what the preview does instead.

   Google (proposed to Codex, web/docs/auth-handoff.md; not on the backend
   branch yet): the button leaves for
     GET /api/v1/auth/google/start?intent=signin|register&next=/path
         (&acceptTerms=true when registering)
   and the server sends the browser back to `next` signed in, or to
   /login (or /register) ?google=cancelled|unavailable|conflict|failed.
   ============================================================ */
import type { Role, Session } from '@/types';

export const AUTH_API = import.meta.env.VITE_AUTH_API === 'on';
export const GOOGLE_AUTH = AUTH_API && import.meta.env.VITE_GOOGLE_AUTH === 'on';

const BASE = '/api/v1';
/* a request that has not answered in this long is treated as lost */
const TIMEOUT_MS = 20000;

/** The code's length and the wrong guesses one code survives (contract). */
export const CODE_LENGTH = 8;
export const CODE_TRIES = 5;
/** How long the page waits before offering to send another code. */
export const RESEND_AFTER_MS = 60000;

export type AuthProblemKind =
  | 'invalid'      // 400 invalid_input
  | 'code'         // 401 invalid_code
  | 'signed-out'   // 401 sign_in_required
  | 'no-account'   // 403 registration_required_or_disabled
  | 'reauth'       // 403 reauthenticate
  | 'rate'         // 429 rate_limited
  | 'email'        // 503 email_unavailable
  | 'offline'      // the browser says it is offline
  | 'unavailable'  // nothing answered as the API would (static host, timeout)
  | 'server';      // 5xx and anything unexpected

export interface AuthProblem {
  kind: AuthProblemKind;
  /** seconds, from Retry-After */
  retryAfter?: number;
  requestId?: string;
}

export type AuthResult<T> = { ok: true; data: T } | { ok: false; problem: AuthProblem };

const fail = (kind: AuthProblemKind, extra: Omit<AuthProblem, 'kind'> = {}): { ok: false; problem: AuthProblem } =>
  ({ ok: false, problem: { kind, ...extra } });

const offline = () => typeof navigator !== 'undefined' && navigator.onLine === false;

function problemFor(status: number, code: string | undefined, requestId: string | undefined, retryAfter: number): AuthProblem {
  if (status === 400) return { kind: 'invalid', requestId };
  if (status === 401) return { kind: code === 'invalid_code' ? 'code' : 'signed-out', requestId };
  if (status === 403 && code === 'registration_required_or_disabled') return { kind: 'no-account', requestId };
  if (status === 403 && code === 'reauthenticate') return { kind: 'reauth', requestId };
  if (status === 429) return { kind: 'rate', retryAfter, requestId };
  if (status === 503 && code === 'email_unavailable') return { kind: 'email', requestId };
  if (status === 503) return { kind: 'unavailable', requestId };
  return { kind: 'server', requestId };
}

/** One call to the API, as the contract's request() helper describes it. */
async function call<T>(path: string, method: 'GET' | 'POST' | 'DELETE', body?: unknown): Promise<AuthResult<T>> {
  if (offline()) return fail('offline');
  const abort = new AbortController();
  const timer = window.setTimeout(() => abort.abort(), TIMEOUT_MS);
  let r: Response;
  try {
    r = await fetch(BASE + path, {
      method,
      credentials: 'same-origin',
      cache: 'no-store',
      headers: body === undefined
        ? { Accept: 'application/json' }
        : { Accept: 'application/json', 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: abort.signal,
    });
  } catch {
    return fail(offline() ? 'offline' : 'unavailable');
  } finally {
    window.clearTimeout(timer);
  }

  if (r.status === 204) return { ok: true, data: undefined as T };
  const isJson = (r.headers.get('content-type') ?? '').includes('application/json');
  let payload: unknown = null;
  if (isJson) {
    try { payload = await r.json(); } catch { payload = null; }
  }
  if (r.ok) return payload !== null ? { ok: true, data: payload as T } : fail('unavailable');

  const error = (payload as { error?: { code?: unknown; requestId?: unknown } } | null)?.error;
  const code = typeof error?.code === 'string' ? error.code : undefined;
  const requestId = typeof error?.requestId === 'string' ? error.requestId : undefined;
  /* a page that is not the API (the static host's own 404 or 405) */
  if (!code) return fail(r.status >= 500 && r.status !== 503 ? 'server' : 'unavailable', { requestId });
  const after = Number(r.headers.get('Retry-After'));
  return { ok: false, problem: problemFor(r.status, code, requestId, Number.isFinite(after) && after > 0 ? after : 60) };
}

const ROLES: Role[] = ['guest', 'student', 'admin'];

/** Only a well-formed session from the server counts as one. */
function asSession(value: unknown): Session | null {
  const v = value as Partial<Session> | null;
  if (!v || typeof v !== 'object') return null;
  if (typeof v.email !== 'string' || typeof v.name !== 'string' || typeof v.at !== 'number') return null;
  if (v.verified !== true || !ROLES.includes(v.role as Role)) return null;
  return { email: v.email, name: v.name, role: v.role as Role, verified: true, at: v.at };
}

async function sessionCall(path: string, body: unknown): Promise<AuthResult<Session>> {
  const r = await call<unknown>(path, 'POST', body);
  if (!r.ok) return r;
  const s = asSession(r.data);
  return s ? { ok: true, data: s } : fail('server');
}

export interface CodeRequest { challengeId: string; expiresIn: number }

export interface VerifyInput {
  challengeId: string;
  code: string;
  /** registering: the learner's name and their acceptance of the terms */
  name?: string;
  acceptTerms?: true;
}

export const authApi = {
  async requestCode(email: string): Promise<AuthResult<CodeRequest>> {
    const r = await call<Partial<CodeRequest>>('/auth/request', 'POST', { email });
    if (!r.ok) return r;
    const { challengeId, expiresIn } = r.data ?? {};
    if (typeof challengeId !== 'string' || typeof expiresIn !== 'number') return fail('server');
    return { ok: true, data: { challengeId, expiresIn } };
  },
  verifyCode(input: VerifyInput): Promise<AuthResult<Session>> {
    return sessionCall('/auth/verify', input);
  },
  async current(): Promise<AuthResult<Session>> {
    const r = await call<unknown>('/auth/session', 'GET');
    if (!r.ok) return r;
    const s = asSession(r.data);
    return s ? { ok: true, data: s } : fail('server');
  },
  logout(): Promise<AuthResult<void>> {
    return call<void>('/auth/logout', 'POST', {});
  },
  deleteAccount(): Promise<AuthResult<void>> {
    return call<void>('/account', 'DELETE', { confirm: 'DELETE' });
  },
};

/**
 * Ask for a code. The static preview has no server: it sends nothing and
 * says so on the next page (preview: true); it never claims a code went out.
 */
export async function sendCode(email: string): Promise<AuthResult<CodeRequest> & { preview?: boolean }> {
  if (!AUTH_API) return { ok: true, data: { challengeId: 'preview', expiresIn: 600 }, preview: true };
  return authApi.requestCode(email);
}

/** Where the Google button sends the browser (proposed route, see top). */
export function googleStartUrl(intent: 'signin' | 'register', next: string): string {
  const q = new URLSearchParams({ intent, next });
  if (intent === 'register') q.set('acceptTerms', 'true');
  return `${BASE}/auth/google/start?${q.toString()}`;
}

/* ---------- the pending code request, for this tab only ---------- */

export interface Challenge {
  id: string;
  /** the address as the learner typed it, trimmed */
  email: string;
  mode: 'signin' | 'register';
  /** registering only */
  name?: string;
  sentAt: number;
  expiresAt: number;
  /** wrong guesses so far, against CODE_TRIES */
  tries: number;
  /** a 403 spent the code */
  spent?: boolean;
  next: string;
  /** the static preview: nothing was sent */
  preview?: boolean;
}

const CHALLENGE_KEY = 'demlx.auth.pending.v1';

export const challenge = {
  get(): Challenge | null {
    try {
      const raw = window.sessionStorage.getItem(CHALLENGE_KEY);
      if (!raw) return null;
      const c = JSON.parse(raw) as Challenge;
      return typeof c.id === 'string' && typeof c.email === 'string' && typeof c.expiresAt === 'number' ? c : null;
    } catch { return null; }
  },
  set(c: Challenge): void {
    try { window.sessionStorage.setItem(CHALLENGE_KEY, JSON.stringify(c)); } catch { /* storage blocked */ }
  },
  clear(): void {
    try { window.sessionStorage.removeItem(CHALLENGE_KEY); } catch { /* nothing to clear */ }
  },
};

/* ---------- small helpers the pages share ---------- */

const AUTH_PATHS = ['/login', '/register', '/verify-email', '/sign-in-help'];

/** Where to land after signing in: back where they were headed, or Path. */
export function safeNext(raw: string | null): string {
  if (!raw || !raw.startsWith('/') || raw.startsWith('//') || raw.includes('\\')) return '/path';
  if (AUTH_PATHS.some(p => raw === p || raw.startsWith(`${p}?`) || raw.startsWith(`${p}/`))) return '/path';
  return raw;
}

/** "s•••@example.com": enough to recognise, not enough to read out. */
export function maskEmail(email: string): string {
  const at = email.lastIndexOf('@');
  if (at < 1) return email;
  const local = email.slice(0, at);
  const keep = local.length >= 5 ? 2 : 1;
  return `${local.slice(0, keep)}•••${email.slice(at)}`;
}

/** Contract's limit, and the same shape the email input asks for. */
export const isEmailAddress = (value: string): boolean =>
  value.trim().length <= 254 && /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(value.trim());

/** The server's name rule: 2-80 characters, no control characters or angle brackets. */
export const isLearnerName = (value: string): boolean => {
  const v = value.trim();
  return v.length >= 2 && v.length <= 80 && /^[^\p{Cc}\p{Cf}<>]+$/u.test(v);
};
