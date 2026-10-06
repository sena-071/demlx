/* ============================================================
   DEMLX — the notices a new learner starts with
   PHASE NOTE: seeded locally so the bell has something real to show
   before the server exists. `{name}` is filled with the learner's
   username at render, never stored, so renaming the account renames
   every notice with it.
   ============================================================ */

import type { Notice } from '@/types';

const MINUTE = 60_000;
const HOUR = 60 * MINUTE;
const DAY = 24 * HOUR;

/** Built at read time so the timestamps are always relative to today. */
export function seedNotices(): Notice[] {
  const now = Date.now();
  const ago = (ms: number) => new Date(now - ms).toISOString();

  return [
    {
      id: 'n-welcome',
      kind: 'account',
      title: 'Welcome to DEMLX, {name}',
      body: 'Your account is ready and the whole path is open. Start at the top and work down.',
      at: ago(12 * MINUTE),
      to: '/path',
      read: false,
    },
    {
      id: 'n-verify',
      kind: 'account',
      title: 'Confirm your email address',
      body: '{name}, your account is not verified yet. Confirming it keeps your progress recoverable.',
      at: ago(3 * HOUR),
      to: '/profile#account',
      read: false,
    },
    {
      id: 'n-arabic',
      kind: 'release',
      title: 'Arabic translation in progress',
      body: 'Lessons stay in English for now. The Arabic version is being prepared, and videos in our local language come after it.',
      at: ago(2 * DAY),
      read: false,
    },
    {
      id: 'n-community',
      kind: 'release',
      title: 'Community groups open with the next release',
      body: 'The Discord and WhatsApp invites go live soon. The overview page tells you the moment they do.',
      at: ago(5 * DAY),
      to: '/overview',
      read: true,
    },
    {
      id: 'n-events',
      kind: 'event',
      title: 'Nothing scheduled yet',
      body: 'No events on the calendar for now, {name}. You will hear about the first one here.',
      at: ago(9 * DAY),
      to: '/events',
      read: true,
    },
  ];
}

/** Puts the learner's username into a line of notice copy. */
export const fillName = (text: string, name: string): string =>
  text.replace(/\{name\}/g, name);
