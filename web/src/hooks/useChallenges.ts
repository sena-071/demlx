import { useEffect, useState } from 'react';
import { loadChallenges } from '@/services/challenges';
import type { ChallengeLibrary } from '@/types';

export interface ChallengesState {
  challenges: ChallengeLibrary | null;
  loading: boolean;
  error: Error | null;
}

/** The challenge briefs, loaded once per session. */
export function useChallenges(): ChallengesState {
  const [state, setState] = useState<ChallengesState>({ challenges: null, loading: true, error: null });
  useEffect(() => {
    let alive = true;
    loadChallenges()
      .then(challenges => { if (alive) setState({ challenges, loading: false, error: null }); })
      .catch((error: Error) => { if (alive) setState({ challenges: null, loading: false, error }); });
    return () => { alive = false; };
  }, []);
  return state;
}
