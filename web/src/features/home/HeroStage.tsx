import { useEffect, useRef, useState } from 'react';
import { introSettled } from '@/components/layout/XIntro';
import { PhoneApp } from '@/features/home/PhoneApp';
import { DeepNet } from '@/features/home/DeepNet';
import { useCopy } from '@/hooks/useLocale';

/* ============================================================
   DEMLX — the hero stage: the DEMLX app on a phone, open on a real
   lesson, between the two fields it teaches. Three ideas and nothing more:

     left    Data Engineering: three sources flow through a transform
             step and load into the phone
     centre  the phone: a real lesson, its exercise solved on screen
     right   Machine Learning: the phone feeds a small deep network that
             runs - a convolution, then layers firing, then a prediction

   Everything is laid out in one coordinate system measured in phone units
   (the phone is 300 x 650 in a 1100 x 700 rig), so the pipes meet the
   phone's edges exactly at every screen size.

   Below COMPACT (a phone) the rig is not rendered at all: at that width it
   is about two and a half screens wide, so only its middle would show and
   the story it tells - sources, pipeline, phone, model, prediction - would
   be lost. The hero is type-led there instead, and this component renders
   only a few soft beams of red light that drift slowly behind the copy.

   Motion: an entrance timed to the opening intro, a slow float, data
   flowing, synapses pulsing, a tilt that flattens as you scroll, and the
   lesson's scene, played once. All of it pauses when the hero is off
   screen; under prefers-reduced-motion nothing moves.
   ============================================================ */


/* the phone breakpoint, the same as hero-stage.css's small-screen rules */
const COMPACT = '(max-width: 760px)';

/** whether the viewport is phone-sized, read synchronously on first render
 *  so the rig is never mounted, even for a frame, on a phone */
function useCompact() {
  const [compact, setCompact] = useState(() => typeof window !== 'undefined' && window.matchMedia(COMPACT).matches);
  useEffect(() => {
    const mq = window.matchMedia(COMPACT);
    const on = () => setCompact(mq.matches);
    mq.addEventListener('change', on);
    return () => mq.removeEventListener('change', on);
  }, []);
  return compact;
}

/** The phone hero's backdrop: ambient light, nothing literal. Decorative. */
function HeroBeams() {
  return (
    <div className="hs-beams" aria-hidden="true">
      <i className="hs-beam is-a" />
      <i className="hs-beam is-b" />
      <i className="hs-beam is-c" />
    </div>
  );
}

/* how long the phone waits behind the headline, in ms */
const PHONE_AFTER_TITLE = 900;
/* and the latest it may appear, whatever happens to the intro: the phone
   must never be left hidden because a signal arrived late or not at all */
const PHONE_AT_LATEST = 4000;

export function HeroStage() {
  const t = useCopy();
  const compact = useCompact();
  const stage = useRef<HTMLDivElement>(null);
  const [entered, setEntered] = useState(false);
  // enter just after the headline, which rises as the intro's halves part
  useEffect(() => {
    let live = true;
    // the headline leads; the phone follows it by a beat
    let timer = 0;
    introSettled.then(() => { timer = window.setTimeout(() => { if (live) setEntered(true); }, PHONE_AFTER_TITLE); });
    const latest = window.setTimeout(() => { if (live) setEntered(true); }, PHONE_AT_LATEST);
    return () => { live = false; window.clearTimeout(timer); window.clearTimeout(latest); };
  }, []);

  // pause everything off screen; flatten the tilt as the page scrolls
  useEffect(() => {
    const el = stage.current;
    if (compact || !el) return;
    const io = new IntersectionObserver(([e]) => el.classList.toggle('is-off', !e.isIntersecting));
    io.observe(el);

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return () => io.disconnect();
    let frame = 0;
    const paint = () => {
      frame = 0;
      const p = Math.min(1, Math.max(0, window.scrollY / (window.innerHeight * 0.55)));
      el.style.setProperty('--p', p.toFixed(3));
    };
    const onScroll = () => { if (!frame) frame = requestAnimationFrame(paint); };
    paint();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => {
      io.disconnect();
      window.removeEventListener('scroll', onScroll);
      if (frame) cancelAnimationFrame(frame);
    };
  }, [compact]);

  if (compact) return <HeroBeams />;

  return (
    <div className={`hstage${entered ? ' is-in' : ''}`} ref={stage}>
      <p className="sr">{t.stage.label}</p>
      <div className="hs-rig" aria-hidden="true" dir="ltr">
        <div className="hs-glow" />

        <svg className="hs-eco" viewBox="0 0 1100 700" focusable="false">
          {/* data engineering: sources -> transform -> load into the phone */}
          <g className="hs-wing is-de">
            <g className="hs-src" transform="translate(95 215)">
              <ellipse cx="0" cy="-18" rx="24" ry="7" />
              <path d="M-24 -18v34a24 7 0 0 0 48 0v-34M-24 -1a24 7 0 0 0 48 0" />
            </g>
            <g className="hs-src" transform="translate(95 345)">
              <path d="M-17 -24h22l12 12v36h-34z M5 -24v12h12 M-10 -2h20 M-10 6h20 M-10 14h13" />
            </g>
            <g className="hs-src" transform="translate(95 475)">
              <rect x="-26" y="-18" width="52" height="36" rx="9" />
              <path d="M-6 -8q-6 0 -6 4v3q0 3 -4 3q4 0 4 3v3q0 4 6 4M6 -8q6 0 6 4v3q0 3 4 3q-4 0 -4 3v3q0 4 -6 4" />
            </g>

            <path className="hs-pipe" d="M124 215C200 215 205 335 262 340" />
            <path className="hs-pipe" d="M118 345H262" />
            <path className="hs-pipe" d="M124 475C200 475 205 355 262 350" />
            <path className="hs-pipe" d="M308 345H400" />
            <path className="hs-flow" d="M124 215C200 215 205 335 262 340" />
            <path className="hs-flow" style={{ animationDelay: '-.5s' }} d="M118 345H262" />
            <path className="hs-flow" style={{ animationDelay: '-1s' }} d="M124 475C200 475 205 355 262 350" />
            <path className="hs-flow is-strong" d="M308 345H400" />

            <g className="hs-node is-step" transform="translate(285 345)">
              <rect x="-22" y="-22" width="44" height="44" rx="11" />
              <path d="M-10 -7h20M-6 0h12M-2 7h4" />
            </g>
          </g>

          {/* machine learning: the phone feeds a brain */}
          {/* machine learning: a small deep network, running */}
          <g className="hs-wing is-ml"><DeepNet /></g>
        </svg>

        <div className="hs-enter">
          {/* the contact shadow stays on the "floor" while the phone floats */}
          <i className="hs-contact" />
          <div className="hs-tilt">
            <div className="hs-float">
              {/* the body's thickness, seen past the frame at this angle */}
              <i className="hs-body" />
              <div className="hs-phone">
                <i className="hs-key is-action" /><i className="hs-key is-up" /><i className="hs-key is-down" />
                <i className="hs-key is-side" />
                <i className="hs-band is-a" /><i className="hs-band is-b" /><i className="hs-band is-c" /><i className="hs-band is-d" />
                <div className="hs-bezel">
                  <div className="hs-screen"><PhoneApp /></div>
                  <i className="hs-glass" />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
