import { useEffect, useState } from 'react';
import { loadLibrary } from '@/services/content';
import type { ContentLibrary } from '@/types';

export interface ContentState {
  library: ContentLibrary | null;
  loading: boolean;
  error: Error | null;
}

/** Load the course library once per session and share it across pages. */
export function useContent(): ContentState {
  const [state, setState] = useState<ContentState>({ library: null, loading: true, error: null });

  useEffect(() => {
    let alive = true;
    loadLibrary()
      .then(library => { if (alive) setState({ library, loading: false, error: null }); })
      .catch((error: Error) => { if (alive) setState({ library: null, loading: false, error }); });
    return () => { alive = false; };
  }, []);

  return state;
}
