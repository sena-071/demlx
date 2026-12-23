import { lazy, Suspense } from 'react';
import { useMediaQuery } from '@/hooks/useMediaQuery';

/* ============================================================
   DEMLX — the hero's visual: which one a screen gets.
   Larger screens: the desktop rig (HeroRig.tsx), the DEMLX app on a phone
   between the two fields it teaches. Phones, and phones held sideways: no
   picture under the copy; the hero's aurora (HeroBackdrop.tsx) is the
   visual there.
   The rig is its own file, fetched only where it is shown. On a larger
   screen the fetch starts as soon as this module runs, alongside the rest
   of the page, and an empty box of the rig's own size holds its place
   until it arrives, so nothing below it moves.
   ============================================================ */

/* the screens that get the background instead of the rig: phones, and
   phones turned sideways, whose short screen cannot hold the rig */
export const COMPACT_HERO = '(max-width: 760px), (max-height: 540px) and (orientation: landscape)';

const loadRig = () => import('@/features/home/HeroRig');
const HeroRig = lazy(loadRig);
if (typeof window !== 'undefined' && !window.matchMedia(COMPACT_HERO).matches) void loadRig();

export function HeroStage() {
  const compact = useMediaQuery(COMPACT_HERO);
  if (compact) return null;
  return (
    <Suspense fallback={<div className="hstage" aria-hidden="true" />}>
      <HeroRig />
    </Suspense>
  );
}
