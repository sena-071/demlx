/* ============================================================
   DEMLX — what the visitor has chosen (Cookie Settings)
   The site keeps its own preferences in this browser (language, theme,
   and in this preview the demo session and progress); those are needed
   for it to work and are not optional. The one third party a visitor can
   switch off is Cloudflare Turnstile, the human check on the contact
   form: it is on unless they turn it off, loads only when the form is
   about to be seen, and without it the form cannot send.

   There is no analytics and no advertising on DEMLX, so there is no
   switch for them. Add a category here only when something real needs it.
   ============================================================ */
import { useSyncExternalStore } from 'react';

export interface Consent {
  /** Cloudflare Turnstile on the contact form */
  turnstile: boolean;
  /** when the visitor last chose, in ms since epoch; 0 = never asked */
  at: number;
}

const KEY = 'demlx.consent.v2';
const DEFAULTS: Consent = { turnstile: true, at: 0 };

// the reCAPTCHA choice of earlier previews no longer means anything
try { localStorage.removeItem('demlx.consent.v1'); } catch { /* storage off */ }

function read(): Consent {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return DEFAULTS;
    const v = JSON.parse(raw) as Partial<Consent>;
    return { turnstile: v.turnstile !== false, at: typeof v.at === 'number' ? v.at : 0 };
  } catch {
    return DEFAULTS;
  }
}

let current = read();
const listeners = new Set<() => void>();

export const consent = {
  get: () => current,
  set(next: Omit<Consent, 'at'>) {
    current = { ...next, at: Date.now() };
    try { localStorage.setItem(KEY, JSON.stringify(current)); } catch { /* private mode: this visit only */ }
    listeners.forEach(fn => fn());
  },
  subscribe(fn: () => void) {
    listeners.add(fn);
    return () => { listeners.delete(fn); };
  },
};

// another tab changed it
if (typeof window !== 'undefined') {
  window.addEventListener('storage', e => {
    if (e.key !== KEY) return;
    current = read();
    listeners.forEach(fn => fn());
  });
}

export function useConsent(): Consent {
  return useSyncExternalStore(consent.subscribe, consent.get, () => DEFAULTS);
}

/* the Cookie Settings panel lives in the footer; anything can open it */
const OPEN = 'demlx:cookie-settings';
export const openCookieSettings = () => window.dispatchEvent(new Event(OPEN));
export const onOpenCookieSettings = (fn: () => void) => {
  window.addEventListener(OPEN, fn);
  return () => window.removeEventListener(OPEN, fn);
};
