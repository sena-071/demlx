import { lazy, Suspense, useEffect, useState } from 'react';
import { useTheme } from '@/app/ThemeProvider';
import { COMPACT_HERO } from '@/features/home/HeroStage';
import { useMediaQuery } from '@/hooks/useMediaQuery';

/* ============================================================
   DEMLX — the hero's background (styles/home-refine.css)
   Phones: red data waves, rendered in Blender (design/blender/
   hero_waves.py → public/art/hero-waves-*.webp), low behind the copy and
   drifting very slowly; a soft CSS glow is the picture until the image
   arrives. Still under reduced motion. No WebGL on a phone: one light
   image instead of a live scene.
   Larger screens: HeroAurora, beams of red light, faint behind the 3D
   scene; it waits until the browser is idle, so the scene comes first.
   The layer fills the hero; it carries no content and takes no pointer
   events.
   ============================================================ */

const HeroAurora = lazy(() => import('@/features/home/HeroAurora'));

export function HeroBackdrop() {
  const compact = useMediaQuery(COMPACT_HERO);
  const { theme } = useTheme();
  const [ready, setReady] = useState(false);
  const [shown, setShown] = useState(false);

  // a larger screen fetches the aurora once the page has settled
  useEffect(() => {
    if (ready || compact) return;
    // Safari has no requestIdleCallback: a short wait instead
    const idle = (window as Partial<Pick<Window, 'requestIdleCallback'>>).requestIdleCallback;
    if (idle) {
      const id = idle(() => setReady(true), { timeout: 2000 });
      return () => window.cancelIdleCallback(id);
    }
    const id = globalThis.setTimeout(() => setReady(true), 800);
    return () => globalThis.clearTimeout(id);
  }, [compact, ready]);

  const waves = `${import.meta.env.BASE_URL}art/hero-waves-${theme === 'light' ? 'light' : 'dark'}.webp`;
  return (
    <div className={`hero-backdrop${compact ? ' is-phone' : ''}`}>
      {compact ? <span className="hero-backdrop-glow" aria-hidden="true" /> : null}
      {compact ? (
        <img
          className={`hero-waves${shown ? ' is-shown' : ''}`}
          src={waves}
          alt=""
          width={900}
          height={1250}
          decoding="async"
          onLoad={() => setShown(true)}
        />
      ) : null}
      {!compact && ready ? <Suspense fallback={null}><HeroAurora compact={false} /></Suspense> : null}
    </div>
  );
}
