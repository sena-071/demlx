/* ============================================================
   DEMLX — a sample board

   PHASE NOTE: there is no leaderboard API yet, and one real learner on
   an empty podium shows nothing about how ranking works. These rows
   exist so the standings can be seen and judged before the server
   exists. They are NOT real people and the page says so plainly: every
   one of them carries `demo: true`, which renders a marker.

   [BACKEND] delete this file and the SAMPLE_BOARD import in
   services/leaderboard.ts the moment GET /api/leaderboard returns rows.
   ============================================================ */

import type { BoardEntry } from '@/types';

/** Levels follow the same XP ladder as a real profile (services/progress). */
const SAMPLE = [
  ['Aichetou M.', 4310, 'Elite', '2026-01-14'],
  ['Sidi Ould B.', 3685, 'Engineer', '2026-02-02'],
  ['Mariem T.', 2940, 'Engineer', '2026-01-28'],
  ['Yacoub D.', 2180, 'Builder', '2026-03-11'],
  ['Fatimetou S.', 1755, 'Builder', '2026-02-19'],
  ['Cheikh A.', 1290, 'Builder', '2026-04-06'],
  ['Zeinabou L.', 940, 'Explorer', '2026-03-24'],
  ['Mohamed V.', 720, 'Explorer', '2026-05-02'],
  ['Khadijetou N.', 455, 'Apprentice', '2026-04-18'],
  ['Ahmed Salem', 260, 'Apprentice', '2026-06-09'],
  ['Oumou K.', 95, 'Novice', '2026-07-21'],
] as const;

export const SAMPLE_BOARD: BoardEntry[] = SAMPLE.map(([username, xp, level, joined], i) => ({
  id: `sample-${i + 1}`,
  username,
  level,
  xp,
  joined,
  demo: true,
}));
