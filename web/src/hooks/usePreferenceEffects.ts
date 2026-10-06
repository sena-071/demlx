import { useEffect } from 'react';

/** Document-level effects the shell keeps running. */
export function usePreferenceEffects() {
  /* pause looping work while the tab is hidden, as the original did */
  useEffect(() => {
    const onVisibility = () => document.body.classList.toggle('paused', document.hidden);
    document.addEventListener('visibilitychange', onVisibility);
    return () => document.removeEventListener('visibilitychange', onVisibility);
  }, []);
}
