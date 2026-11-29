/* ============================================================
   DEMLX — the welcome into the student space
   Plays the first time the student space appears in a page load: after
   signing in or registering, and on every refresh of a student page or
   any visit straight to one. Moving between student pages keeps the
   layout mounted, so it never replays then. It is the logo mark's
   moment - the emblem, not the name:

     1. the screen holds on the mark alone, large and centred: it builds
        up from the bottom - the book, the bars, then the network arching
        over them - sharpening out of a soft blur; two signal rings ripple
        out from behind it, and it gives one heartbeat
     2. the mark flies home - it shrinks and glides into its place beside
        the DEMLX name in the sidebar - while the screen behind it clears
     3. the page appears beneath, rising into place, and the real mark
        takes over exactly where the flying one lands

   The flying mark is a clone of the real one, placed over it and scaled
   up to the centre, so the landing is exact. On a phone the app shows no
   logo (the sidebar is a closed drawer), so there the centred mark lifts
   away and fades as the page rises in beneath it. Under reduced motion
   nothing moves: the mark shows, then everything fades. Transforms,
   opacity and filter only.
   ============================================================ */
import { useLayoutEffect, useRef, useState } from 'react';
import { BrandMark } from '@/components/ui/BrandMark';
import { welcome } from '@/services/welcome';

const T = { arrive: 760, hold: 760, fly: 840, clear: 700, rise: 700, lift: 620, calm: 900,
  ring: 1150, ringAt: [420, 760], beatAt: 980, beat: 420 };
const EASE_OUT = 'cubic-bezier(.16,1,.3,1)';
const EASE_FLY = 'cubic-bezier(.65,0,.25,1)';
/* the mark's glow while it holds the screen, and none once it is home */
const GLOW_OFF = 'blur(10px) drop-shadow(0 0 0 rgba(255,0,0,0))';
const GLOW_ON = 'blur(0px) drop-shadow(0 0 26px rgba(255,0,0,.55))';
const GLOW_HOME = 'blur(0px) drop-shadow(0 0 0 rgba(255,0,0,0))';

/* The clone leaves the sidebar, so any size it took from there would be
   lost. Copy the computed look onto it, so it matches the real mark and
   lands on it exactly. */
const COPIED = ['width', 'height', 'color', 'display'];
function copyLook(src: Element, dst: Element) {
  const cs = getComputedStyle(src);
  const style = (dst as HTMLElement).style;
  for (const prop of COPIED) style.setProperty(prop, cs.getPropertyValue(prop));
}

/** the app's own logo mark, wherever it is actually on screen */
function findMark(): Element | null {
  for (const sel of ['.sb-top .brand .mark', '.topbar .topbrand .mark', '.main .brand .mark']) {
    for (const el of document.querySelectorAll(sel)) {
      const r = el.getBoundingClientRect();
      const cs = getComputedStyle(el);
      if (r.width > 0 && r.height > 0 && r.right > 0 && r.left < window.innerWidth && r.top >= 0
        && cs.visibility !== 'hidden' && cs.display !== 'none') return el;
    }
  }
  return null;
}

/* whether this page load has already played the welcome: module state, so
   it resets on every refresh and survives moving between pages */
let playedThisLoad = false;

export function WelcomeTransition() {
  // read, not changed, here: both flags are set once the scene starts, so a
  // development double-mount still sees them as they were
  const [show, setShow] = useState(() => !playedThisLoad || welcome.pending());
  const veil = useRef<HTMLDivElement>(null);
  const stage = useRef<HTMLDivElement>(null);
  const solo = useRef<HTMLSpanElement>(null);
  const rings = useRef<HTMLDivElement>(null);

  useLayoutEffect(() => {
    const v = veil.current, st = stage.current, so = solo.current, rg = rings.current;
    if (!show || !v || !st || !so || !rg) return;
    welcome.clear();
    playedThisLoad = true;

    const live: Animation[] = [];
    const play = (el: Element, frames: Keyframe[], opts: KeyframeAnimationOptions) => {
      const a = el.animate(frames, { fill: 'both', ...opts });
      live.push(a);
      return a.finished;
    };
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const page = document.getElementById('content');
    const target = findMark() as (HTMLElement | SVGElement | null);
    let stopped = false;

    const vw = window.innerWidth, vh = window.innerHeight;
    let clone: SVGElement | null = null;
    let from = '';
    if (target) {
      const r = target.getBoundingClientRect();
      clone = target.cloneNode(true) as SVGElement;
      copyLook(target, clone);
      clone.setAttribute('aria-hidden', 'true');
      clone.classList.add('wt-mark');
      Object.assign(clone.style, { left: `${r.left}px`, top: `${r.top}px`, width: `${r.width}px`, height: `${r.height}px` });
      st.appendChild(clone);
      target.style.visibility = 'hidden';
      // centred, and large: about a fifth of the screen's shorter side
      const s = Math.min(6, Math.max(2.5, (Math.min(vw, vh) * 0.2) / r.height));
      from = `translate(${vw / 2 - (r.left + r.width / 2)}px, ${vh / 2 - (r.top + r.height / 2)}px) scale(${s})`;
    }

    const restore = () => { if (target) target.style.visibility = ''; };
    const finish = () => { restore(); setShow(false); };
    const settlePage = () => page?.getAnimations().forEach((a) => a.cancel());
    const holdPage = () => {
      if (page) play(page, [{ opacity: 0, transform: 'translateY(18px)' }, { opacity: 0, transform: 'translateY(18px)' }], { duration: 1 });
    };
    const risePage = (delay: number) => {
      if (page) {
        play(page, reduced
          ? [{ opacity: 0 }, { opacity: 1 }]
          : [{ opacity: 0, transform: 'translateY(18px)' }, { opacity: 1, transform: 'none' }],
        { duration: T.rise, delay, easing: EASE_OUT });
      }
    };
    const wait = (ms: number) => new Promise((res) => window.setTimeout(res, ms));

    async function run() {
      // the mark the scene centres on: the clone of the real one, or, on a
      // phone where none is on screen, a standalone mark
      const mark: Element = clone ?? so!;
      const centre = clone ? from : 'none';
      if (clone) so!.remove();

      // 1. the mark arrives, centred: built up from the bottom - the book,
      // the bars, then the network - sharpening as it comes, and glowing
      const at = (extra: string) => `${centre === 'none' ? '' : centre} ${extra}`.trim();
      play(mark, reduced
        ? [{ opacity: 0, transform: centre }, { opacity: 1, transform: centre }]
        // the clip opens far past the mark's edges: scaled up, its glow
        // reaches well beyond its own box, and must never be trimmed
        : [{ opacity: 0, transform: at('scale(.9)'), filter: GLOW_OFF, clipPath: 'inset(100% -400% -400% -400%)' },
          { opacity: 1, offset: 0.35 },
          { opacity: 1, transform: centre, filter: GLOW_ON, clipPath: 'inset(-400% -400% -400% -400%)' }],
      { duration: T.arrive, easing: EASE_OUT });
      holdPage();
      if (!reduced) {
        // signal rings ripple out from behind it, one after the other
        rg!.querySelectorAll('.wt-ring').forEach((ring, i) => {
          play(ring, [{ opacity: 0, transform: 'scale(.55)' }, { opacity: 0.7, offset: 0.12 }, { opacity: 0, transform: 'scale(1.9)' }],
            { duration: T.ring, delay: T.ringAt[i], easing: 'cubic-bezier(.2,.6,.3,1)', fill: 'forwards' });
        });
        // and one heartbeat before it leaves
        play(mark, [{ transform: centre }, { transform: at('scale(1.08)'), offset: 0.35 }, { transform: centre }],
          { duration: T.beat, delay: T.beatAt, easing: 'ease-in-out', fill: 'forwards' });
      }
      await wait(T.arrive + T.hold);
      if (stopped) return;

      if (reduced) {
        risePage(0);
        play(mark, [{ opacity: 1 }, { opacity: 0 }], { duration: T.calm, easing: 'ease-out' });
        await play(v!, [{ opacity: 1 }, { opacity: 0 }], { duration: T.calm, easing: 'ease-out' });
        settlePage();
        return finish();
      }

      if (clone) {
        // 2. it flies home while the screen clears; 3. the page rises in beneath
        const flight = play(clone, [{ transform: from, filter: GLOW_ON }, { transform: 'none', filter: GLOW_HOME }],
          { duration: T.fly, easing: EASE_FLY });
        play(v!, [{ opacity: 1 }, { opacity: 0 }], { duration: T.clear, delay: 120, easing: 'ease-in-out' });
        risePage(300);
        await flight;
        // the real mark takes over where the clone landed
        restore();
        await play(clone, [{ opacity: 1 }, { opacity: 0 }], { duration: 160 });
      } else {
        // no mark on screen to fly to: it lifts away as the page rises in
        play(so!, [{ opacity: 1, transform: 'none', filter: GLOW_ON }, { opacity: 0, transform: 'translateY(-28px) scale(.86)', filter: GLOW_HOME }],
          { duration: T.lift, easing: 'cubic-bezier(.4,0,.2,1)' });
        play(v!, [{ opacity: 1 }, { opacity: 0 }], { duration: T.clear, delay: 120, easing: 'ease-in-out' });
        risePage(280);
      }
      await Promise.all(live.map((a) => a.finished));
      settlePage();
      finish();
    }

    run().catch(() => { /* cancelled by an unmount */ });

    return () => {
      stopped = true;
      live.forEach((a) => a.cancel());
      // the page must never be left hidden or offset
      settlePage();
      clone?.remove();
      restore();
    };
  }, [show]);

  if (!show) return null;
  return (
    <div className="wt" aria-hidden="true">
      <div className="wt-veil" ref={veil} />
      <div className="wt-stage" ref={stage}>
        {/* the centred mark for when the app shows none of its own */}
        <div className="wt-rings" ref={rings}><i className="wt-ring" /><i className="wt-ring" /></div>
        <span className="wt-solo" ref={solo}><BrandMark className="mark" /></span>
      </div>
    </div>
  );
}
