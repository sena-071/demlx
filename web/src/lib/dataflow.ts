/* ============================================================
   Data to Intelligence: the sign-in pages' visual.

   Raw data, scattered grey points, drifts in from the side of the page
   nearest the form. One by one the points are picked up by smooth stream
   curves (the pipelines), pulled into line and turned red, and delivered
   to the first layer of a small network. Every few arrivals a signal
   runs forward through the layers, lighting the nodes it reaches.
   Engineering on one side, learning on the other, one continuous motion.

   Plain 2D canvas with a perspective projection: no WebGL, no library, so
   it runs anywhere a canvas does, and costs a few hundred draw calls a
   frame. Slow by design. It holds still under reduced motion, pauses when
   it cannot be seen, slows down while the learner types, and drops its
   particle count if a device struggles. Colours come from the page's own
   tokens, so it follows the theme; mirrored, it follows Arabic.
   ============================================================ */

export type FlowMode = 'stage' | 'ambient';

export interface FlowOptions {
  /** stage: the wide composition beside the form; ambient: the phone background */
  mode: FlowMode;
  /** right to left: the data comes from the right */
  mirror: boolean;
}

export interface Flow {
  setMirror(mirror: boolean): void;
  /** quieter motion while the learner is typing */
  setCalm(calm: boolean): void;
  destroy(): void;
}

interface Scene {
  layers: number[];
  xs: number[];
  particles: number;
  dust: number;
  cloud: [number, number];
  yaw: number;
  swing: number;
  pitch: number;
  travel: [number, number];
  pulses: number;
  fps: number;
  maxDpr: number;
  frame: (w: number, h: number) => { cx: number; cy: number; scale: number };
}

const SCENES: Record<FlowMode, Scene> = {
  stage: {
    layers: [5, 7, 7, 4], xs: [0.05, 0.45, 0.85, 1.22],
    particles: 120, dust: 28, cloud: [-1.85, -1.0],
    yaw: -0.2, swing: 0.06, pitch: 0.1, travel: [7.5, 11.5], pulses: 5, fps: 60, maxDpr: 1.75,
    frame: (w, h) => ({ cx: w * 0.45, cy: h * 0.5, scale: Math.min(w * 0.28, h * 0.36) }),
  },
  ambient: {
    layers: [4, 5, 3], xs: [0.4, 0.85, 1.25],
    particles: 46, dust: 10, cloud: [-1.95, -1.05],
    yaw: -0.12, swing: 0.04, pitch: 0.08, travel: [6.5, 9.5], pulses: 3, fps: 30, maxDpr: 1.5,
    frame: (w, h) => ({ cx: w * 0.5, cy: h * 0.34, scale: Math.min(w * 0.27, h * 0.4) }),
  },
};

const D = 3.2;            // camera distance: the depth of the perspective
const ORIGIN_X = -0.3;    // the world point the camera turns around

type V3 = [number, number, number];
interface Node { p: V3; act: number; layer: number }
interface Link { a: number; b: number; w: number }
interface Stream { c: [V3, V3, V3, V3]; samples: V3[] }
interface Particle {
  home: V3; from: V3; k: number; size: number; seed: number;
  going: boolean; t0: number; T: number; goAt: number; born: number;
}
interface Dust { p: V3; size: number; seed: number; a: number }
interface Pulse { link: number; start: number; dur: number }

const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
const smooth = (a: number, b: number, v: number) => { const t = clamp01((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const easeInOut = (u: number) => (u < 0.5 ? 2 * u * u : 1 - ((-2 * u + 2) ** 2) / 2);

/* a seeded generator, so the composition is the same on every visit */
function seeded(seed: number) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function bezier(c: [V3, V3, V3, V3], u: number, out: V3): V3 {
  const v = 1 - u, a = v * v * v, b = 3 * v * v * u, d = 3 * v * u * u, e = u * u * u;
  out[0] = a * c[0][0] + b * c[1][0] + d * c[2][0] + e * c[3][0];
  out[1] = a * c[0][1] + b * c[1][1] + d * c[2][1] + e * c[3][1];
  out[2] = a * c[0][2] + b * c[1][2] + d * c[2][2] + e * c[3][2];
  return out;
}

/* a soft round sprite in one colour: drawn once, stamped many times */
function sprite(color: string, size: number, soft: boolean): HTMLCanvasElement {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const g = c.getContext('2d');
  if (!g) return c;
  const r = size / 2;
  const grad = g.createRadialGradient(r, r, 0, r, r, r);
  g.globalAlpha = 1;
  if (soft) {
    grad.addColorStop(0, color);
    grad.addColorStop(0.22, color);
    grad.addColorStop(1, 'transparent');
    g.fillStyle = grad;
    g.globalAlpha = 0.55;
    g.fillRect(0, 0, size, size);
    g.globalAlpha = 1;
    const core = g.createRadialGradient(r, r, 0, r, r, r * 0.4);
    core.addColorStop(0, color);
    core.addColorStop(1, 'transparent');
    g.fillStyle = core;
    g.fillRect(0, 0, size, size);
  } else {
    grad.addColorStop(0, color);
    grad.addColorStop(0.62, color);
    grad.addColorStop(1, 'transparent');
    g.fillStyle = grad;
    g.fillRect(0, 0, size, size);
  }
  return c;
}

function tokens() {
  const css = getComputedStyle(document.documentElement);
  const read = (name: string, fallback: string) => css.getPropertyValue(name).trim() || fallback;
  const light = document.documentElement.dataset.theme === 'light';
  return {
    light,
    red: read('--red', '#FF0000'),
    ink: read('--ink', light ? '#0A0A0B' : '#FFFFFF'),
    grey: read('--ink-3', light ? '#6A6A72' : '#818189'),
    wire: read('--line-strong', light ? '#8A8A92' : '#6C6C74'),
  };
}

export function mountFlow(canvas: HTMLCanvasElement | null, options: FlowOptions): Flow | null {
  const ctx = canvas?.getContext('2d');
  if (!canvas || !ctx) return null;
  const cv: HTMLCanvasElement = canvas;
  const g: CanvasRenderingContext2D = ctx;

  const scene = SCENES[options.mode];
  const rand = seeded(options.mode === 'stage' ? 20261224 : 7);
  let mirror = options.mirror;

  /* ---------- the network ---------- */
  const nodes: Node[] = [];
  const layerStart: number[] = [];
  scene.layers.forEach((n, l) => {
    layerStart.push(nodes.length);
    for (let i = 0; i < n; i++) {
      const v = n === 1 ? 0 : i / (n - 1) - 0.5;
      const span = 0.27 * (n - 1);
      nodes.push({
        p: [scene.xs[l] + (rand() - 0.5) * 0.06, v * span + (rand() - 0.5) * 0.05,
          -0.34 * Math.cos(v * Math.PI) + (l % 2 ? 0.12 : -0.06) + (rand() - 0.5) * 0.12],
        act: 0, layer: l,
      });
    }
  });
  /* sparse and layered, not a mesh: each node listens to the three
     nodes nearest it in the layer before, plus now and then a far one */
  const links: Link[] = [];
  for (let l = 1; l < scene.layers.length; l++) {
    const prev = scene.layers[l - 1], n = scene.layers[l];
    for (let j = 0; j < n; j++) {
      const b = layerStart[l] + j;
      const at = n === 1 ? (prev - 1) / 2 : (j / (n - 1)) * (prev - 1);
      const near = Array.from({ length: prev }, (_, i) => i).sort((x, y) => Math.abs(x - at) - Math.abs(y - at)).slice(0, 3);
      if (rand() < 0.35) near.push(Math.floor(rand() * prev));
      for (const i of new Set(near)) links.push({ a: layerStart[l - 1] + i, b, w: (rand() < 0.5 ? -1 : 1) * (0.3 + rand() * 0.7) });
    }
  }
  const inputs = scene.layers[0];

  /* ---------- the streams: from the raw cloud to each input ---------- */
  const [cx0, cx1] = scene.cloud;
  const streams: Stream[] = [];
  for (let k = 0; k < inputs; k++) {
    const node = nodes[k].p;
    const lane = (k - (inputs - 1) / 2) / Math.max(1, inputs - 1);
    const c: [V3, V3, V3, V3] = [
      [cx1 - 0.05, lane * 0.9 + (rand() - 0.5) * 0.2, (rand() - 0.5) * 0.5],
      [cx1 + 0.55, lane * 1.25 + (rand() - 0.5) * 0.3, (rand() - 0.5) * 0.4],
      [node[0] - 0.62, node[1] * 0.7 + (rand() - 0.5) * 0.25, node[2] * 0.6],
      [node[0], node[1], node[2]],
    ];
    const samples: V3[] = [];
    for (let i = 0; i <= 36; i++) samples.push(bezier(c, i / 36, [0, 0, 0]));
    streams.push({ c, samples });
  }

  /* ---------- raw data ---------- */
  const cloudPoint = (): V3 => {
    const gy = (rand() + rand() + rand() - 1.5) * 0.85;
    return [cx0 + rand() * (cx1 - cx0), gy, (rand() - 0.5) * 1.3];
  };
  let clock = 0;
  const particles: Particle[] = [];
  for (let i = 0; i < scene.particles; i++) {
    const T = scene.travel[0] + rand() * (scene.travel[1] - scene.travel[0]);
    const going = rand() < 0.55;
    const home = cloudPoint();
    particles.push({
      home, from: [home[0], home[1], home[2]], k: Math.floor(rand() * inputs),
      size: 0.8 + rand() * 1.1, seed: rand(),
      going, t0: going ? -rand() * T * 0.95 : 0, T, goAt: going ? 0 : rand() * 4, born: -10,
    });
  }
  const dust: Dust[] = [];
  for (let i = 0; i < scene.dust; i++) {
    dust.push({ p: [-2.3 + rand() * 4.1, (rand() - 0.5) * 2.5, (rand() - 0.5) * 2], size: 0.5 + rand() * 0.7, seed: rand(), a: 0.1 + rand() * 0.16 });
  }
  const pulses: Pulse[] = [];
  let arrivals = 0;
  let lastPass = -10;

  /* ---------- colours and sprites ---------- */
  let tk = tokens();
  let sp = makeSprites();
  function makeSprites() {
    return {
      grey: sprite(tk.grey, 16, false),
      red: sprite(tk.red, 16, false),
      ink: sprite(tk.ink, 16, false),
      halo: sprite(tk.red, 64, true),
    };
  }

  /* ---------- size ---------- */
  let w = 0, h = 0, dpr = 1, view = scene.frame(1, 1);
  function resize() {
    const r = cv.getBoundingClientRect();
    if (!r.width || !r.height) return;
    dpr = Math.min(window.devicePixelRatio || 1, scene.maxDpr);
    w = r.width; h = r.height;
    cv.width = Math.round(w * dpr);
    cv.height = Math.round(h * dpr);
    view = scene.frame(w, h);
  }

  /* ---------- projection ---------- */
  let cyaw = 1, syaw = 0, cpit = 1, spit = 0, lift = 0;
  const P = { x: 0, y: 0, s: 1, z: 0 };
  function project(x: number, y: number, z: number) {
    x -= ORIGIN_X;
    const x1 = x * cyaw - z * syaw;
    const z1 = x * syaw + z * cyaw;
    const y1 = y * cpit - z1 * spit;
    const z2 = y * spit + z1 * cpit;
    const s = D / (z2 + D);
    let sx = view.cx + x1 * s * view.scale;
    if (mirror) sx = w - sx;
    P.x = sx;
    P.y = view.cy + (y1 + lift) * s * view.scale;
    P.s = s;
    P.z = z2;
  }
  const depth = (z: number) => clamp01(0.62 - z * 0.42);

  /* ---------- time ---------- */
  let speed = 1, target = 1, began = performance.now();
  const tmp: V3 = [0, 0, 0];

  function step(dt: number) {
    speed += (target - speed) * Math.min(1, dt * 2.2);
    const d = dt * speed;
    clock += d;
    for (const n of nodes) n.act *= Math.exp(-d * 1.05);

    for (const p of particles) {
      if (!p.going) {
        if (clock >= p.goAt) {
          wander(p, clock);
          p.from[0] = tmp[0]; p.from[1] = tmp[1]; p.from[2] = tmp[2];
          p.going = true; p.t0 = clock;
        }
        continue;
      }
      if ((clock - p.t0) / p.T >= 1) {
        nodes[p.k].act = Math.min(1, nodes[p.k].act + 0.45);
        arrivals++;
        p.home = cloudPoint();
        p.k = Math.floor(rand() * inputs);
        p.going = false;
        p.goAt = clock + 0.6 + rand() * 3.4;
        p.born = clock;
      }
    }

    /* a forward pass every few arrivals: layer by layer, along the
       strongest links of the nodes that just fired */
    if (arrivals >= 4 && clock - lastPass > 2.2) {
      arrivals = 0;
      lastPass = clock;
      for (let l = 0; l < scene.layers.length - 1; l++) {
        const pool = links
          .map((lk, i) => ({ i, score: Math.abs(lk.w) * (0.3 + nodes[lk.a].act) * rand() }))
          .filter(x => nodes[links[x.i].a].layer === l)
          .sort((x, y) => y.score - x.score)
          .slice(0, scene.pulses);
        for (const x of pool) pulses.push({ link: x.i, start: clock + l * 0.95 + rand() * 0.18, dur: 0.95 });
      }
    }
    for (let i = pulses.length - 1; i >= 0; i--) {
      const q = pulses[i];
      if (clock > q.start + q.dur) {
        const b = nodes[links[q.link].b];
        b.act = Math.min(1, b.act + 0.5);
        pulses.splice(i, 1);
      }
    }
  }

  function wander(p: Particle, t: number) {
    const s = p.seed * 6.283;
    tmp[0] = p.home[0] + Math.sin(t * 0.21 + s) * 0.06;
    tmp[1] = p.home[1] + Math.cos(t * 0.17 + s * 1.3) * 0.05;
    tmp[2] = p.home[2] + Math.sin(t * 0.13 + s * 2.1) * 0.06;
  }

  /* ---------- drawing ---------- */
  function draw(now: number) {
    if (!w) return;
    const t = clock;
    const yaw = scene.yaw + Math.sin(t * 0.045) * scene.swing;
    const pitch = scene.pitch + Math.sin(t * 0.031 + 1) * 0.03;
    cyaw = Math.cos(yaw); syaw = Math.sin(yaw); cpit = Math.cos(pitch); spit = Math.sin(pitch);
    lift = Math.sin(t * 0.12) * 0.015;

    const intro = reduced ? 1 : smooth(0, 1, (now - began) / 1600);
    const glow: GlobalCompositeOperation = tk.light ? 'source-over' : 'lighter';
    const k = tk.light ? 1.25 : 1;

    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, w, h);
    g.lineCap = 'round';

    /* the pipelines: faint at the raw end, firmer near the model */
    g.strokeStyle = tk.red;
    g.lineWidth = 1.1;
    for (const st of streams) {
      for (let seg = 0; seg < 3; seg++) {
        g.globalAlpha = (tk.light ? 0.04 + seg * 0.06 : 0.08 + seg * 0.09) * intro;
        g.beginPath();
        for (let i = seg * 12; i <= seg * 12 + 12; i++) {
          const s = st.samples[i];
          project(s[0], s[1], s[2]);
          if (i === seg * 12) g.moveTo(P.x, P.y); else g.lineTo(P.x, P.y);
        }
        g.stroke();
      }
    }

    /* the connections, in a few alpha bands so each band is one stroke */
    const proj = nodes.map(n => { project(n.p[0], n.p[1], n.p[2]); return { x: P.x, y: P.y, s: P.s, z: P.z }; });
    g.strokeStyle = tk.wire;
    g.lineWidth = 0.75;
    for (let band = 0; band < 4; band++) {
      g.beginPath();
      let any = false;
      for (const lk of links) {
        const a = proj[lk.a], b = proj[lk.b];
        const alpha = (0.07 + Math.abs(lk.w) * 0.2) * depth((a.z + b.z) / 2 - 0.2);
        if (Math.min(3, Math.floor(alpha / 0.055)) !== band) continue;
        g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); any = true;
      }
      if (any) { g.globalAlpha = (band + 0.8) * 0.06 * k * intro; g.stroke(); }
    }

    /* dust: depth, nothing more */
    for (const d of dust) {
      const s = d.seed * 6.283;
      project(d.p[0] + Math.sin(t * 0.05 + s) * 0.08, d.p[1] + Math.cos(t * 0.04 + s) * 0.06, d.p[2]);
      const r = d.size * P.s;
      g.globalAlpha = d.a * depth(P.z) * intro;
      g.drawImage(sp.grey, P.x - r, P.y - r, r * 2, r * 2);
    }

    /* the data */
    for (const p of particles) {
      let u = 0, m = 0, a: number;
      if (p.going) {
        u = clamp01((t - p.t0) / p.T);
        const e = easeInOut(u);
        bezier(streams[p.k].c, e, tmp);
        const loose = (1 - smooth(0, 0.72, u)) ** 1.4;
        const s0 = streams[p.k].c[0];
        tmp[0] += (p.from[0] - s0[0]) * loose;
        tmp[1] += (p.from[1] - s0[1]) * loose;
        tmp[2] += (p.from[2] - s0[2]) * loose;
        m = smooth(0.18, 0.62, u);
        a = (0.5 + m * 0.42) * (1 - smooth(0.9, 1, u) * 0.6);
      } else {
        wander(p, t);
        a = 0.5 * smooth(0, 1.2, t - p.born);
      }
      project(tmp[0], tmp[1], tmp[2]);
      const r = (p.size + m * 0.5) * P.s;
      const alpha = a * (0.4 + depth(P.z) * 0.6) * intro;
      if (m < 0.98) { g.globalAlpha = alpha * (1 - m) * (tk.light ? 1 : 0.9); g.drawImage(sp.grey, P.x - r, P.y - r, r * 2, r * 2); }
      if (m > 0.02) {
        g.globalAlpha = alpha * m;
        g.drawImage(sp.red, P.x - r, P.y - r, r * 2, r * 2);
        if (m > 0.6 && !tk.light) {
          g.globalCompositeOperation = glow;
          g.globalAlpha = alpha * m * 0.16;
          g.drawImage(sp.halo, P.x - r * 5, P.y - r * 5, r * 10, r * 10);
          g.globalCompositeOperation = 'source-over';
        }
      }
    }

    /* signals moving through the network */
    g.globalCompositeOperation = glow;
    for (const q of pulses) {
      const u = (t - q.start) / q.dur;
      if (u < 0 || u > 1) continue;
      const lk = links[q.link];
      const a = proj[lk.a], b = proj[lk.b];
      const e = easeInOut(u);
      const x = a.x + (b.x - a.x) * e, y = a.y + (b.y - a.y) * e;
      const s = a.s + (b.s - a.s) * e;
      const fade = Math.sin(u * Math.PI);
      g.globalAlpha = 0.5 * fade * intro * (tk.light ? 0.4 : 1);
      g.drawImage(sp.halo, x - 9 * s, y - 9 * s, 18 * s, 18 * s);
      g.globalAlpha = 0.95 * fade * intro;
      g.drawImage(sp.red, x - 1.6 * s, y - 1.6 * s, 3.2 * s, 3.2 * s);
    }

    /* the nodes: grey when idle, lit in red when a signal arrives */
    nodes.forEach((n, i) => {
      const q = proj[i];
      const out = n.layer === scene.layers.length - 1;
      const base = (out ? 3.1 : 2.5) * q.s;
      const dep = 0.45 + depth(q.z) * 0.55;
      g.globalCompositeOperation = glow;
      g.globalAlpha = (0.06 + n.act * 0.5) * dep * intro * (tk.light ? 0.3 : 1);
      const hr = base * (5 + n.act * 3);
      g.drawImage(sp.halo, q.x - hr, q.y - hr, hr * 2, hr * 2);
      g.globalCompositeOperation = 'source-over';
      g.globalAlpha = (0.72 - n.act * 0.4) * dep * intro;
      g.drawImage(sp.ink, q.x - base, q.y - base, base * 2, base * 2);
      if (n.act > 0.02) {
        g.globalAlpha = Math.min(1, n.act * 1.3) * dep * intro;
        g.drawImage(sp.red, q.x - base, q.y - base, base * 2, base * 2);
      }
    });
    g.globalCompositeOperation = 'source-over';
    g.globalAlpha = 1;
  }

  /* ---------- the loop ---------- */
  const motionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  let reduced = motionQuery.matches;
  let raf = 0, last = 0, lastDraw = 0, seen = true, frames = 0, cost = 0, lowered = false;
  let minGap = 1000 / scene.fps - 2;

  function frame(now: number) {
    raf = requestAnimationFrame(frame);
    const dt = Math.min(0.05, (now - last) / 1000 || 0);
    last = now;
    step(dt);
    if (now - lastDraw < minGap) return;
    lastDraw = now;
    const t0 = performance.now();
    draw(now);
    /* a slow device: fewer points, half the frame rate, once */
    if (!lowered && ++frames > 90) {
      cost = cost * 0.9 + (performance.now() - t0) * 0.1;
      if (frames > 150 && cost > 7) {
        lowered = true;
        particles.length = Math.floor(particles.length * 0.6);
        dust.length = Math.floor(dust.length * 0.5);
        minGap = 1000 / 30 - 2;
      }
    }
  }
  function run() {
    const should = seen && !document.hidden && !reduced;
    if (should && !raf) { last = performance.now(); raf = requestAnimationFrame(frame); }
    if (!should && raf) { cancelAnimationFrame(raf); raf = 0; }
  }
  /* reduced motion: one composed frame, the network half lit */
  function still() {
    if (!reduced) return;
    clock = 14;
    nodes.forEach((n, i) => { n.act = i % 3 === 0 ? 0.55 : 0; });
    draw(performance.now());
  }

  resize();
  if (reduced) still(); else run();

  const io = new IntersectionObserver(entries => { seen = entries[0]?.isIntersecting ?? true; run(); });
  io.observe(cv);
  const onVisibility = () => run();
  document.addEventListener('visibilitychange', onVisibility);
  let lastWidth = w;
  const ro = new ResizeObserver(() => {
    /* phones: a keyboard changes the height, never the drawing */
    const r = cv.getBoundingClientRect();
    if (options.mode === 'ambient' && Math.abs(r.width - lastWidth) < 1 && cv.width) return;
    lastWidth = r.width;
    resize();
    if (!raf) { if (reduced) still(); else draw(performance.now()); }
  });
  ro.observe(cv);
  const onMotion = () => { reduced = motionQuery.matches; began = performance.now() - 2000; if (reduced) { run(); still(); } else run(); };
  motionQuery.addEventListener('change', onMotion);
  const mo = new MutationObserver(() => {
    tk = tokens();
    sp = makeSprites();
    if (!raf) { if (reduced) still(); else draw(performance.now()); }
  });
  mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

  return {
    setMirror(next) {
      mirror = next;
      if (!raf) { if (reduced) still(); else draw(performance.now()); }
    },
    setCalm(calm) { target = calm ? 0.35 : 1; },
    destroy() {
      cancelAnimationFrame(raf); raf = 0;
      io.disconnect(); ro.disconnect(); mo.disconnect();
      document.removeEventListener('visibilitychange', onVisibility);
      motionQuery.removeEventListener('change', onMotion);
    },
  };
}
