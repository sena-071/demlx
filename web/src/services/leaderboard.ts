/* ============================================================
   DEMLX — leaderboard
   The standings are server data. When the backend lands, replace the
   body of loadBoard():

     GET /api/leaderboard -> [{ id, username, level, xp, joined, avatar }]

   Until then the only genuine record is the signed-in learner's own
   profile, so that is all this returns. Nothing here is invented.
   ============================================================ */
import type { BoardEntry, Profile, TierState } from '@/types';
import { preferences } from '@/services/preferences';

export async function loadBoard(profile: Profile, tier: TierState): Promise<BoardEntry[]> {
  // return getJson<BoardEntry[]>(`${API_BASE}/leaderboard`);

  /* the learner can keep their row off the board (Settings ▸ Privacy) */
  if (!preferences.get().showOnBoard) return [];

  return [{
    id: 'me',
    username: profile.name,
    level: tier.current.name,
    xp: profile.xp,
    joined: profile.joined,
    avatar: profile.avatar,
    you: true,
  }];
}
