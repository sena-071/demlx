/* ============================================================
   DEMLX — language
   The public site reads in English, French or Arabic. The choice is the
   learner's and it is remembered, like the theme.

   Arabic is written right to left, so picking it flips `dir` on the
   document as well as `lang`. That is the whole mechanism: the stylesheet
   keys off [dir="rtl"] rather than every component knowing about it.
   ============================================================ */
import { createStore, safeStorage } from '@/lib/store';

export const LOCALES = ['en', 'fr', 'ar'] as const;

export type Locale = (typeof LOCALES)[number];

/** What each option calls itself, in its own language. */
export const LOCALE_NAMES: Record<Locale, string> = {
  en: 'English',
  fr: 'Français',
  ar: 'العربية',
};

/** The short face used in the switcher. */
export const LOCALE_SHORT: Record<Locale, string> = { en: 'EN', fr: 'FR', ar: 'ع' };

const RTL: Locale[] = ['ar'];

export const isRtl = (locale: Locale): boolean => RTL.includes(locale);

const KEY = 'demlx.locale.v1';

function read(): Locale {
  const saved = safeStorage.get(KEY);
  if (saved && (LOCALES as readonly string[]).includes(saved)) return saved as Locale;
  /* fall back to what the browser asks for, when it asks for one we have */
  try {
    const want = (navigator.language || '').slice(0, 2).toLowerCase();
    if ((LOCALES as readonly string[]).includes(want)) return want as Locale;
  } catch { /* no navigator */ }
  return 'en';
}

const store = createStore<Locale>(read());

export const localeStore = { subscribe: store.subscribe, get: store.get };

/** Put the choice on <html> so CSS and screen readers both pick it up. */
export function applyLocale(locale: Locale): void {
  try {
    const root = document.documentElement;
    root.lang = locale;
    root.dir = isRtl(locale) ? 'rtl' : 'ltr';
  } catch { /* no document */ }
}

export const locale = {
  get: store.get,

  set(next: Locale): void {
    if (!(LOCALES as readonly string[]).includes(next)) return;
    safeStorage.set(KEY, next);
    applyLocale(next);
    store.set(next);
  },
};
