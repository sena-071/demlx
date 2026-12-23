import { useEffect, useRef, useState } from 'react';
import { useReducedMotion } from '@/hooks/useMediaQuery';

/* ============================================================
   DEMLX — the hero's aurora (HeroBackdrop.tsx)
   Beams of red light flowing slowly across the hero, as if seen through a
   lens focused on the title: soft, blurred curtains and beams, no sharp
   lines. An original drawing in the brand red, a handful of curves.

   Two settings, chosen by the screen:
   - phones: the aurora is the hero's visual, so it is strong and moves
     steadily, filling the hero and fading into the page towards the
     bottom (home-refine.css);
   - larger screens: it stays behind the copy and the 3D scene, faint and
     slow, a few broad curtains that never compete with the scene.
   On both, the light is held back behind the title (and on phones behind
   the line under it), so the words stay clear.

   Cost: one 2D canvas drawn at a fraction of the layer's CSS size and
   scaled up (soft light needs no more): half on a phone, a third on a
   larger screen; 30 frames a second on a phone, 24 on a larger screen,
   only while it is on screen and the tab is visible. The blur is the
   canvas's own shadow (each beam is the blurred shadow of a stroke drawn
   off the canvas), not a CSS filter. Under reduced motion one still frame
   is drawn.
   ============================================================ */

interface Band {
  /** a cubic curve (start, two handles, end) in shares of the layer's width and height */
  pts: [number, number, number, number, number, number, number, number];
  /** how far its points sway, as a share of the width, and how fast (radians a second) */
  sway: number; speed: number; phase: number;
  /** the light: its width and blur in CSS pixels, and its strength */
  width: number; blur: number; alpha: number;
}

interface Profile {
  bands: Band[];
  /** frames a second, and the drawing's pixels per CSS pixel */
  fps: number; q: number;
  /** how much of the light is held back behind the title, and behind the line under it */
  holdTitle: number; holdLead: number;
}

/* Phones, drawn back to front. Upright, the copy sits in the lower half of
   the hero: the light gathers above it and down the sides, one beam flows
   through the middle, and all of it fades out towards the bottom. Held
   sideways, the copy takes the start side and the same light is drawn in
   the space beside it (WIDE_FROM, below). */
const PHONE: Profile = {
  fps: 30, q: 0.5, holdTitle: 0.74, holdLead: 0.42,
  bands: [
    // far: a broad curtain down the right edge
    { pts: [0.72, -0.1, 1.06, 0.18, 0.88, 0.46, 1.2, 0.7], sway: 0.08, speed: 0.26, phase: 0, width: 72, blur: 78, alpha: 0.52 },
    // far: up the left edge
    { pts: [-0.18, 0.6, 0, 0.34, 0.06, 0.12, 0.26, -0.1], sway: 0.07, speed: 0.21, phase: 2.1, width: 56, blur: 68, alpha: 0.44 },
    // a beam flowing through the middle, behind the copy
    { pts: [-0.2, 0.6, 0.25, 0.46, 0.7, 0.76, 1.2, 0.56], sway: 0.07, speed: 0.18, phase: 4, width: 44, blur: 60, alpha: 0.32 },
    // near: a narrow streak from the top towards the left
    { pts: [0.58, -0.1, 0.44, 0.12, 0.3, 0.22, -0.12, 0.33], sway: 0.06, speed: 0.32, phase: 1.2, width: 14, blur: 22, alpha: 0.4 },
    // nearest and brightest: an arc across the top, above the title
    { pts: [0.3, -0.08, 0.18, 0.17, 0.62, 0.3, 1.12, 0.19], sway: 0.06, speed: 0.27, phase: 3.3, width: 30, blur: 40, alpha: 0.68 },
  ],
};

/* Larger screens: faint curtains at the two upper corners and one long
   beam low behind the 3D scene, slow, a third of the phone's strength. */
const DESKTOP: Profile = {
  fps: 24, q: 1 / 3, holdTitle: 0.7, holdLead: 0,
  bands: [
    { pts: [-0.12, 0.46, 0.04, 0.2, 0.16, 0.04, 0.36, -0.12], sway: 0.05, speed: 0.12, phase: 0.4, width: 130, blur: 150, alpha: 0.22 },
    { pts: [1.12, 0.52, 0.96, 0.24, 0.84, 0.06, 0.64, -0.12], sway: 0.05, speed: 0.1, phase: 2.6, width: 130, blur: 150, alpha: 0.2 },
    { pts: [-0.12, 0.68, 0.3, 0.52, 0.7, 0.82, 1.12, 0.62], sway: 0.04, speed: 0.08, phase: 4.4, width: 70, blur: 100, alpha: 0.13 },
  ],
};

/** a layer this much wider than tall, on a phone, is a phone held sideways: the light moves beside the copy */
const WIDE_FROM = 1.25;
/** where the light starts across such a layer, as a share of its width */
const WIDE_START = 0.42;

interface Hold { x: number; y: number; rx: number; ry: number; amount: number }

export default function HeroAurora({ compact }: { compact: boolean }) {
  const reduced = useReducedMotion();
  const ref = useRef<HTMLCanvasElement>(null);
  const clock = useRef(14); // seconds of motion so far
  const [shown, setShown] = useState(false);

  useEffect(() => {
    const canvas = ref.current;
    const host = canvas?.parentElement;
    const ctx = canvas?.getContext('2d');
    if (!canvas || !host || !ctx) return; // no canvas: the CSS glow alone is the background
    const profile = compact ? PHONE : DESKTOP;
    const { q } = profile;
    const frameMs = 1000 / profile.fps;
    const hero = canvas.closest('.hero');
    const title = hero?.querySelector<HTMLElement>('.display-hero') ?? null;
    const lead = hero?.querySelector<HTMLElement>('.hero-copy .lead') ?? null;

    const root = document.documentElement;
    let light = root.dataset.theme === 'light';
    let rtl = root.dir === 'rtl';
    let w = 0;
    let h = 0;
    // where the light is held back, in drawing pixels
    let holds: Hold[] = [];
    let raf = 0;
    let last = 0;
    let onScreen = true;
    const moving = !reduced;

    const size = () => {
      w = Math.max(1, Math.round(canvas.clientWidth * q));
      h = Math.max(1, Math.round(canvas.clientHeight * q));
      canvas.width = w;
      canvas.height = h;
      const c = canvas.getBoundingClientRect();
      holds = [];
      const hold = (el: HTMLElement | null, amount: number, sx: number, sy: number) => {
        if (!el || !amount) return;
        const r = el.getBoundingClientRect();
        if (!r.width || !r.height) return;
        holds.push({ x: (r.left + r.width / 2 - c.left) * q, y: (r.top + r.height / 2 - c.top) * q, rx: r.width * sx * q, ry: r.height * sy * q, amount });
      };
      hold(title, profile.holdTitle, 0.62, 0.78);
      hold(lead, profile.holdLead, 0.6, 0.9);
    };

    const draw = () => {
      const s = clock.current;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.globalCompositeOperation = 'source-over';
      ctx.clearRect(0, 0, w, h);
      // light pages: the same red, softer, laid over the page rather than added
      ctx.globalCompositeOperation = light ? 'source-over' : 'lighter';
      const k = light ? 0.42 : 1;
      const off = w + 900; // the strokes are drawn this far off the canvas; only their shadows land on it
      const wide = compact && w > h * WIDE_FROM;
      ctx.lineCap = 'round';

      for (const b of profile.bands) {
        const p: number[] = [];
        for (let j = 0; j < 4; j++) {
          // the ends move less than the handles, so a beam bends and flows rather than slides
          const a = s * b.speed * (1 + j * 0.27) + b.phase + j * 1.9;
          const amount = b.sway * (j === 0 || j === 3 ? 0.35 : 1);
          let x = b.pts[j * 2] + amount * Math.sin(a);
          if (wide) x = WIDE_START + (1 - WIDE_START) * x;
          const y = b.pts[j * 2 + 1] + amount * 0.7 * Math.cos(a * 0.8);
          p.push((rtl ? 1 - x : x) * w, y * h);
        }
        const path = new Path2D();
        path.moveTo(p[0], p[1]);
        path.bezierCurveTo(p[2], p[3], p[4], p[5], p[6], p[7]);
        const breathe = 0.86 + 0.14 * Math.sin(s * 0.21 + b.phase);

        // the soft light: the blurred shadow of a wide stroke drawn off the canvas
        ctx.save();
        ctx.translate(-off, 0);
        ctx.shadowOffsetX = off;
        ctx.shadowBlur = b.blur * q;
        ctx.shadowColor = `rgba(255,0,0,${(b.alpha * breathe * k).toFixed(3)})`;
        ctx.lineWidth = b.width * q;
        ctx.strokeStyle = '#000';
        ctx.stroke(path);
        ctx.restore();
      }

      // behind the words the light is held back, so they stay clear
      ctx.globalCompositeOperation = 'destination-out';
      for (const o of holds) {
        ctx.setTransform(o.rx, 0, 0, o.ry, o.x, o.y);
        const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
        g.addColorStop(0, `rgba(0,0,0,${o.amount})`);
        g.addColorStop(0.6, `rgba(0,0,0,${(o.amount * 0.7).toFixed(3)})`);
        g.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = g;
        ctx.fillRect(-1, -1, 2, 2);
      }
      ctx.setTransform(1, 0, 0, 1, 0, 0);
    };

    const frame = (now: number) => {
      raf = 0;
      if (!moving || !onScreen || document.hidden) return;
      if (now - last >= frameMs) {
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
    if (title) ro.observe(title);
    const io = new IntersectionObserver(([entry]) => {
      onScreen = entry.isIntersecting;
      if (onScreen) start(); else stop();
    });
    io.observe(canvas);
    const onVisibility = () => { if (document.hidden) stop(); else start(); };
    document.addEventListener('visibilitychange', onVisibility);
    const pageWatch = new MutationObserver(() => {
      light = root.dataset.theme === 'light';
      rtl = root.dir === 'rtl';
      size();
      draw();
    });
    pageWatch.observe(root, { attributes: true, attributeFilter: ['data-theme', 'dir', 'lang'] });

    return () => {
      stop();
      ro.disconnect();
      io.disconnect();
      pageWatch.disconnect();
      document.removeEventListener('visibilitychange', onVisibility);
    };
  }, [reduced, compact]);

  return (
    <canvas
      ref={ref}
      className={`hero-aurora${shown ? ' is-shown' : ''}`}
      data-profile={compact ? 'phone' : 'desktop'}
      aria-hidden="true"
    />
  );
}
