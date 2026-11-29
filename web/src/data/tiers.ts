/* ============================================================
   DEMLX — what each rank means
   The thresholds live in services/progress; this is the copy and the
   glyph that go with them, so the ranks read as something to reach for
   rather than a number.
   ============================================================ */

import type { IconName } from '@/data/icons';

export interface TierMeta {
  icon: IconName;
  /** one line, addressed to the learner who just got here */
  note: string;
}

export const TIER_META: Record<string, TierMeta> = {
  novice: {
    icon: 'rank-novice',
    note: 'You opened the first lesson. Most people never do.',
  },
  apprentice: {
    icon: 'rank-apprentice',
    note: 'Syntax is starting to stick. You read code without flinching.',
  },
  explorer: {
    icon: 'rank-explorer',
    note: 'You can follow code you did not write and work out what it does.',
  },
  builder: {
    icon: 'rank-builder',
    note: 'You finish things. Exercises turn into work that runs.',
  },
  engineer: {
    icon: 'rank-engineer',
    note: 'You design it first, then make it run without you watching.',
  },
  elite: {
    icon: 'rank-elite',
    note: 'The whole path is behind you. Data problems are just problems now.',
  },
};

export const FALLBACK_TIER: TierMeta = { icon: 'star', note: 'Keep going.' };
