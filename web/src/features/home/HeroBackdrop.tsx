import { lazy, Suspense, useEffect, useState } from 'react';
import { COMPACT_HERO } from '@/features/home/HeroStage';
import { useMediaQuery } from '@/hooks/useMediaQuery';

/* ============================================================
   DEMLX — the hero's background (styles/home-refine.css)
   HeroAurora: beams of red light flowing behind the copy, strong on a
   phone (where it is the hero's visual) and faint on a larger screen
   (behind the 3D scene, which stays as it is). On a phone a soft CSS glow
   is the picture until the drawing arrives, and the whole of it without
   one; a larger screen shows nothing until then.
   The drawing is its own file. A phone fetches it at once; a larger
   screen waits until the browser is idle, so the 3D scene comes first.
   The layer fills the hero; it carries no content and takes no pointer
   events.
   ============================================================ */

const HeroAurora = lazy(() => import('@/features/home/HeroAurora'));

export function HeroBackdrop() {
  const compact = useMediaQuery(COMPACT_HERO);
  const [ready, setReady] = useState(compact);

  // a larger screen fetches the drawing once the page has settled
  useEffect(() => {
    if (ready) return;
    if (compact) { setReady(true); return; }
    // Safari has no requestIdleCallback: a short wait instead
    const idle = (window as Partial<Pick<Window, 'requestIdleCallback'>>).requestIdleCallback;
    if (idle) {
      const id = idle(() => setReady(true), { timeout: 2000 });
      return () => window.cancelIdleCallback(id);
    }
    const id = globalThis.setTimeout(() => setReady(true), 800);
    return () => globalThis.clearTimeout(id);
  }, [compact, ready]);

  return (
    <div className={`hero-backdrop${compact ? ' is-phone' : ''}`}>
      {compact ? <span className="hero-backdrop-glow" aria-hidden="true" /> : null}
      {ready ? <Suspense fallback={null}><HeroAurora compact={compact} /></Suspense> : null}
    </div>
  );
}
