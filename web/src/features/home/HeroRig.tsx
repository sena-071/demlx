import { useEffect, useRef, useState } from 'react';
import { useTheme } from '@/app/ThemeProvider';
import { PhoneApp } from '@/features/home/PhoneApp';
import { DeepNet } from '@/features/home/DeepNet';
import { useCopy } from '@/hooks/useLocale';
import { capableDevice, webglAvailable } from '@/lib/three/support';

/* the live 3D wings: a mouse or trackpad, motion allowed, WebGL, and a
   device that can carry them; everyone else keeps the flat drawings */
const LIVE_NET = '(pointer: fine) and (prefers-reduced-motion: no-preference)';
/* cheap checks only: whether WebGL works is asked when the scene loads */
const canGoLive = () => window.matchMedia(LIVE_NET).matches && capableDevice();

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

   On a phone (and a phone held sideways) none of this is mounted or even
   downloaded: HeroStage.tsx loads this file only on larger screens, and
   the phone gets the aurora behind its copy as its visual (HeroBackdrop.tsx)
   rather than this rig shrunk until its ends fall off the edges.

   Each wing has two forms. The flat drawings (the pipeline below,
   DeepNet.tsx on the right) are there from the first paint; where the
   device allows, the same two scenes in 3D, built in Blender (lib/three/
   heroNetwork.ts, then lib/three/heroPipeline.ts), load one after the
   other once the page is idle and each cross-fades in over its drawing.
   If a scene cannot load, or the device turns out too slow for them,
   both drawings come back.

   Motion: the phone enters a beat after the headline starts to rise, then
   a slow float, data flowing, synapses pulsing, a tilt that flattens as
   you scroll, and the lesson's scene, played once. All of it pauses when
   the hero is off screen; under prefers-reduced-motion nothing moves.
   ============================================================ */

type Scene3D = { setTheme(theme: 'dark' | 'light'): void; destroy(): void };
type Mount = (canvas: HTMLCanvasElement, opts: { url: string; theme: 'dark' | 'light'; onSlow: () => void }) => Promise<Scene3D>;

export default function HeroRig() {
  const t = useCopy();
  const { theme } = useTheme();
  const stage = useRef<HTMLDivElement>(null);
  const netCanvas = useRef<HTMLCanvasElement>(null);
  const pipeCanvas = useRef<HTMLCanvasElement>(null);
  const scenes = useRef<Scene3D[]>([]);
  const themeNow = useRef(theme);
  const [entered, setEntered] = useState(false);
  const [live, setLive] = useState(canGoLive);
  const [netLive, setNetLive] = useState(false);
  const [pipeLive, setPipeLive] = useState(false);

  useEffect(() => {
    const mq = window.matchMedia(LIVE_NET);
    const onChange = () => setLive(canGoLive());
    mq.addEventListener('change', onChange);
    return () => mq.removeEventListener('change', onChange);
  }, []);

  // the two 3D wings, once the page has settled: the network, then the pipeline
  useEffect(() => {
    if (!live) return;
    let gone = false;
    let idle = 0;
    const off = () => { if (!gone) setLive(false); };
    const later = (fn: () => void) => {
      idle = typeof window.requestIdleCallback === 'function'
        ? window.requestIdleCallback(fn, { timeout: 1500 })
        : window.setTimeout(fn, 600);
    };
    const mount = (canvas: HTMLCanvasElement | null, load: () => Promise<Mount>, model: string, shown: () => void) => {
      if (!canvas) return Promise.resolve();
      return load()
        .then(m => m(canvas, { url: `${import.meta.env.BASE_URL}models/${model}`, theme: themeNow.current, onSlow: off }))
        .then(s => {
          if (gone) { s.destroy(); return; }
          scenes.current.push(s);
          shown();
        });
    };
    const start = () => {
      if (!webglAvailable()) { off(); return; }
      mount(netCanvas.current, () => import('@/lib/three/heroNetwork').then(m => m.mountNetwork), 'hero-network.glb',
        () => setNetLive(true))
        /* the second scene compiles on the next idle moment, not on top of the first */
        .then(() => { if (!gone) later(() => {
          mount(pipeCanvas.current, () => import('@/lib/three/heroPipeline').then(m => m.mountPipeline), 'hero-pipeline.glb',
            () => setPipeLive(true)).catch(off);
        }); })
        .catch(off);
    };
    /* compiling a scene blocks the page for a moment: never while the
       title's entrance is playing (Home adds .hero-enter for it, about
       2.4 s on a full load), then only once the browser is idle */
    const wait = document.querySelector('.hero-enter') ? window.setTimeout(() => later(start), 2400) : 0;
    if (!wait) later(start);
    return () => {
      gone = true;
      window.clearTimeout(wait);
      if (typeof window.cancelIdleCallback === 'function') window.cancelIdleCallback(idle);
      window.clearTimeout(idle);
      for (const s of scenes.current) s.destroy();
      scenes.current = [];
      setNetLive(false);
      setPipeLive(false);
    };
  }, [live]);

  useEffect(() => {
    themeNow.current = theme;
    for (const s of scenes.current) s.setTheme(theme);
  }, [theme]);
  // the phone starts its entrance on the first frame; its CSS delay lets
  // the headline's first words lead it by a beat
  useEffect(() => {
    const frame = requestAnimationFrame(() => setEntered(true));
    return () => cancelAnimationFrame(frame);
  }, []);

  // pause everything off screen; flatten the tilt as the page scrolls
  useEffect(() => {
    const el = stage.current;
    if (!el) return;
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
  }, []);

  return (
    <div className={`hstage${entered ? ' is-in' : ''}`} ref={stage}>
      <p className="sr">{t.stage.label}</p>
      <div className={`hs-rig${netLive ? ' is-3d-ml' : ''}${pipeLive ? ' is-3d-de' : ''}`} aria-hidden="true" dir="ltr">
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

          {/* machine learning: a small deep network, running */}
          <g className="hs-wing is-ml"><DeepNet /></g>
        </svg>
        {live ? <canvas className="hs-pipe3d" ref={pipeCanvas} data-live={pipeLive || undefined} /> : null}
        {live ? <canvas className="hs-net3d" ref={netCanvas} data-live={netLive || undefined} /> : null}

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
