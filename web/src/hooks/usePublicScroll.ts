import { useEffect, useLayoutEffect, useRef } from 'react';
import { useLocation, useNavigationType } from 'react-router-dom';

/* where each visit to the home page was left, so Back returns to it */
const left = new Map<string, number>();

const jump = (top: number) => window.scrollTo({ top, behavior: 'instant' });

const toHash = (hash: string) => {
  const target = hash.length > 1 ? document.getElementById(decodeURIComponent(hash.slice(1))) : null;
  target?.scrollIntoView({ block: 'start', behavior: 'instant' });
  return Boolean(target);
};

/**
 * Scroll for the public page, and only what the browser cannot do itself.
 * Links between sections are ordinary #anchors, so the address, Back and
 * Forward already work inside the page. This covers arriving: on a
 * section link (/#faq), by Back from sign-in, or fresh.
 */
export function usePublicScroll() {
  const { key, hash } = useLocation();
  const arrivedBy = useNavigationType();
  const place = key + hash;
  const current = useRef(place);
  current.current = place;

  useLayoutEffect(() => {
    const saved = arrivedBy === 'POP' ? left.get(place) : undefined;
    if (saved !== undefined) jump(saved);
    else if (toHash(hash)) {
      // web fonts can reflow the page above the section once they arrive
      const landed = window.scrollY;
      document.fonts?.ready.then(() => { if (Math.abs(window.scrollY - landed) < 2) toHash(hash); });
    } else if (arrivedBy !== 'POP') jump(0);

    const remember = () => { left.set(current.current, window.scrollY); };
    window.addEventListener('scroll', remember, { passive: true });
    return () => {
      window.removeEventListener('scroll', remember);
      // the next page starts at its top, not at this one's scroll position
      jump(0);
    };
    // arriving happens once per visit; later changes belong to the browser
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  /* the logo links to this same page: send a second click back to the top */
  const first = useRef(true);
  useEffect(() => {
    if (first.current) { first.current = false; return; }
    if (arrivedBy === 'PUSH' && !hash) window.scrollTo({ top: 0 });
  }, [key, hash, arrivedBy]);
}
