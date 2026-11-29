import { useSyncExternalStore } from 'react';
import { localeStore } from '@/services/locale';
import { HOME_COPY } from '@/data/locale';
import type { Locale } from '@/services/locale';
import type { HomeCopy } from '@/data/locale';

/** The chosen language. */
export function useLocale(): Locale {
  return useSyncExternalStore(localeStore.subscribe, localeStore.get, localeStore.get);
}

/** The home-page copy in that language. */
export function useCopy(): HomeCopy {
  return HOME_COPY[useLocale()];
}
