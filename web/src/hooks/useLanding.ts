import { LANDING } from '@/data/landing';
import type { LandingCopy } from '@/data/landing';
import { useLocale } from './useLocale';

/** The public home page's copy in the chosen language. */
export const useLanding = (): LandingCopy => LANDING[useLocale()];
