/* ============================================================
   DEMLX — Cloudflare Turnstile, the human check on the contact form
   Cloudflare's own widget, loaded from Cloudflare (never copied, cached
   or proxied, as its documentation asks) and drawn explicitly into the
   form. The widget mode (Managed) and the hostnames it may run on are
   set on the key in the Cloudflare dashboard, not here.

   Only the public site key belongs in the browser. The secret key is the
   server's alone: the server verifies each token with Cloudflare
   (siteverify) before it accepts a message. A token is good for one
   check and for 300 seconds.
   ============================================================ */

export interface TurnstileOptions {
  sitekey: string;
  action?: string;
  theme?: 'auto' | 'light' | 'dark';
  language?: string;
  size?: 'normal' | 'flexible' | 'compact';
  appearance?: 'always' | 'execute' | 'interaction-only';
  retry?: 'auto' | 'never';
  'refresh-expired'?: 'auto' | 'manual' | 'never';
  'refresh-timeout'?: 'auto' | 'manual' | 'never';
  'response-field'?: boolean;
  callback?: (token: string) => void;
  'error-callback'?: (code: string) => boolean | void;
  'expired-callback'?: () => void;
  'timeout-callback'?: () => void;
  'unsupported-callback'?: () => void;
}

export interface TurnstileApi {
  render(container: HTMLElement | string, options: TurnstileOptions): string | undefined;
  reset(widgetId?: string): void;
  remove(widgetId?: string): void;
  getResponse(widgetId?: string): string | undefined;
}

declare global {
  interface Window {
    turnstile?: TurnstileApi;
    __demlxTurnstileReady?: () => void;
  }
}

/* the public site key: from the build when it sets one, otherwise the key
   the owner supplied for DEMLX (public by design; never the secret) */
export const TURNSTILE_SITE_KEY = (import.meta.env.VITE_TURNSTILE_SITE_KEY ?? '').trim() || '0x4AAAAAAG8OKsEZxMJ-0uyS';

const SRC = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=__demlxTurnstileReady';
/* a script that has not arrived in this long is treated as blocked */
const TIMEOUT_MS = 15000;

let loading: Promise<TurnstileApi> | null = null;

/** Loads Cloudflare's script once; later calls share it. Rejects if it
    cannot load (offline, blocked), and a later call tries again. */
export function loadTurnstile(): Promise<TurnstileApi> {
  if (window.turnstile) return Promise.resolve(window.turnstile);
  if (loading) return loading;
  loading = new Promise<TurnstileApi>((resolve, reject) => {
    const script = document.createElement('script');
    const fail = () => {
      window.clearTimeout(timer);
      script.remove();
      loading = null;
      reject(new Error('turnstile-unavailable'));
    };
    const timer = window.setTimeout(fail, TIMEOUT_MS);
    window.__demlxTurnstileReady = () => {
      window.clearTimeout(timer);
      if (window.turnstile) resolve(window.turnstile);
      else fail();
    };
    script.src = SRC;
    script.async = true;
    script.onerror = fail;
    document.head.appendChild(script);
  });
  return loading;
}

/* Turnstile's own codes for a key or an address it will not serve
   (invalid or disabled key, a hostname not added to the widget): retrying
   cannot help, only the site's owner can fix them in the dashboard. */
const SETUP_CODES = /^(1101\d\d|1102\d\d|400020|400021|400070)$/;
export const isSetupError = (code: string) => SETUP_CODES.test(code);

/* the widget's language follows the site's */
export const turnstileLanguage = (lang: string) => (lang === 'ar' ? 'ar' : lang === 'fr' ? 'fr' : 'en');
