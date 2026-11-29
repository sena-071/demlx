/* ============================================================
   DEMLX — the notices a new learner starts with
   PHASE NOTE: seeded locally so the bell has something real to show
   before the server exists. `{name}` is filled with the learner's
   username at render, never stored, so renaming the account renames
   every notice with it.

   Only the read/dismissed marks are persisted (see services), so the
   timestamps below are recomputed on every load and a notice never
   shows up a month stale.

   A notice earns its row by leading somewhere. `to` is where, `action`
   is the verb on the link, and `todo` marks the ones the learner still
   has to do something about.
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
      at: ago(14 * MINUTE),
      icon: 'path',
      to: '/path',
      action: 'Open the path',
      read: false,
    },
    {
      id: 'n-verify',
      kind: 'account',
      title: 'Confirm your email address',
      body: '{name}, your account is not verified yet. Confirming it keeps your progress recoverable.',
      at: ago(3 * HOUR),
      icon: 'mail',
      to: '/profile#account',
      action: 'Verify now',
      todo: true,
      read: false,
    },
    {
      id: 'n-setup',
      kind: 'account',
      title: 'Set your machine up before lesson one',
      body: 'The courses are hands-on: you run the code yourself. The guide installs Python and an editor, and you only ever do it once.',
      at: ago(20 * HOUR),
      icon: 'terminal',
      to: '/guide',
      action: 'Open the setup guide',
      todo: true,
      read: false,
    },
    {
      id: 'n-arabic',
      kind: 'release',
      title: 'Arabic translation in progress',
      body: 'The interface reads in Arabic now. Lesson content stays in English while the Arabic version is prepared, and videos in our local language come after it.',
      at: ago(2 * DAY),
      icon: 'globe',
      read: false,
    },
    {
      id: 'n-community',
      kind: 'release',
      title: 'Community groups open with the next release',
      body: 'The Discord and WhatsApp invites go live soon. The overview page tells you the moment they do.',
      at: ago(5 * DAY),
      icon: 'community',
      to: '/overview',
      action: 'See the overview',
      read: true,
    },
    {
      id: 'n-events',
      kind: 'event',
      title: 'The events calendar is still empty',
      body: 'Nothing is scheduled yet, {name}. The first session will be announced here and on the events page.',
      at: ago(9 * DAY),
      to: '/events',
      action: 'Open events',
      read: true,
    },
  ];
}

/** Puts the learner's username into a line of notice copy. */
export const fillName = (text: string, name: string): string =>
  text.replace(/\{name\}/g, name);
