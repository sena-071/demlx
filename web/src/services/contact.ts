/* ============================================================
   DEMLX — the contact form's connection to the server
   Proposed contract (handed to Codex; the backend has no contact route
   yet). Same origin and conventions as api/docs/contract.md:

     POST /api/v1/contact
     body  {name, email, message, captcha}   JSON, no other fields
           name 2-80, email up to 254, message 10-2000 characters;
           captcha is the Google reCAPTCHA v2 response token
     202   {status:"accepted"}   the server verified the token and took
                                 the message for delivery
     4xx/5xx {error:{code,requestId}}  codes the form understands:
           invalid_input 400, captcha_failed 400, captcha_expired 400,
           payload_too_large 413, rate_limited 429 (+ Retry-After),
           contact_unavailable 503, anything else 5xx

   The form is switched on only when the build says it may be:
     VITE_CONTACT_FORM=on          the route exists on this origin
     VITE_RECAPTCHA_SITE_KEY=...   the public site key (never the secret)
   Without both, the form is shown but cannot send. Nothing typed into it
   is stored anywhere, and it never pretends a message went out.
   ============================================================ */

export const CONTACT_LIMITS = { name: [2, 80], email: [3, 254], message: [10, 2000] } as const;

const env = import.meta.env;
export const RECAPTCHA_SITE_KEY = (env.VITE_RECAPTCHA_SITE_KEY ?? '').trim();
export const CONTACT_ENABLED = env.VITE_CONTACT_FORM === 'on' && RECAPTCHA_SITE_KEY !== '';
const ENDPOINT = '/api/v1/contact';
/* a request that has not answered in this long is treated as lost */
const TIMEOUT_MS = 20000;

export interface ContactMessage { name: string; email: string; message: string }

export type ContactResult =
  | { ok: true }
  | { ok: false; kind: 'invalid' | 'captcha' | 'captcha-expired' | 'too-large' | 'unavailable' | 'offline' | 'server'; requestId?: string }
  | { ok: false; kind: 'rate'; retryAfter: number };

export async function sendContact(msg: ContactMessage, captcha: string): Promise<ContactResult> {
  if (typeof navigator !== 'undefined' && navigator.onLine === false) return { ok: false, kind: 'offline' };
  const abort = new AbortController();
  const timer = window.setTimeout(() => abort.abort(), TIMEOUT_MS);
  let r: Response;
  try {
    r = await fetch(ENDPOINT, {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: msg.name.trim(), email: msg.email.trim(), message: msg.message.trim(), captcha }),
      signal: abort.signal,
    });
  } catch {
    return { ok: false, kind: 'offline' };
  } finally {
    window.clearTimeout(timer);
  }
  // only the server saying so counts as sent
  if (r.status === 202 || r.status === 200 || r.status === 201 || r.status === 204) return { ok: true };

  let code = '';
  let requestId: string | undefined;
  try {
    const body = await r.json() as { error?: { code?: string; requestId?: string } };
    code = body.error?.code ?? '';
    requestId = body.error?.requestId;
  } catch { /* not JSON: judged by the status alone */ }

  if (r.status === 429) {
    const after = Number(r.headers.get('Retry-After'));
    return { ok: false, kind: 'rate', retryAfter: Number.isFinite(after) && after > 0 ? Math.min(after, 3600) : 60 };
  }
  if (code === 'captcha_expired') return { ok: false, kind: 'captcha-expired', requestId };
  if (code === 'captcha_failed' || code === 'captcha_invalid') return { ok: false, kind: 'captcha', requestId };
  if (r.status === 413) return { ok: false, kind: 'too-large', requestId };
  if (r.status === 400 || r.status === 415 || r.status === 422) return { ok: false, kind: 'invalid', requestId };
  if (r.status === 503 || r.status === 404) return { ok: false, kind: 'unavailable', requestId };
  return { ok: false, kind: 'server', requestId };
}
