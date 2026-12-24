/* ============================================================
   DEMLX — The Fit
   The sign-in pages' visual: a model learning, literally. Grey samples of
   a hidden curve settle onto graph paper; a red curve starts flat and
   finds them by gradient descent (ten Gaussian features, momentum),
   leaving faint traces of the steps it took, while the hairline residuals
   from each point to the curve shrink with the loss. On wide screens the
   data then drifts and the curve learns again; on phones it fits once and
   stays still.

   Canvas 2D, no libraries, about 50 points and a 160-point curve. Pauses
   off screen and in hidden tabs; with reduced motion it draws the fitted
   result once. Colours come from the theme's CSS variables and follow it.
   ============================================================ */

export interface FitOptions {
  /** keep learning new data after each fit; otherwise fit once, then stop */
  loop?: boolean;
  points?: number;
  /** vertical centre of the plot, as a share of the height */
  centerY?: number;
  /** vertical half-span of the plot, as a share of the height */
  spanY?: number;
  /** horizontal margin, as a share of the width */
  marginX?: number;
  maxDpr?: number;
}

export interface FitHandle { destroy(): void }

const K = 10;                 // Gaussian features
const SIGMA = 0.085;
const CENTERS = Float32Array.from({ length: K }, (_, k) => k / (K - 1));
const M = 160;                // samples along the drawn curve
const ETA = 0.05;
const MU = 0.9;
const STEP_MS = 55;           // one descent step per 55 ms, eased between
const LEARN_STEPS = 110;
const APPEAR_MS = 1100;
const HOLD_MS = 3600;
const SHIFT_MS = 1600;
const GHOST_EVERY = 4;
const GHOSTS = 8;

function rng(seed: number) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function features(x: number, out: Float32Array, at: number) {
  for (let k = 0; k < K; k++) {
    const d = x - CENTERS[k];
    out[at + k] = Math.exp(-(d * d) / (2 * SIGMA * SIGMA));
  }
}

/** samples of a smooth hidden curve, with noise, y within about ±1 */
function sample(xs: Float32Array, rand: () => number): Float32Array {
  const f1 = 0.6 + rand() * 0.5, f2 = 1.4 + rand() * 0.8;
  const p1 = rand() * 6.283, p2 = rand() * 6.283, p3 = rand() * 6.283;
  const g = (x: number) => Math.sin(6.283 * f1 * x + p1) + 0.55 * Math.sin(6.283 * f2 * x + p2) + 0.25 * Math.sin(6.283 * 3.1 * x + p3);
  let peak = 0;
  for (let i = 0; i <= 200; i++) peak = Math.max(peak, Math.abs(g(i / 200)));
  const noise = () => { let u = 0; for (let i = 0; i < 6; i++) u += rand(); return u - 3; };
  return Float32Array.from(xs, x => (0.78 * g(x)) / peak + 0.09 * noise());
}

const easeOut = (t: number) => 1 - (1 - t) ** 3;
const easeInOut = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);
const clamp01 = (t: number) => Math.min(1, Math.max(0, t));

type Phase = 'appear' | 'learn' | 'hold' | 'shift' | 'still';

export function mountFit(canvas: HTMLCanvasElement | null, opts: FitOptions = {}): FitHandle | null {
  const ctx = canvas?.getContext('2d');
  if (!canvas || !ctx) return null;
  const el = canvas;
  const g = ctx;

  const n = opts.points ?? 48;
  const loop = opts.loop ?? false;
  const centerY = opts.centerY ?? 0.5;
  const spanY = opts.spanY ?? 0.26;
  const marginX = opts.marginX ?? 0.07;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const rand = rng(7);

  /* the data: fixed x, y that can drift to a new curve */
  const xs = Float32Array.from({ length: n }, (_, i) => (i + 0.5) / n + (rand() - 0.5) * (0.6 / n));
  let ys = sample(xs, rand);
  let fromYs = ys;
  let toYs = ys;
  const phi = new Float32Array(n * K);
  xs.forEach((x, i) => features(x, phi, i * K));
  const curvePhi = new Float32Array(M * K);
  for (let j = 0; j < M; j++) features(j / (M - 1), curvePhi, j * K);
  const delay = Float32Array.from(xs, () => rand());

  /* the model */
  const w = new Float32Array(K + 1);
  const prevW = new Float32Array(K + 1);
  const vel = new Float32Array(K + 1);
  const grad = new Float32Array(K + 1);
  const res = new Float32Array(n);

  const ghosts: Float32Array[] = [];
  let step = 0;

  function residuals(): number {
    let loss = 0;
    for (let i = 0; i < n; i++) {
      let y = w[K];
      for (let k = 0; k < K; k++) y += phi[i * K + k] * w[k];
      res[i] = y - ys[i];
      loss += res[i] * res[i];
    }
    return loss / n;
  }

  function descend() {
    residuals();
    grad.fill(0);
    for (let i = 0; i < n; i++) {
      const r = (2 * res[i]) / n;
      for (let k = 0; k < K; k++) grad[k] += r * phi[i * K + k];
      grad[K] += r;
    }
    prevW.set(w);
    for (let k = 0; k <= K; k++) { vel[k] = MU * vel[k] - ETA * grad[k]; w[k] += vel[k]; }
    step++;
  }

  function curveY(weights: Float32Array, out: Float32Array, blend?: { from: Float32Array; t: number }) {
    for (let j = 0; j < M; j++) {
      let y = 0, y0 = 0;
      for (let k = 0; k < K; k++) {
        y += curvePhi[j * K + k] * weights[k];
        if (blend) y0 += curvePhi[j * K + k] * blend.from[k];
      }
      y += weights[K];
      if (blend) { y0 += blend.from[K]; y = y0 + (y - y0) * blend.t; }
      out[j] = y;
    }
  }

  /* ---------- drawing ---------- */
  let width = 0, height = 0, dpr = 1;
  let colors = { red: '#ff0000', ink: '#9c9ca5', line: '#232327', glow: 0.35 };
  let paper: HTMLCanvasElement | null = null;
  const curve = new Float32Array(M);

  const sx = (x: number) => width * marginX + x * width * (1 - 2 * marginX);
  const sy = (y: number) => height * centerY - y * height * spanY;

  function readColors() {
    const cs = getComputedStyle(el);
    const light = document.documentElement.getAttribute('data-theme') === 'light';
    colors = {
      red: cs.getPropertyValue('--red').trim() || '#ff0000',
      ink: cs.getPropertyValue('--ink-3').trim() || '#818189',
      line: cs.getPropertyValue('--line').trim() || '#232327',
      glow: light ? 0.18 : 0.4,
    };
  }

  /* the graph paper, drawn once per size and theme */
  function drawPaper() {
    paper = document.createElement('canvas');
    paper.width = el.width; paper.height = el.height;
    const p = paper.getContext('2d');
    if (!p) return;
    p.scale(dpr, dpr);
    p.strokeStyle = colors.line;
    p.lineWidth = 1;
    const cols = 12;
    const left = sx(0), right = sx(1), top = sy(1.25), bottom = sy(-1.25);
    p.globalAlpha = 0.9;
    p.beginPath();
    for (let c = 0; c <= cols; c++) {
      const x = Math.round(left + ((right - left) * c) / cols) + 0.5;
      p.moveTo(x, top); p.lineTo(x, bottom);
    }
    for (let r = -2; r <= 2; r++) {
      const y = Math.round(sy(r * 0.5)) + 0.5;
      p.moveTo(left, y); p.lineTo(right, y);
    }
    p.stroke();
    /* the zero line, a little firmer */
    p.globalAlpha = 1;
    p.beginPath();
    const y0 = Math.round(sy(0)) + 0.5;
    p.moveTo(left, y0); p.lineTo(right, y0);
    p.stroke();
  }

  function resize() {
    const box = el.getBoundingClientRect();
    width = Math.max(1, box.width); height = Math.max(1, box.height);
    dpr = Math.min(window.devicePixelRatio || 1, opts.maxDpr ?? 2);
    el.width = Math.round(width * dpr); el.height = Math.round(height * dpr);
    drawPaper();
  }

  function strokeCurve(values: Float32Array, alpha: number, lineWidth: number, glow = 0) {
    g.globalAlpha = alpha;
    g.strokeStyle = colors.red;
    g.lineWidth = lineWidth;
    g.lineJoin = 'round';
    g.lineCap = 'round';
    if (glow) { g.shadowColor = colors.red; g.shadowBlur = glow; }
    g.beginPath();
    for (let j = 0; j < M; j++) {
      const x = sx(j / (M - 1)), y = sy(values[j]);
      if (j) g.lineTo(x, y); else g.moveTo(x, y);
    }
    g.stroke();
    g.shadowBlur = 0;
  }

  /** appear: 0..1 per point; residualAlpha: how strongly to show the misses */
  function render(appear: number, residualAlpha: number, ghostFade: number, curveAlpha: number) {
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, el.width, el.height);
    if (paper) { g.globalAlpha = 1; g.drawImage(paper, 0, 0); }
    g.setTransform(dpr, 0, 0, dpr, 0, 0);

    /* the steps it took */
    ghosts.forEach((ghost, i) => {
      const a = (0.05 + (0.14 * (i + 1)) / ghosts.length) * ghostFade;
      if (a > 0.004) strokeCurve(ghost, a, 1);
    });

    /* the residuals: point to curve, fading as the fit improves */
    if (residualAlpha > 0.01) {
      g.strokeStyle = colors.ink;
      g.lineWidth = 1;
      for (let i = 0; i < n; i++) {
        const show = clamp01((appear * 1.6) - delay[i] * 0.6);
        if (show <= 0) continue;
        const j = Math.round(xs[i] * (M - 1));
        const miss = Math.abs(curve[j] - ys[i]);
        g.globalAlpha = Math.min(0.55, miss * 1.3) * residualAlpha * show;
        g.beginPath();
        g.moveTo(sx(xs[i]), sy(ys[i]));
        g.lineTo(sx(xs[i]), sy(curve[j]));
        g.stroke();
      }
    }

    /* the samples */
    g.fillStyle = colors.ink;
    for (let i = 0; i < n; i++) {
      const show = easeOut(clamp01((appear * 1.6) - delay[i] * 0.6));
      if (show <= 0) continue;
      g.globalAlpha = 0.95 * show;
      g.beginPath();
      g.arc(sx(xs[i]), sy(ys[i]) + (1 - show) * 10, 2.3, 0, Math.PI * 2);
      g.fill();
    }

    /* the model */
    strokeCurve(curve, curveAlpha, 2, 14 * colors.glow);
    g.globalAlpha = 1;
  }

  /* ---------- time ---------- */
  let phase: Phase = 'appear';
  let phaseAt = 0;
  let stepAt = 0;
  let raf = 0;
  let running = false;
  let visible = true;
  let last = 0;

  function go(next: Phase, now: number) { phase = next; phaseAt = now; }

  function frame(now: number) {
    raf = 0;
    if (!last) last = now;
    /* a long gap (tab away, off screen) does not fast-forward the film */
    if (now - last > 250) { phaseAt += now - last; stepAt += now - last; }
    last = now;
    const t = now - phaseAt;

    if (phase === 'appear') {
      curveY(w, curve);
      render(clamp01(t / APPEAR_MS), 0, 0, 0.35 + 0.65 * clamp01(t / APPEAR_MS));
      if (t >= APPEAR_MS) { go('learn', now); stepAt = now; }
    } else if (phase === 'learn') {
      while (now - stepAt >= STEP_MS && step < LEARN_STEPS) {
        stepAt += STEP_MS;
        if (step % GHOST_EVERY === 0 && step < GHOST_EVERY * GHOSTS * 1.5) {
          const ghost = new Float32Array(M);
          curveY(w, ghost);
          ghosts.push(ghost);
          if (ghosts.length > GHOSTS) ghosts.shift();
        }
        descend();
      }
      curveY(w, curve, { from: prevW, t: easeInOut(clamp01((now - stepAt) / STEP_MS)) });
      const progress = step / LEARN_STEPS;
      render(1, 1 - 0.55 * progress, 1, 1);
      if (step >= LEARN_STEPS) go('hold', now);
    } else if (phase === 'hold') {
      curveY(w, curve);
      const fade = 1 - clamp01(t / HOLD_MS);
      render(1, 0.45 * (loop ? 1 : fade), easeOut(fade), 1);
      if (t >= HOLD_MS) {
        if (!loop) { ghosts.length = 0; go('still', now); render(1, 0, 0, 1); running = false; return; }
        ghosts.length = 0;
        fromYs = ys;
        toYs = sample(xs, Math.random);
        go('shift', now);
      }
    } else if (phase === 'shift') {
      const k = easeInOut(clamp01(t / SHIFT_MS));
      ys = Float32Array.from(fromYs, (y, i) => y + (toYs[i] - y) * k);
      curveY(w, curve);
      render(1, 0.45 + 0.55 * k, 0, 1);
      if (t >= SHIFT_MS) { ys = toYs; step = 0; vel.fill(0); go('learn', now); stepAt = now; }
    }
    if (running) raf = requestAnimationFrame(frame);
  }

  function play() {
    if (running || phase === 'still' || !visible || document.hidden) return;
    running = true;
    last = 0;
    raf = requestAnimationFrame(frame);
  }
  function pause() {
    running = false;
    if (raf) cancelAnimationFrame(raf);
    raf = 0;
  }

  function stillFrame() {
    if (phase !== 'still') {
      for (let s = 0; s < LEARN_STEPS * 2; s++) descend();
      phase = 'still';
    }
    curveY(w, curve);
    render(1, 0.3, 0, 1);
  }

  readColors();
  resize();
  if (reduced) stillFrame();
  else { phaseAt = performance.now(); play(); }

  const ro = new ResizeObserver(() => {
    resize();
    if (!running) { curveY(w, curve); render(1, phase === 'still' ? (reduced ? 0.3 : 0) : 0.45, 0, 1); }
  });
  ro.observe(el);

  const io = new IntersectionObserver(entries => {
    visible = entries.some(e => e.isIntersecting);
    if (visible) play(); else pause();
  });
  io.observe(el);

  const onVisibility = () => (document.hidden ? pause() : play());
  document.addEventListener('visibilitychange', onVisibility);

  const mo = new MutationObserver(() => {
    readColors();
    drawPaper();
    if (!running) { curveY(w, curve); render(1, reduced ? 0.3 : 0, 0, 1); }
  });
  mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

  return {
    destroy() {
      pause();
      ro.disconnect();
      io.disconnect();
      mo.disconnect();
      document.removeEventListener('visibilitychange', onVisibility);
    },
  };
}
