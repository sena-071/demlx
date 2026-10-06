/* ============================================================
   DEMLX — The Descent
   Scattered points fall, gather into streams, and resolve into one core.
   Canvas 2D, no libraries. Pauses off screen and in hidden tabs, and
   renders a single composed frame when motion is reduced.
   ============================================================ */

export interface DescentOptions {
  /** 'right' on wide layouts, or 'center' */
  anchor?: 'right' | 'center';
  density?: number;
  /** share of the width the core sits at */
  x?: number;
  /** how wide the fall is, as a share of the width */
  spreadK?: number;
  /** width above which the tall composition is used; lower it for a narrow stage */
  wideAt?: number;
}

export interface DescentHandle {
  refresh(): void;
  destroy(): void;
}

interface Particle {
  lane: number; sx: number; y: number; v: number;
  s: number; j: number; ph: number; z: number;
}

export function mountDescent(canvas: HTMLCanvasElement | null, opts: DescentOptions = {}): DescentHandle | null {
  if (!canvas) return null;
  const ctx = canvas.getContext('2d', { alpha: true });
  if (!ctx) return null;

  const host = (canvas.closest('[data-descent-host]') ?? canvas.parentElement) as HTMLElement;
  const RMQ = matchMedia('(prefers-reduced-motion: reduce)');
  const anchor = opts.anchor ?? 'right';
  const density = opts.density ?? 1;
  const anchorX = opts.x ?? 0.72;
  const spreadK = opts.spreadK ?? 0.23;
  const wideAt = opts.wideAt ?? 760;

  let W = 0, H = 0, cx = 0, cy = 0, top = 0, spread = 0, wide = true;
  let parts: Particle[] = [];
  let raf: number | null = null;
  let last = 0, clock = 0, onScreen = true;
  let dot = '255,255,255', glow = 0.9, dark = true;
  let mx = -9999, my = -9999, offX = 0, offY = 0, tOffX = 0, tOffY = 0, boost = 0, tBoost = 0;

  const rnd = ((seed: number) => () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296)(20260922);
  const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));
  const smooth = (e0: number, e1: number, t: number) => {
    const x = clamp((t - e0) / (e1 - e0), 0, 1);
    return x * x * (3 - 2 * x);
  };

  function readTheme() {
    const cs = getComputedStyle(document.documentElement);
    dot = (cs.getPropertyValue('--dot-rgb') || '255,255,255').trim();
    glow = parseFloat(cs.getPropertyValue('--dot-glow')) || 0.9;
    dark = document.documentElement.dataset.theme !== 'light';
  }

  function spawn(p: Particle, seeded: boolean) {
    p.lane = Math.floor(rnd() * 3) - 1;
    p.sx = cx + (rnd() * 2 - 1) * spread * 1.3;
    p.y = seeded ? top + rnd() * (cy - top) : top - rnd() * H * 0.3;
    p.v = 15 + rnd() * 28;
    p.s = 0.55 + rnd() * 1.25;
    p.j = rnd() * 2 - 1;
    p.ph = rnd() * Math.PI * 2;
    p.z = 0.4 + rnd() * 0.6;
  }

  function layout() {
    const r = canvas!.getBoundingClientRect();
    W = Math.max(1, r.width); H = Math.max(1, r.height);
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    canvas!.width = Math.round(W * dpr);
    canvas!.height = Math.round(H * dpr);
    ctx!.setTransform(dpr, 0, 0, dpr, 0, 0);

    wide = W > wideAt;
    cx = wide && anchor === 'right' ? W * anchorX : W * 0.5;
    cy = wide ? H * 0.78 : H - 74;
    top = wide ? -12 : H - 320;
    spread = wide ? Math.min(W * spreadK, 300) : Math.min(W * 0.4, 190);

    const count = Math.round((wide ? Math.min(210, W * 0.16) : 96) * density);
    parts = Array.from({ length: count }, () => {
      const p = {} as Particle;
      spawn(p, true);
      return p;
    });
  }

  function core() {
    const breathe = RMQ.matches ? 0 : (Math.sin(clock * 1.25) * 0.5 + 0.5);
    const R = (wide ? 108 : 82) * (1 + boost * 0.16);
    let g = ctx!.createRadialGradient(cx, cy, 0, cx, cy, R);
    g.addColorStop(0, `rgba(255,0,0,${(0.4 + breathe * 0.09 + boost * 0.14) * glow})`);
    g.addColorStop(0.36, `rgba(255,0,0,${(0.13 + boost * 0.05) * glow})`);
    g.addColorStop(1, 'rgba(255,0,0,0)');
    ctx!.fillStyle = g;
    ctx!.beginPath(); ctx!.arc(cx, cy, R, 0, Math.PI * 2); ctx!.fill();

    ctx!.lineWidth = 1;
    ctx!.strokeStyle = `rgba(255,0,0,${0.5 * glow + boost * 0.2})`;
    ctx!.beginPath();
    ctx!.ellipse(cx, cy, (wide ? 62 : 46) * (1 + boost * 0.07), wide ? 10 : 8, 0, 0, Math.PI * 2);
    ctx!.stroke();
    ctx!.strokeStyle = `rgba(255,0,0,${0.18 * glow})`;
    ctx!.beginPath();
    ctx!.ellipse(cx, cy, wide ? 100 : 76, wide ? 16 : 13, 0, 0, Math.PI * 2);
    ctx!.stroke();

    g = ctx!.createRadialGradient(cx, cy, 0, cx, cy, 9 + boost * 3);
    g.addColorStop(0, 'rgba(255,255,255,1)');
    g.addColorStop(0.45, 'rgba(255,58,58,.95)');
    g.addColorStop(1, 'rgba(255,0,0,0)');
    ctx!.fillStyle = g;
    ctx!.beginPath(); ctx!.arc(cx, cy, 9 + boost * 3, 0, Math.PI * 2); ctx!.fill();
  }

  function draw(dt: number, still: boolean) {
    ctx!.clearRect(0, 0, W, H);
    offX += (tOffX - offX) * 0.06;
    offY += (tOffY - offY) * 0.06;
    boost += (tBoost - boost) * 0.08;
    ctx!.globalCompositeOperation = dark ? 'lighter' : 'source-over';
    ctx!.lineCap = 'round';
    const span = cy - top;

    for (const p of parts) {
      if (!still) {
        const t0 = clamp((p.y - top) / span, 0, 1);
        p.y += p.v * (1 + t0 * 1.05) * dt;
        if (p.y >= cy - 2) { spawn(p, false); continue; }
      }
      const t = clamp((p.y - top) / span, 0, 1);
      const lane = cx + p.lane * spread * 0.3 * (1 - smooth(0.52, 1, t));
      const pull = smooth(0.14, 0.56, t);
      const jitter = p.j * 15 * Math.pow(1 - t, 2) + Math.sin(clock * 0.85 + p.ph) * 2.1 * (1 - t);
      let x = p.sx + (lane - p.sx) * pull + jitter * (1 - pull * 0.6) + offX * p.z;
      let y = p.y + offY * p.z * 0.6;

      const dx = x - mx, dy = y - my, d2 = dx * dx + dy * dy;
      if (d2 < 8100) {
        const d = Math.sqrt(d2) || 1, f = (90 - d) / 90;
        x += (dx / d) * f * 17; y += (dy / d) * f * 9;
      }

      const a = (0.16 + 0.6 * t) * smooth(0, 0.08, t) * (1 - smooth(0.94, 1, t)) * (0.7 + 0.3 * p.z) * (dark ? 1 : 1.5);
      const red = smooth(0.62, 0.98, t);
      let col = dot;
      if (red > 0.02) {
        const base = parseInt(dot, 10);
        col = dark
          ? `255,${Math.round(base * (1 - red))},${Math.round(base * (1 - red))}`
          : `${Math.round(26 + 229 * red)},${Math.round(26 * (1 - red))},${Math.round(30 * (1 - red))}`;
      }
      const lw = p.s * (1.1 + t * 0.45) * (dark ? 1 : 1.3);
      const tail = still ? 0 : clamp(p.v * (1 + t) * t * 0.07, 0, 6);
      ctx!.strokeStyle = `rgba(${col},${a})`;
      ctx!.lineWidth = lw;
      ctx!.beginPath(); ctx!.moveTo(x, y - tail); ctx!.lineTo(x, y + 0.01); ctx!.stroke();
      if (dark && p.z > 0.82 && t > 0.05) {
        ctx!.fillStyle = `rgba(${col},${a * 0.15})`;
        ctx!.beginPath(); ctx!.arc(x, y, lw * 3, 0, Math.PI * 2); ctx!.fill();
      }
    }
    ctx!.globalCompositeOperation = 'source-over';
    core();
  }

  function loop(now: number) {
    const dt = Math.min(0.05, (now - (last || now)) / 1000);
    last = now; clock += dt;
    draw(dt, false);
    raf = (onScreen && !document.hidden && !RMQ.matches) ? requestAnimationFrame(loop) : null;
    if (!raf) last = 0;
  }
  function run() { if (!raf && onScreen && !document.hidden && !RMQ.matches) raf = requestAnimationFrame(loop); }
  function stillFrame() {
    for (const p of parts) p.y = top + rnd() * (cy - top) * 0.98;
    draw(0, true);
  }
  function refresh() {
    readTheme(); layout();
    if (RMQ.matches) stillFrame();
    else { draw(0, true); run(); }
  }

  const onPointerMove = (e: PointerEvent) => {
    if (e.pointerType !== 'mouse') return;
    const r = canvas!.getBoundingClientRect();
    mx = e.clientX - r.left; my = e.clientY - r.top;
    tOffX = (mx / W - 0.5) * -13;
    tOffY = (my / H - 0.5) * -9;
    tBoost = Math.hypot(mx - cx, my - cy) < 92 ? 1 : 0;
  };
  const onPointerLeave = () => { mx = my = -9999; tOffX = tOffY = 0; tBoost = 0; };
  const onTheme = () => { readTheme(); if (RMQ.matches || !raf) draw(0, true); };

  host.addEventListener('pointermove', onPointerMove);
  host.addEventListener('pointerleave', onPointerLeave);

  const seen = new IntersectionObserver(([e]) => { onScreen = e.isIntersecting; if (onScreen) run(); });
  seen.observe(host);
  document.addEventListener('visibilitychange', run);
  document.addEventListener('demlx:theme', onTheme);

  let resizeTimer: number | undefined;
  const sizing = new ResizeObserver(() => {
    clearTimeout(resizeTimer);
    resizeTimer = window.setTimeout(refresh, 110);
  });
  sizing.observe(canvas);
  RMQ.addEventListener('change', refresh);
  refresh();

  return {
    refresh,
    destroy() {
      if (raf) cancelAnimationFrame(raf);
      raf = null;
      clearTimeout(resizeTimer);
      seen.disconnect();
      sizing.disconnect();
      host.removeEventListener('pointermove', onPointerMove);
      host.removeEventListener('pointerleave', onPointerLeave);
      document.removeEventListener('visibilitychange', run);
      document.removeEventListener('demlx:theme', onTheme);
      RMQ.removeEventListener('change', refresh);
    },
  };
}
