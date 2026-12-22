/* ============================================================
   DEMLX — what the visitor has allowed (Cookie settings)
   The site keeps its own preferences in this browser (language, theme,
   and in this preview the demo session and progress); those are needed
   for it to work and are not optional. The one optional third party is
   Google reCAPTCHA on the contact form, which sets Google's own cookies:
   it is loaded only after the visitor allows it, here or at the form.

   There is no analytics and no advertising on DEMLX, so there is no
   switch for them. Add a category here only when something real needs it.
   ============================================================ */
import { useSyncExternalStore } from 'react';

export interface Consent {
  /** Google reCAPTCHA on the contact form */
  recaptcha: boolean;
  /** when the visitor last chose, in ms since epoch; 0 = never asked */
  at: number;
}

const KEY = 'demlx.consent.v1';
const NONE: Consent = { recaptcha: false, at: 0 };

function read(): Consent {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return NONE;
    const v = JSON.parse(raw) as Partial<Consent>;
    return { recaptcha: v.recaptcha === true, at: typeof v.at === 'number' ? v.at : 0 };
  } catch {
    return NONE;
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
  return useSyncExternalStore(consent.subscribe, consent.get, () => NONE);
}

/* the Cookie settings dialog lives in the footer; anything can open it */
const OPEN = 'demlx:cookie-settings';
export const openCookieSettings = () => window.dispatchEvent(new Event(OPEN));
export const onOpenCookieSettings = (fn: () => void) => {
  window.addEventListener(OPEN, fn);
  return () => window.removeEventListener(OPEN, fn);
};
