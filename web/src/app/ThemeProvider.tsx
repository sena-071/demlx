import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import type { ReactNode } from 'react';
import { safeStorage } from '@/lib/store';
import type { Theme } from '@/types';

const KEY = 'demlx.theme';

interface ThemeContextValue {
  theme: Theme;
  setTheme: (theme: Theme) => void;
  toggle: () => void;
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

  const setTheme = useCallback((next: Theme) => {
    const root = document.documentElement;
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
      root.classList.add('theming');
      window.setTimeout(() => root.classList.remove('theming'), 420);
    }
    safeStorage.set(KEY, next);
    setThemeState(next);
  }, []);

  const value = useMemo<ThemeContextValue>(() => ({
    theme,
    setTheme,
    toggle: () => setTheme(theme === 'light' ? 'dark' : 'light'),
  }), [theme, setTheme]);

  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>;
}

export function useTheme(): ThemeContextValue {
  const ctx = useContext(ThemeContext);
  if (!ctx) throw new Error('useTheme must be used inside ThemeProvider');
  return ctx;
}
