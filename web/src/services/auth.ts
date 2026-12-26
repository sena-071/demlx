/* ============================================================
   DEMLX — signing in with the DEMLX server
   Codex's contract (backend branch, api/docs/authentication.md, Part 02)
   is passwordless today: an eight-digit code goes to the learner's inbox
   and buys a seven-day session cookie. All paths are same-origin, under
   /api/v1, sent with credentials: 'same-origin' and cache: 'no-store'.

     GET    /auth/methods   {email:boolean, google:boolean}  configured?
     POST   /auth/request   {email}                         sign in, register, resend
                            {email, purpose:"recover", turnstileToken}
            202 {challengeId, expiresIn:600}
     POST   /auth/verify    {challengeId, code}             sign in, recover
                            + {name, acceptTerms:true, turnstileToken} to register
            200 {email,name,role,verified:true,at} and an HttpOnly cookie
     POST   /auth/google/start {intent:"login"}
                            {intent:"register", acceptTerms:true, turnstileToken}
            200 {authorizationUrl} on accounts.google.com; the callback
            returns to /path, or to /login?google=cancelled|unavailable|
            conflict|failed
     GET    /auth/session   200 the session shape, or 401
     POST   /auth/logout    {}            204
     DELETE /account        {confirm:"DELETE"}  204, or 403 reauthenticate

   Errors are {error:{code,requestId}}, mapped to the kinds below. A 503
   keeps the draft and shows the request ID; a 429 waits Retry-After.

   Email and password (VITE_PASSWORD_AUTH): not on the backend yet. The
   routes in passwordApi are the ones proposed to Codex in
   docs/auth-handoff.md and are called only when that switch is on, after
   Codex has published and confirmed them. Until then a build with the API
   keeps the emailed code (AUTH_METHOD 'code'), and the static preview
   shows the password design but sends nothing (AUTH_METHOD 'password').

   The session itself is the cookie, which the page never reads. Nothing
   here keeps a session, a code or a password in storage; the one thing
   kept between pages is the pending code request (its ID, the address and
   the clock), in this tab's sessionStorage only.
   ============================================================ */
import type { Role, Session } from '@/types';

export const AUTH_API = import.meta.env.VITE_AUTH_API === 'on';
export const GOOGLE_AUTH = AUTH_API && import.meta.env.VITE_GOOGLE_AUTH === 'on';
export const PASSWORD_AUTH = AUTH_API && import.meta.env.VITE_PASSWORD_AUTH === 'on';
/** Which sign-in the pages offer: the server's emailed code while email
    and password is not published, the password design otherwise (in the
    static preview that design sends nothing and says so). */
export const AUTH_METHOD: 'password' | 'code' = AUTH_API && !PASSWORD_AUTH ? 'code' : 'password';

/** The password rule the pages explain and check (proposed to Codex with
    the endpoints; the server's own check is the one that counts). */
export const PASSWORD_MIN = 10;
export const PASSWORD_MAX = 128;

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
  | 'turnstile'    // 400 turnstile_required, turnstile_failed, turnstile_expired
  | 'code'         // 401 invalid_code
  | 'credentials'  // 401 invalid_credentials (proposed: email + password)
  | 'unverified'   // 403 email_unverified (proposed)
  | 'link'         // 400 invalid_token, 410 expired_token (proposed: reset link)
  | 'google-only'  // 403 google_sign_in_required
  | 'signed-out'   // 401 sign_in_required
  | 'no-account'   // 403 registration_required_or_disabled
  | 'reauth'       // 403 reauthenticate
  | 'rate'         // 429 rate_limited
  | 'email'        // 503 email_unavailable
  | 'offline'      // the browser says it is offline
  | 'unavailable'  // nothing answered as the API would (static host, timeout)
  | 'server'       // 5xx and anything unexpected
  | 'preview';     // the static preview: nothing was sent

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
  if (code && code.startsWith('turnstile_')) return { kind: 'turnstile', requestId };
  if (code === 'invalid_token' || code === 'expired_token') return { kind: 'link', requestId };
  if (status === 400) return { kind: 'invalid', requestId };
  if (status === 401 && code === 'invalid_credentials') return { kind: 'credentials', requestId };
  if (status === 401) return { kind: code === 'invalid_code' ? 'code' : 'signed-out', requestId };
  if (status === 403 && code === 'registration_required_or_disabled') return { kind: 'no-account', requestId };
  if (status === 403 && code === 'reauthenticate') return { kind: 'reauth', requestId };
  if (status === 403 && code === 'google_sign_in_required') return { kind: 'google-only', requestId };
  if (status === 403 && code === 'email_unverified') return { kind: 'unverified', requestId };
  if (status === 410) return { kind: 'link', requestId };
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
  /** registering by code: the learner's name, their acceptance of the
      terms and a fresh Turnstile token (action "register") */
  name?: string;
  acceptTerms?: true;
  turnstileToken?: string;
}

export type GoogleIntent =
  | { intent: 'login' }
  | { intent: 'register'; acceptTerms: true; turnstileToken: string };

export interface AuthMethods { email: boolean; google: boolean }

export const authApi = {
  async requestCode(email: string, recover?: { turnstileToken: string }): Promise<AuthResult<CodeRequest>> {
    const body = recover ? { email, purpose: 'recover', turnstileToken: recover.turnstileToken } : { email };
    const r = await call<Partial<CodeRequest>>('/auth/request', 'POST', body);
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
  async methods(): Promise<AuthResult<AuthMethods>> {
    const r = await call<Partial<AuthMethods>>('/auth/methods', 'GET');
    if (!r.ok) return r;
    return { ok: true, data: { email: r.data?.email === true, google: r.data?.google === true } };
  },
  /** Google: the server answers with the provider's address, and only an
      address on accounts.google.com is followed. */
  async googleStart(input: GoogleIntent): Promise<AuthResult<string>> {
    const r = await call<{ authorizationUrl?: unknown }>('/auth/google/start', 'POST', input);
    if (!r.ok) return r;
    try {
      const url = new URL(String(r.data?.authorizationUrl ?? ''));
      if (url.origin !== 'https://accounts.google.com') return fail('server');
      return { ok: true, data: url.href };
    } catch { return fail('server'); }
  },
};

/* ---------- email and password: proposed, behind VITE_PASSWORD_AUTH ----------
   Proposed to Codex (docs/auth-handoff.md), not on the backend branch:
     POST /auth/password/login     {email, password}                    200 Session
     POST /auth/password/register  {name, email, password, acceptTerms:true, turnstileToken}
                                   202 {challengeId, expiresIn}: the address is
                                   proven with the existing /auth/verify
     POST /auth/password/forgot    {email, turnstileToken}              202, always
     POST /auth/password/reset     {token, password}                    204
   The page never stores a password; it goes in the request body and
   nowhere else. */
export interface PasswordRegister {
  name: string; email: string; password: string; acceptTerms: true; turnstileToken: string;
}

const PREVIEW: { ok: false; problem: AuthProblem } = { ok: false, problem: { kind: 'preview' } };

export const passwordApi = {
  login(email: string, password: string): Promise<AuthResult<Session>> {
    if (!PASSWORD_AUTH) return Promise.resolve(PREVIEW);
    return sessionCall('/auth/password/login', { email, password });
  },
  async register(input: PasswordRegister): Promise<AuthResult<CodeRequest>> {
    if (!PASSWORD_AUTH) return PREVIEW;
    const r = await call<Partial<CodeRequest>>('/auth/password/register', 'POST', input);
    if (!r.ok) return r;
    const { challengeId, expiresIn } = r.data ?? {};
    if (typeof challengeId !== 'string' || typeof expiresIn !== 'number') return fail('server');
    return { ok: true, data: { challengeId, expiresIn } };
  },
  forgot(email: string, turnstileToken: string): Promise<AuthResult<void>> {
    if (!PASSWORD_AUTH) return Promise.resolve(PREVIEW);
    return call<void>('/auth/password/forgot', 'POST', { email, turnstileToken }).then(r => (r.ok ? { ok: true, data: undefined } : r));
  },
  reset(token: string, password: string): Promise<AuthResult<void>> {
    if (!PASSWORD_AUTH) return Promise.resolve(PREVIEW);
    return call<void>('/auth/password/reset', 'POST', { token, password }).then(r => (r.ok ? { ok: true, data: undefined } : r));
  },
};

/** Is Google sign-in on? The build has to allow it, and the server has to
    say it is configured (GET /auth/methods), asked once per page load. */
let googleMethod: Promise<boolean> | null = null;
export function googleAvailable(): Promise<boolean> {
  if (!GOOGLE_AUTH) return Promise.resolve(false);
  googleMethod ??= authApi.methods().then(r => r.ok && r.data.google, () => false);
  return googleMethod;
}

/** The password rule, as the pages check it while the learner types. */
export function passwordRules(password: string, email = ''): { length: boolean; notEmail: boolean } {
  const p = password;
  const local = email.trim().toLowerCase();
  return {
    length: p.length >= PASSWORD_MIN && p.length <= PASSWORD_MAX,
    notEmail: p.length > 0 && (local === '' || p.trim().toLowerCase() !== local),
  };
}

/**
 * Ask for a code. The static preview has no server: it sends nothing and
 * says so on the next page (preview: true); it never claims a code went out.
 */
export async function sendCode(email: string): Promise<AuthResult<CodeRequest> & { preview?: boolean }> {
  if (!AUTH_API) return { ok: true, data: { challengeId: 'preview', expiresIn: 600 }, preview: true };
  return authApi.requestCode(email);
}

/* ---------- the pending code request, for this tab only ---------- */

export interface Challenge {
  id: string;
  /** the address as the learner typed it, trimmed */
  email: string;
  mode: 'signin' | 'register' | 'recover';
  /** registered with a password: the code only proves the address */
  password?: boolean;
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

const AUTH_PATHS = ['/login', '/register', '/verify-email', '/sign-in-help', '/forgot-password', '/reset-password'];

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
