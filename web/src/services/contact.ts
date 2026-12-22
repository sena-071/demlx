/* ============================================================
   DEMLX — the contact form's connection to the server
   Proposed contract (handed to Codex: the backend branch has no contact
   route yet). Same origin and conventions as api/docs/contract.md:

     POST /api/v1/contact
     body  {name, email, message, turnstileToken}   JSON, no other fields
           name 2-80, email up to 254, message 10-2000 characters;
           turnstileToken is the Cloudflare Turnstile response (action
           "contact"), which the server verifies with siteverify and its
           secret key before accepting anything
     202   {status:"accepted"}   the token was verified and the message
                                 taken for delivery
     4xx/5xx {error:{code,requestId}}  codes the form understands:
           invalid_input 400, turnstile_failed 400, turnstile_expired 400
           (siteverify timeout-or-duplicate), payload_too_large 413,
           rate_limited 429 (+ Retry-After), contact_unavailable 503,
           anything else 5xx

   Sending is switched on only when the build says the route exists:
     VITE_CONTACT_FORM=on
   Without it the form still works as a form (type, check, validate) but
   says plainly that sending is not connected, and never posts. Nothing
   typed into it is stored anywhere, and it never pretends a message went
   out: only the server's 2xx counts as sent.
   ============================================================ */

export const CONTACT_LIMITS = { name: [2, 80], email: [3, 254], message: [10, 2000] } as const;

export const CONTACT_SENDING = import.meta.env.VITE_CONTACT_FORM === 'on';
const ENDPOINT = '/api/v1/contact';
/* a request that has not answered in this long is treated as lost */
const TIMEOUT_MS = 20000;

export interface ContactMessage { name: string; email: string; message: string }

export type ContactProblem = 'invalid' | 'check' | 'check-expired' | 'too-large' | 'unavailable' | 'offline' | 'server';

export type ContactResult =
  | { ok: true }
  | { ok: false; kind: ContactProblem; requestId?: string }
  | { ok: false; kind: 'rate'; retryAfter: number };

export async function sendContact(msg: ContactMessage, turnstileToken: string): Promise<ContactResult> {
  if (typeof navigator !== 'undefined' && navigator.onLine === false) return { ok: false, kind: 'offline' };
  const abort = new AbortController();
  const timer = window.setTimeout(() => abort.abort(), TIMEOUT_MS);
  let r: Response;
  try {
    r = await fetch(ENDPOINT, {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({
        name: msg.name.trim(),
        email: msg.email.trim(),
        message: msg.message.trim(),
        turnstileToken,
      }),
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
  if (code === 'turnstile_expired' || code === 'captcha_expired') return { ok: false, kind: 'check-expired', requestId };
  if (code === 'turnstile_failed' || code === 'turnstile_invalid' || code === 'captcha_failed') return { ok: false, kind: 'check', requestId };
  if (r.status === 413) return { ok: false, kind: 'too-large', requestId };
  if (r.status === 400 || r.status === 415 || r.status === 422) return { ok: false, kind: 'invalid', requestId };
  // no such route on this host (404, 405), or the service switched off
  if (r.status === 503 || r.status === 404 || r.status === 405 || r.status === 501) return { ok: false, kind: 'unavailable', requestId };
  return { ok: false, kind: 'server', requestId };
}
