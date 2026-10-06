import { useEffect } from 'react';

/** Keeps the document title in the DEMLX house format. */
export function usePageTitle(title: string) {
  useEffect(() => {
    document.title = `${title} · DEMLX`;
  }, [title]);
}
