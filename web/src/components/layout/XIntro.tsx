/* ============================================================
   DEMLX — The X Transition
   The opening sequence, built from nothing but the wordmark's X:

     1. dark screen; the mark settles, D-E-M-L rise in one by one, and the
        X is revealed top to bottom
     2. the lockup clears and the X grows until it fills the frame
     3. a white hairline cuts down the X's axis of symmetry, x = 50, which
        runs through both inner notches, so the halves are exact mirrors
     4. the halves fly out along the X's own arms - the left up the "\"
        arm, the right down it - each turning slightly, while the homepage
        underneath settles from a touch too close to its resting size

   The X stays outlined throughout: Brand.tsx forbids a solid X, and this
   is the same glyph, drawn from the same exported path. Every motion is
   transform or opacity on one clock, scheduled up front: it composites on
   the GPU and cannot stall while the page below is busy loading.

   Plays on the first homepage load of a browser session, never on a
   reload in that session, on moving between pages inside the site, or
   when a visit starts on another page. No visible control: a click or tap anywhere skips it, as do
   Escape, Enter and Space. Under
   prefers-reduced-motion it shows the lockup and fades, nothing moves.
   ============================================================ */
import { useLayoutEffect, useRef, useState } from 'react';
import { BrandMark } from '@/components/ui/BrandMark';
import { WordmarkX } from '@/components/ui/Brand';


/* Resolves the moment the homepage starts to show: as the halves begin to
   part, on a skip, or at once when no intro plays. The hero waits on it so
   its own entrance is seen, not spent under the overlay. */
let markSettled: () => void = () => {};
export const introSettled = new Promise<void>((resolve) => { markSettled = resolve; });

/* One timeline, in ms from the first frame, scheduled up front as delays on
   the browser's animation clock: nothing waits on a JavaScript timer, and
   the phases overlap instead of stopping and starting. Written at its
   original ~3 s and played at PACE, so the choreography keeps its
   proportions while the visitor waits ~2 s for the page, not 3. */
const PACE = 0.66;
const T = paced({
  markAt: 0, markIn: 600,
  letterAt: 140, letterGap: 60, letterIn: 560,
  revealAt: 240, reveal: 720,
  growAt: 900, grow: 1050,           // starts as the X finishes appearing
  fadeOut: 380,                      // mark and letters leave as the zoom starts
  cutAt: 1820, cut: 360,             // begins during the zoom's final settle
  splitAt: 2040, split: 920,         // begins before the cut has fully landed
  cutFade: 300,
  settle: 1000,                      // the homepage settling, from splitAt
  skipFade: 200, calmIn: 520, calmHold: 700, calmFade: 340,
});
function paced<K extends string>(times: Record<K, number>): Record<K, number> {
  const out = {} as Record<K, number>;
  (Object.keys(times) as K[]).forEach((k) => { out[k] = Math.round(times[k] * PACE); });
  return out;
}
const LETTERS = ['D', 'E', 'M', 'L'];
/* how far each half turns as it flies, in degrees */
const TURN = 3;
/* how close the homepage starts before settling to its true size */
const SETTLE_FROM = 1.035;
const EASE_OUT = 'cubic-bezier(.16,1,.3,1)';
const EASE_REVEAL = 'cubic-bezier(.45,0,.2,1)';
const EASE_CUT = 'cubic-bezier(.4,0,.2,1)';
const EASE_FLY = 'cubic-bezier(.6,0,.2,1)';        // gathers, then flies
const EASE_SETTLE = 'cubic-bezier(.22,1,.36,1)';
const easeInOutSine = (t: number) => -(Math.cos(Math.PI * t) - 1) / 2;
/* keyframes sampled along the zoom, so its geometric path is exact */
const ZOOM_STEPS = 24;

/**
 * Decide once, at boot, whether this page load gets the intro: the first
 * load of the homepage in a browser session does. Moving between pages inside the site never loads
 * the site again, so it never replays the intro. ?intro forces it on any
 * page, for review.
 */
export function claimIntro(): boolean {
  const plays = decide();
  if (!plays) markSettled();
  return plays;
}

/* the first homepage load of a browser session plays it; a reload, or
   coming back to the home page later in the same tab, opens straight on the
   page: the intro is a greeting, not a gate in front of every visit */
const SEEN = 'demlx.intro.seen';

function decide(): boolean {
  if (typeof window === 'undefined') return false;
  if (new URLSearchParams(window.location.search).has('intro')) return true;
  if (window.location.pathname !== '/') return false;
  try {
    if (window.sessionStorage.getItem(SEEN)) return false;
    window.sessionStorage.setItem(SEEN, '1');
  } catch {
    // storage blocked: play it, as before
  }
  return true;
}

const sleep = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));

function untilVisible(): Promise<void> {
  if (!document.hidden) return Promise.resolve();
  return new Promise((resolve) => {
    const on = () => {
      if (document.hidden) return;
      document.removeEventListener('visibilitychange', on);
      resolve();
    };
    document.addEventListener('visibilitychange', on);
  });
}

/* the wordmark must not reflow mid-sequence when the web font arrives, so
   wait for it - but never more than a beat */
function fontReady(el: Element, cap: number): Promise<void> {
  const fonts = document.fonts;
  if (!fonts) return Promise.resolve();
  const cs = getComputedStyle(el);
  const load = fonts.load(`${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`).then(
    () => undefined,
    () => undefined,
  );
  return Promise.race([load, sleep(cap)]);
}

const SCROLL_KEYS = new Set(['ArrowDown', 'ArrowUp', 'PageDown', 'PageUp', 'Home', 'End']);

export function XIntro() {
  const [done, setDone] = useState(false);
  const root = useRef<HTMLDivElement>(null);
  const halfL = useRef<HTMLDivElement>(null);
  const halfR = useRef<HTMLDivElement>(null);
  const bigL = useRef<HTMLDivElement>(null);
  const bigR = useRef<HTMLDivElement>(null);
  const lockup = useRef<HTMLDivElement>(null);
  const mark = useRef<HTMLSpanElement>(null);
  const letters = useRef<HTMLSpanElement>(null);
  const smallX = useRef<HTMLSpanElement>(null);
  const cut = useRef<HTMLDivElement>(null);
  const skip = useRef<() => void>(() => {});

  useLayoutEffect(() => {
    const r = root.current, hl = halfL.current, hr = halfR.current, bl = bigL.current, br = bigR.current;
    const lk = lockup.current, mk = mark.current, lt = letters.current, sx = smallX.current;
    const ct = cut.current;
    if (!r || !hl || !hr || !bl || !br || !lk || !mk || !lt || !sx || !ct) return;

    let stopped = false;
    let detached = false;
    const live: Animation[] = [];
    const settles: Animation[] = []; // on the page itself, not on the intro
    const play = (el: Element, frames: Keyframe[], opts: KeyframeAnimationOptions) => {
      const a = el.animate(frames, { fill: 'both', ...opts });
      live.push(a);
      return a.finished;
    };
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    // the page underneath must not scroll while it is hidden
    function block(e: Event) {
      e.preventDefault();
    }
    function onKey(e: KeyboardEvent) {
      if (e.key === 'Escape' || e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        skip.current();
      } else if (SCROLL_KEYS.has(e.key)) {
        e.preventDefault();
      }
    }
    // listeners must go the moment the sequence ends: the component stays
    // mounted (rendering nothing), and a live keydown handler would keep
    // swallowing Enter and Space across the whole site
    const detach = () => {
      if (detached) return;
      detached = true;
      r.removeEventListener('wheel', block);
      r.removeEventListener('touchmove', block);
      window.removeEventListener('keydown', onKey);
    };
    // the page must never be left scaled: whatever ends the intro also ends
    // the settle, and cancelling removes its effect entirely
    const releasePage = () => {
      settles.forEach((a) => a.cancel());
      settles.length = 0;
    };
    const finish = () => {
      detach();
      releasePage();
      markSettled();
      setDone(true);
    };
    const end = () => {
      if (!stopped) finish();
    };

    skip.current = () => {
      if (stopped) return;
      stopped = true;
      detach();
      releasePage();
      markSettled();
      const from = getComputedStyle(r).opacity;
      live.forEach((a) => a.pause());
      r.animate([{ opacity: from }, { opacity: 0 }], { duration: T.skipFade, easing: 'ease-out', fill: 'forwards' })
        .finished.then(finish, finish);
    };

    async function run() {
      await untilVisible();
      await fontReady(lt!, 450);
      if (stopped) return;

      if (reduced) {
        // the finished lockup, shown and then faded: nothing moves
        await play(lk!, [{ opacity: 0 }, { opacity: 1 }], { duration: T.calmIn, easing: EASE_OUT });
        await sleep(T.calmHold);
        if (stopped) return;
        markSettled();
        await play(r!, [{ opacity: 1 }, { opacity: 0 }], { duration: T.calmFade, easing: 'ease-out' });
        return end();
      }

      // ---- geometry, measured while nothing is moving
      const vw = r!.clientWidth;
      const vh = r!.clientHeight;
      const small = (sx!.querySelector('svg') ?? sx!).getBoundingClientRect();
      const box = bl!.getBoundingClientRect();        // sized and centred by intro.css
      const w = box.width;
      const h = box.height;
      const dx = small.left + small.width / 2 - vw / 2;
      const dy = small.top + small.height / 2 - vh / 2;
      const s0 = small.width / w;
      const wipe = sx!.querySelector<HTMLElement>('.xintro-wipe')!;
      const wipeIn = sx!.querySelector<HTMLElement>('.xintro-wipe-in')!;
      const wipeH = wipe.getBoundingClientRect().height;

      // The zoom is geometric: the eye reads scale as a ratio, so equal steps
      // of time should multiply the size by equal factors. Sampled keyframes
      // follow s0^(1-e) on a gentle in-out curve.
      const zoom: Keyframe[] = [];
      for (let i = 0; i <= ZOOM_STEPS; i++) {
        const k = 1 - easeInOutSine(i / ZOOM_STEPS);
        zoom.push({ transform: `translate(${dx * k}px, ${dy * k}px) scale(${Math.pow(s0, k)})` });
      }

      // The flight: along the X's own arm, whose slope is the glyph's 120:100.
      // Far enough that the cut edge - which the turn tilts - clears the
      // screen with room to spare.
      const tilt = Math.tan((TURN * Math.PI) / 180) * (vh / 2);
      const flyX = vw / 2 + tilt + vw * 0.12;
      const flyY = flyX * (h / w);

      // the page under the intro, for the settle; never the intro itself
      const page = [...document.getElementById('root')!.children].filter(
        (el): el is HTMLElement => el instanceof HTMLElement && el !== r && !el.classList.contains('toasts'),
      );

      // let the frame that mounted the page finish before the clock starts
      await new Promise<void>((res) => requestAnimationFrame(() => requestAnimationFrame(() => res())));
      if (stopped) return;

      // 1. the lockup assembles: mark, letters, then the X
      play(mk!, [{ opacity: 0, transform: 'scale(.94)' }, { opacity: 1, transform: 'none' }],
        { duration: T.markIn, delay: T.markAt, easing: EASE_OUT });
      lt!.querySelectorAll('.xintro-l').forEach((el, i) => {
        play(el, [{ opacity: 0, transform: 'translateY(.28em)' }, { opacity: 1, transform: 'none' }],
          { duration: T.letterIn, delay: T.letterAt + i * T.letterGap, easing: EASE_OUT });
      });
      // the X is revealed top to bottom by a window sliding down over it
      // while its content slides up by the same distance: transforms only
      const reveal = { duration: T.reveal, delay: T.revealAt, easing: EASE_REVEAL };
      play(wipe, [{ transform: `translateY(${-wipeH}px)` }, { transform: 'none' }], reveal);
      play(wipeIn, [{ transform: `translateY(${wipeH}px)` }, { transform: 'none' }], reveal);
      lk!.style.opacity = '1'; // same frame as the animations' starting states

      // 2. the zoom, handed over from the small glyph to the large one in a
      // single frame on the same clock; the two are drawn identically there
      for (const big of [bl!, br!]) {
        play(big, zoom, { duration: T.grow, delay: T.growAt, easing: 'linear' });
        play(big, [{ opacity: 0 }, { opacity: 1 }], { duration: 1, delay: T.growAt });
      }
      play(sx!, [{ opacity: 1 }, { opacity: 0 }], { duration: 1, delay: T.growAt });
      // fill 'forwards' on every delayed exit: a backwards fill would hold the
      // exit's first frame during its delay and override the entrance
      play(mk!, [{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'scale(.96)' }],
        { duration: T.fadeOut, delay: T.growAt, easing: 'ease-out', fill: 'forwards' });
      play(lt!, [{ opacity: 1 }, { opacity: 0 }],
        { duration: T.fadeOut, delay: T.growAt, easing: 'ease-out', fill: 'forwards' });

      // 3. the cut, drawn down the axis while the zoom settles
      play(ct!, [{ transform: 'scaleY(0)' }, { transform: 'scaleY(1)' }],
        { duration: T.cut, delay: T.cutAt, easing: EASE_CUT });
      play(ct!, [{ opacity: 0 }, { opacity: 1, offset: 0.001 }, { opacity: 1 }],
        { duration: T.splitAt - T.cutAt, delay: T.cutAt });
      play(ct!, [{ opacity: 1 }, { opacity: 0 }],
        { duration: T.cutFade, delay: T.splitAt, easing: 'ease-out', fill: 'forwards' });

      // 4a. the homepage settles: a touch too close, easing to its true size
      // as the halves leave. Every top-level part of the page scales about
      // the same point - the centre of the screen, in its own coordinates -
      // so header and content stay aligned throughout. Backwards fill holds
      // it close while hidden; no forwards fill, so once done it leaves no
      // transform behind.
      for (const el of page) {
        const at = el.getBoundingClientRect();
        const origin = `${vw / 2 - at.left}px ${vh / 2 - at.top}px`;
        settles.push(el.animate(
          [{ transform: `scale(${SETTLE_FROM})`, transformOrigin: origin }, { transform: 'none', transformOrigin: origin }],
          { duration: T.settle, delay: T.splitAt, easing: EASE_SETTLE, fill: 'backwards' },
        ));
      }

      // 4b. the halves fly out along the X's arm, each turning slightly
      const parting = Promise.all([
        play(hl!, [{ transform: 'none' }, { transform: `translate(${-flyX}px, ${-flyY}px) rotate(${-TURN}deg)` }],
          { duration: T.split, delay: T.splitAt, easing: EASE_FLY }),
        play(hr!, [{ transform: 'none' }, { transform: `translate(${flyX}px, ${flyY}px) rotate(${TURN}deg)` }],
          { duration: T.split, delay: T.splitAt, easing: EASE_FLY }),
      ]);

      // the headline may rise as the halves begin to part. Timed from the
      // split animation's own clock, not from now: on a busy load the
      // animations start late, and a plain timer would let the headline
      // appear while the intro still covers it.
      const split = live[live.length - 1];
      split.ready.then(() => {
        const elapsed = Number(split.currentTime ?? 0);
        window.setTimeout(markSettled, Math.max(0, T.splitAt - elapsed));
      }, markSettled);

      await parting;
      end();
    }

    run().catch(() => { /* animations cancelled by a skip or an unmount */ });

    r.addEventListener('wheel', block, { passive: false });
    r.addEventListener('touchmove', block, { passive: false });
    window.addEventListener('keydown', onKey);

    return () => {
      stopped = true;
      live.forEach((a) => a.cancel());
      releasePage();
      detach();
      // not markSettled(): React's development double-mount runs this
      // cleanup before the intro has even started; every real ending
      // (finish, skip, the calm fade) settles on its own
    };
  }, []);

  if (done) return null;

  return (
    <div className="xintro" ref={root} onClick={() => skip.current()}>
      <div className="xintro-half is-left" ref={halfL} aria-hidden="true">
        <div className="xintro-x" ref={bigL}><WordmarkX className="xintro-glyph" /></div>
      </div>
      <div className="xintro-half is-right" ref={halfR} aria-hidden="true">
        <div className="xintro-x" ref={bigR}><WordmarkX className="xintro-glyph" /></div>
      </div>

      <div className="xintro-lockup" ref={lockup} aria-hidden="true">
        <span className="brand">
          <span className="xintro-mark" ref={mark}><BrandMark className="mark" /></span>
          <span className="wordmark">
            <span className="xintro-letters" ref={letters}>
              {LETTERS.map((l) => <span className="xintro-l" key={l}>{l}</span>)}
            </span>
            <span className="xintro-sx" ref={smallX}>
              <span className="xintro-wipe"><span className="xintro-wipe-in"><WordmarkX /></span></span>
            </span>
          </span>
        </span>
      </div>

      <div className="xintro-cut" ref={cut} aria-hidden="true" />
    </div>
  );
}
