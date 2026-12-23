import { lazy, Suspense, useLayoutEffect, useRef } from 'react';
import { COMPACT_HERO } from '@/features/home/HeroStage';
import { useMediaQuery } from '@/hooks/useMediaQuery';

/* ============================================================
   DEMLX — the hero's background on phones (styles/home-refine.css)
   A soft red glow (plain CSS, painted at once and the whole fallback) and,
   over it, HeroWaves: fine red curves drifting slowly behind the headline.
   The drawing is its own file, fetched only on the screens that show it;
   larger screens keep the desktop composition and never download it.
   The layer reaches from the top of the hero to a little below the
   button, measured from the copy, so it ends in the same place in every
   language; it carries no content and takes no pointer events, except for
   its pause control.
   ============================================================ */

const HeroWaves = lazy(() => import('@/features/home/HeroWaves'));

export function HeroBackdrop() {
  const compact = useMediaQuery(COMPACT_HERO);
  const ref = useRef<HTMLDivElement>(null);

  useLayoutEffect(() => {
    const layer = ref.current;
    const hero = layer?.parentElement;
    const copy = hero?.querySelector<HTMLElement>('.hero-copy');
    const cta = hero?.querySelector<HTMLElement>('.hero-cta');
    if (!layer || !hero || !copy || !cta) return;
    const measure = () => {
      const top = hero.getBoundingClientRect().top;
      const c = cta.getBoundingClientRect();
      const end = copy.getBoundingClientRect().bottom - top;
      layer.style.setProperty('--hb-h', `${Math.round(end + 150)}px`);
      // the pause control sits level with the button, at the far edge
      layer.style.setProperty('--hb-btn', `${Math.round(c.top - top + c.height / 2)}px`);
    };
    measure();
    const ro = new ResizeObserver(measure);
    ro.observe(copy);
    return () => ro.disconnect();
  }, [compact]);

  if (!compact) return null;
  return (
    <div className="hero-backdrop" ref={ref}>
      <span className="hero-backdrop-glow" aria-hidden="true" />
      <Suspense fallback={null}><HeroWaves /></Suspense>
    </div>
  );
}
