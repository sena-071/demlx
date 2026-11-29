/* ============================================================
   DEMLX — leaderboard
   The standings are server data. When the backend lands, replace the
   body of loadBoard():

     GET /api/leaderboard -> [{ id, username, level, xp, joined, avatar }]

   Until then the only genuine record is the signed-in learner's own
   profile. One row on an empty podium shows nothing about how ranking
   works, so a sample board sits alongside it — every seeded row carries
   `demo: true` and the page labels it. The learner's own row is the
   only real one, and it is never faked.
   ============================================================ */
import type { BoardEntry, Profile, TierState } from '@/types';
import { SAMPLE_BOARD } from '@/data/board-sample';
import { preferences } from '@/services/preferences';

/** Whether the board still has to borrow placeholder rows to be legible. */
export const BOARD_IS_SAMPLE = true;

export async function loadBoard(profile: Profile, tier: TierState): Promise<BoardEntry[]> {
  // return getJson<BoardEntry[]>(`${API_BASE}/leaderboard`);

  /* the learner can keep their row off the board (Settings ▸ Privacy) */
  if (!preferences.get().showOnBoard) return [];

  const me: BoardEntry = {
    id: 'me',
    username: profile.name,
    level: tier.current.name,
    xp: profile.xp,
    joined: profile.joined,
    avatar: profile.avatar,
    you: true,
  };

  /* [BACKEND] drop the spread and return [me] once the API answers */
  return [me, ...SAMPLE_BOARD];
}
