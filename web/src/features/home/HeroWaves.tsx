import { useEffect, useRef, useState } from 'react';
import { Icon } from '@/components/ui/Icon';
import { useCopy } from '@/hooks/useLocale';
import { useReducedMotion } from '@/hooks/useMediaQuery';

/* ============================================================
   DEMLX — the phone hero's moving background (HeroBackdrop.tsx)
   An original drawing, in the brand red only: two ribbons of fine curves,
   each a bundle of lines that share one slow wave and pinch together and
   apart along it (signals in a stream), with sample points travelling
   along the main line, and a few dotted guide lines behind, like a plot's
   grid. Nothing is copied from anywhere; it is a handful of sines.

   Cost, for budget phones: one 2D canvas, at most 1.5 device pixels per
   CSS pixel, redrawn at 30 frames a second while it is on screen and the
   tab is visible, a few hundred line segments a frame, no blur filters.
   Under reduced motion one still frame is drawn and nothing moves. The
   moving version can be paused (and the choice is remembered), as
   anything that moves for more than five seconds should allow.
   ============================================================ */

const MOTION_KEY = 'demlx.heroMotion';
const FRAME_MS = 1000 / 30;
const TAU = Math.PI * 2;

interface Ribbon {
  /** the ribbon's centre, as a share of the layer's height */
  y: number;
  /** how far the shared wave travels up and down, and how far apart the lines fan out */
  amp: number; spread: number;
  lines: number; freq: number; speed: number; phase: number; strength: number;
}

const RIBBONS: Ribbon[] = [
  { y: 0.2, amp: 0.045, spread: 0.05, lines: 9, freq: 0.7, speed: 0.16, phase: 2.2, strength: 0.5 },
  { y: 0.72, amp: 0.07, spread: 0.085, lines: 15, freq: 0.55, speed: 0.22, phase: 0, strength: 1 },
];

function readStill(): boolean {
  try { return localStorage.getItem(MOTION_KEY) === 'paused'; } catch { return false; }
}

export default function HeroWaves() {
  const t = useCopy();
  const reduced = useReducedMotion();
  const ref = useRef<HTMLCanvasElement>(null);
  const clock = useRef(14); // seconds of motion so far; a pause keeps the picture where it is
  const [paused, setPaused] = useState(readStill);
  const [shown, setShown] = useState(false);

  useEffect(() => {
    const canvas = ref.current;
    const host = canvas?.parentElement;
    const ctx = canvas?.getContext('2d');
    if (!canvas || !host || !ctx) return; // no canvas: the CSS glow alone is the background

    const root = document.documentElement;
    let light = root.dataset.theme === 'light';
    let w = 0;
    let h = 0;
    let raf = 0;
    let last = 0;
    let onScreen = true;
    const moving = !reduced && !paused;

    const size = () => {
      const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      w = Math.max(1, canvas.clientWidth);
      h = Math.max(1, canvas.clientHeight);
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };

    const draw = () => {
      const s = clock.current;
      ctx.clearRect(0, 0, w, h);
      // light pages get the same red a little softer, laid over rather than added
      ctx.globalCompositeOperation = light ? 'source-over' : 'lighter';
      const k = light ? 0.78 : 1;

      // the plot's guide lines: dotted, barely there
      ctx.setLineDash([1.5, 7]);
      ctx.lineWidth = 1;
      ctx.strokeStyle = `rgba(255,0,0,${0.08 * k})`;
      for (const f of [0.34, 0.5, 0.88]) {
        ctx.beginPath(); ctx.moveTo(0, h * f); ctx.lineTo(w, h * f); ctx.stroke();
      }
      ctx.setLineDash([]);

      const step = Math.max(5, w / 70);
      for (const r of RIBBONS) {
        const mid = (r.lines - 1) / 2;
        const centre = (x: number) => {
          const u = x / w;
          return h * r.y
            + h * r.amp * Math.sin(TAU * r.freq * u + s * r.speed + r.phase)
            + h * r.amp * 0.4 * Math.sin(TAU * r.freq * 2.3 * u - s * r.speed * 1.6 + r.phase * 1.7);
        };
        // where the bundle pinches: a slow travelling squeeze along the line
        const squeeze = (x: number) => {
          const v = Math.sin(Math.PI * (0.9 * x / w) + s * r.speed * 0.7 + r.phase);
          return 0.22 + 0.78 * v * v;
        };
        for (let i = 0; i < r.lines; i++) {
          const o = (i - mid) / mid;
          const core = 1 - Math.abs(o);
          ctx.beginPath();
          for (let x = -step; x <= w + step; x += step) {
            const y = centre(x) + o * h * r.spread * squeeze(x);
            if (x === -step) ctx.moveTo(x, y); else ctx.lineTo(x, y);
          }
          ctx.lineWidth = i === Math.round(mid) ? 1.4 : 0.8;
          ctx.strokeStyle = `rgba(255,0,0,${(0.05 + 0.26 * core * core) * r.strength * k})`;
          ctx.stroke();
        }
        // sample points riding the main line, left to right
        if (r.strength === 1) {
          const gap = Math.max(34, w / 9);
          const drift = (s * 16) % gap;
          ctx.fillStyle = `rgba(255,0,0,${0.55 * k})`;
          for (let x = drift - gap; x < w + gap; x += gap) {
            ctx.beginPath(); ctx.arc(x, centre(x), 1.6, 0, TAU); ctx.fill();
          }
        }
      }
    };

    const frame = (now: number) => {
      raf = 0;
      if (!moving || !onScreen || document.hidden) return;
      if (now - last >= FRAME_MS) {
        clock.current += Math.min(0.1, (now - (last || now)) / 1000);
        last = now;
        draw();
      }
      raf = requestAnimationFrame(frame);
    };
    const start = () => {
      if (!moving || raf || !onScreen || document.hidden) return;
      last = 0;
      raf = requestAnimationFrame(frame);
    };
    const stop = () => { if (raf) cancelAnimationFrame(raf); raf = 0; };

    size();
    draw();
    setShown(true);
    start();

    const ro = new ResizeObserver(() => { size(); draw(); });
    ro.observe(host);
    const io = new IntersectionObserver(([entry]) => {
      onScreen = entry.isIntersecting;
      if (onScreen) start(); else stop();
    });
    io.observe(canvas);
    const onVisibility = () => { if (document.hidden) stop(); else start(); };
    document.addEventListener('visibilitychange', onVisibility);
    const themeWatch = new MutationObserver(() => { light = root.dataset.theme === 'light'; draw(); });
    themeWatch.observe(root, { attributes: true, attributeFilter: ['data-theme'] });

    return () => {
      stop();
      ro.disconnect();
      io.disconnect();
      themeWatch.disconnect();
      document.removeEventListener('visibilitychange', onVisibility);
    };
  }, [reduced, paused]);

  const toggle = () => {
    setPaused(p => {
      try { localStorage.setItem(MOTION_KEY, p ? 'moving' : 'paused'); } catch { /* private mode: not remembered */ }
      return !p;
    });
  };

  return (
    <>
      <canvas ref={ref} className={`hero-waves${shown ? ' is-shown' : ''}`} aria-hidden="true" />
      {reduced ? null : (
        <button type="button" className="hero-motion" onClick={toggle} aria-label={paused ? t.stage.play : t.stage.pause} title={paused ? t.stage.play : t.stage.pause}>
          <Icon name={paused ? 'play' : 'pause'} />
        </button>
      )}
    </>
  );
}
