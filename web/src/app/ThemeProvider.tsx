import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { flushSync } from 'react-dom';
import type { ReactNode } from 'react';
import { safeStorage } from '@/lib/store';
import type { Theme } from '@/types';

const KEY = 'demlx.theme';

/** Where the reveal should start from, in viewport pixels. */
export interface Origin { x: number; y: number }

interface ThemeContextValue {
  theme: Theme;
  setTheme: (theme: Theme, from?: Origin) => void;
  toggle: (from?: Origin) => void;
}

const ThemeContext = createContext<ThemeContextValue | null>(null);

function initialTheme(): Theme {
  const stored = safeStorage.get(KEY);
  if (stored === 'light' || stored === 'dark') return stored;
  return (document.documentElement.dataset.theme as Theme) ?? 'dark';
}

export function ThemeProvider({ children }: { children: ReactNode }) {
  const [theme, setThemeState] = useState<Theme>(initialTheme);

  useEffect(() => {
    const root = document.documentElement;
    root.dataset.theme = theme;
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', theme === 'light' ? '#F6F6F7' : '#0A0A0B');
    // the canvas hero repaints its palette when this fires
    document.dispatchEvent(new CustomEvent('demlx:theme', { detail: theme }));
  }, [theme]);

  /**
   * Swap the theme, revealing the new one as a circle growing out of
   * whatever was clicked. The browser paints both themes as snapshots and
   * we clip the new one open over the old, so the whole page turns at once
   * instead of each colour transitioning on its own.
   *
   * Falls straight through to a plain swap where the View Transitions API
   * is missing, where the caller gave no origin, or where the reader has
   * asked for reduced motion.
   */
  const setTheme = useCallback((next: Theme, from?: Origin) => {
    safeStorage.set(KEY, next);

    const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const start = document.startViewTransition?.bind(document);
    if (!start || !from || reduced) {
      setThemeState(next);
      return;
    }

    const root = document.documentElement;
    root.classList.add('theme-vt');
    const transition = start(() => { flushSync(() => setThemeState(next)); });
    transition.finished.finally(() => root.classList.remove('theme-vt'));

    transition.ready.then(() => {
      /* far enough to clear the furthest corner from the click */
      const reach = Math.hypot(
        Math.max(from.x, window.innerWidth - from.x),
        Math.max(from.y, window.innerHeight - from.y),
      );
      document.documentElement.animate(
        {
          clipPath: [
            `circle(0px at ${from.x}px ${from.y}px)`,
            `circle(${reach}px at ${from.x}px ${from.y}px)`,
          ],
        },
        {
          duration: 540,
          easing: 'cubic-bezier(.33,0,.2,1)',
          pseudoElement: '::view-transition-new(root)',
        },
      );
    }).catch(() => { /* a transition can be skipped; the theme still changed */ });
  }, []);

  const value = useMemo<ThemeContextValue>(() => ({
    theme,
    setTheme,
    toggle: (from?: Origin) => setTheme(theme === 'light' ? 'dark' : 'light', from),
  }), [theme, setTheme]);

  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>;
}

export function useTheme(): ThemeContextValue {
  const ctx = useContext(ThemeContext);
  if (!ctx) throw new Error('useTheme must be used inside ThemeProvider');
  return ctx;
}
