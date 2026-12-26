import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { useTheme } from '@/app/ThemeProvider';
import { useLocale } from '@/hooks/useLocale';
import { useConsent } from '@/services/consent';
import { isSetupError, loadTurnstile, TURNSTILE_SITE_KEY, turnstileLanguage } from '@/services/turnstile';

/* what the check is doing: switched off in Cookie Settings, loading,
   drawn, passed, expired, retrying by itself, the script blocked, a key or
   address Cloudflare will not serve, or a browser it cannot run in */
export type CheckState = 'off' | 'loading' | 'shown' | 'passed' | 'expired' | 'retrying' | 'failed' | 'setup' | 'unsupported';

/**
 * Cloudflare Turnstile for the sign-in pages: its own widget, drawn into
 * `slot` with the given action ("register", "email_code", ...), in the
 * site's theme and language. The token it hands back is good for one
 * check, so the page calls reset() after every attempt, as the backend
 * contract asks. The same behaviour as the contact form's check
 * (features/home/ContactSection.tsx), shared here for the account pages.
 */
export function useTurnstile(action: string, active = true) {
  const lang = useLocale();
  const { theme } = useTheme();
  const on = useConsent().turnstile;
  const slot = useRef<HTMLDivElement>(null);
  const widget = useRef<string | null>(null);
  const [state, setState] = useState<CheckState>(on ? 'loading' : 'off');
  const [token, setToken] = useState('');
  const [attempt, setAttempt] = useState(0);
  const [compact, setCompact] = useState(false);

  /* the normal widget is 300px wide: a narrower column gets the compact
     one, measured before paint so its space is held from the start */
  useLayoutEffect(() => {
    if (!on || !active) return;
    let frame = 0;
    const measure = () => {
      const w = slot.current?.clientWidth ?? 300;
      setCompact(w > 0 && w < 300);
    };
    measure();
    const onResize = () => { cancelAnimationFrame(frame); frame = requestAnimationFrame(measure); };
    window.addEventListener('resize', onResize);
    return () => { cancelAnimationFrame(frame); window.removeEventListener('resize', onResize); };
  }, [on, active]);

  useEffect(() => {
    if (!on) { setState('off'); setToken(''); return; }
    if (!active) return;
    let live = true;
    setState('loading');
    setToken('');
    loadTurnstile().then(ts => {
      const host = slot.current;
      if (!live || !host) return;
      host.replaceChildren();
      const target = document.createElement('div');
      host.appendChild(target);
      const id = ts.render(target, {
        sitekey: TURNSTILE_SITE_KEY,
        action,
        theme: theme === 'light' ? 'light' : 'dark',
        language: turnstileLanguage(lang),
        size: compact ? 'compact' : 'normal',
        appearance: 'always',
        'refresh-expired': 'auto',
        'response-field': false,
        callback: (value: string) => { if (live) { setToken(value); setState('passed'); } },
        'expired-callback': () => { if (live) { setToken(''); setState('expired'); } },
        'timeout-callback': () => { if (live) { setToken(''); setState('expired'); } },
        'unsupported-callback': () => { if (live) { setToken(''); setState('unsupported'); } },
        'error-callback': (code: string) => {
          if (!live) return true;
          setToken('');
          if (isSetupError(String(code))) { setState('setup'); return true; }
          setState('retrying');
          return false;
        },
      });
      widget.current = id ?? null;
      setState(cur => (cur === 'loading' ? 'shown' : cur));
    }).catch(() => { if (live) setState('failed'); });
    return () => {
      live = false;
      const id = widget.current;
      widget.current = null;
      if (id && window.turnstile) {
        try { window.turnstile.remove(id); } catch { /* already gone */ }
      }
      slot.current?.replaceChildren();
    };
  }, [on, active, action, theme, lang, compact, attempt]);

  /** A token is spent by any attempt: ask Cloudflare for a fresh one. */
  const reset = useCallback(() => {
    setToken('');
    const id = widget.current;
    if (id && window.turnstile) {
      try { window.turnstile.reset(id); setState('shown'); return; } catch { /* draw it again */ }
    }
    setAttempt(a => a + 1);
  }, []);
  const retry = useCallback(() => setAttempt(a => a + 1), []);

  return { slot, state, token, compact, reset, retry, consent: on };
}
