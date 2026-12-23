import { useEffect, useRef, useState } from 'react';
import { useReducedMotion } from '@/hooks/useMediaQuery';

/* ============================================================
   DEMLX — the hero's aurora (HeroBackdrop.tsx)
   Curtains of red light hanging from the top of the hero: each a bright
   core with a long soft glow, swaying sideways, drifting, and passing in
   and out of focus (a sharp streak one moment, a broad soft band the
   next), fading out as they fall towards the title. Our own drawing, in
   the brand red: a small WebGL shader, a few lines of maths per curtain.

   Two settings, chosen by the screen:
   - phones: the aurora is the hero's visual, vivid, the curtains reaching
     down behind the title;
   - larger screens: softer and slower, leaning across the upper corners
     behind the copy and the 3D scene, never competing with the scene.
   On both, the light is held back behind the title, so its red words
   stay clear.

   Cost: one WebGL canvas, one full-screen triangle; the shader runs per
   pixel of a canvas drawn at half the device's pixels (the light is soft
   and needs no more), 30 frames a second on a phone and 24 on a larger
   screen, only while it is on screen and the tab is visible. Under
   reduced motion one still frame is drawn. Without WebGL, or if the GPU
   drops the context, the CSS glow behind it is the picture.
   ============================================================ */

interface Curtain {
  /** where it hangs, as a share of the width, and how far that drifts */
  x: number; drift: number;
  /** how far it sways, and how much of a bend runs down it (1: one full S; under 1: a gentle arc) */
  sway: number; waves: number; speed: number;
  /** its core's half-width (share of the width) and how much that breathes in and out of focus */
  width: number; focus: number;
  /** how far down it reaches (share of the height), and its strength */
  length: number; strength: number;
  phase: number;
}

interface Profile {
  curtains: Curtain[];
  fps: number;
  /** canvas pixels per device pixel, and the most device pixels per CSS pixel counted */
  scale: number; maxDpr: number;
  /** overall strength; how far the curtains lean (x shift per unit of height); how fast time runs */
  gain: number; lean: number; tempo: number;
  /** how much of the light is held back behind the title */
  hold: number;
}

/* Phones: four curtains, two at the edges, two further in, one of them
   usually a thin bright streak. */
const PHONE: Profile = {
  fps: 30, scale: 0.5, maxDpr: 2, gain: 1, lean: 0.06, tempo: 1, hold: 0.78,
  curtains: [
    { x: 0.08, drift: 0.07, sway: 0.09, waves: 0.7, speed: 0.5, width: 0.04, focus: 0.55, length: 0.66, strength: 1, phase: 0 },
    { x: 0.38, drift: 0.1, sway: 0.06, waves: 0.9, speed: 0.62, width: 0.012, focus: 0.85, length: 0.5, strength: 0.9, phase: 1.9 },
    { x: 0.72, drift: 0.08, sway: 0.1, waves: 0.6, speed: 0.45, width: 0.05, focus: 0.5, length: 0.7, strength: 1, phase: 3.7 },
    { x: 0.97, drift: 0.04, sway: 0.06, waves: 0.8, speed: 0.58, width: 0.028, focus: 0.7, length: 0.55, strength: 0.75, phase: 5.2 },
  ],
};

/* Larger screens: three softer curtains leaning across the upper corners, about
   half the phones' strength: clearly there, never as bright as the title. */
const DESKTOP: Profile = {
  fps: 24, scale: 0.5, maxDpr: 1, gain: 0.6, lean: 0.55, tempo: 0.6, hold: 0.72,
  curtains: [
    { x: 0.06, drift: 0.04, sway: 0.05, waves: 0.6, speed: 0.4, width: 0.05, focus: 0.5, length: 0.6, strength: 1, phase: 0.6 },
    { x: 0.62, drift: 0.05, sway: 0.06, waves: 0.5, speed: 0.35, width: 0.06, focus: 0.45, length: 0.62, strength: 0.9, phase: 2.8 },
    { x: 0.86, drift: 0.04, sway: 0.04, waves: 0.7, speed: 0.45, width: 0.02, focus: 0.7, length: 0.42, strength: 0.7, phase: 4.6 },
  ],
};

const n = (v: number) => (Number.isInteger(v) ? `${v}.0` : `${v}`);

/** the fragment shader for one profile: its curtains written out, so the GPU runs straight-line code */
function fragmentSource(p: Profile): string {
  const curtains = p.curtains.map(c => `
  {
    float base = ${n(c.x)} + ${n(c.drift)} * sin(t * 0.22 + ${n(c.phase)});
    float cx = base + ${n(c.sway)} * sin(q.y * ${n(c.waves)} * 3.1416 + t * ${n(c.speed)} + ${n(c.phase)})
                    + ${n(c.sway)} * 0.2 * sin(q.y * ${n(c.waves)} * 6.0 - t * ${n(c.speed)} * 1.3 + ${n(c.phase)} * 1.7);
    float w = ${n(c.width)} * (1.0 + ${n(c.focus)} * sin(t * 0.37 + ${n(c.phase)} * 2.1));
    float d = abs(q.x - cx);
    float len = ${n(c.length)} + 0.1 * sin(t * 0.29 + ${n(c.phase)});
    float fall = 1.0 - smoothstep(len - 0.3, len + 0.08, q.y);
    float shimmer = 0.86 + 0.14 * sin(q.y * 4.0 - t * 0.9 + ${n(c.phase)} * 3.0);
    float sharp = 0.016 / max(w, 0.006);
    I += ${n(c.strength)} * fall * shimmer * (exp(-(d * d) / (w * w)) * (0.55 + 0.45 * min(sharp, 1.4)) + exp(-d / (w * 3.6)) * 0.32);
  }`).join('');
  return `precision mediump float;
varying vec2 vUv;
uniform float uTime;
uniform float uGain;
uniform float uMirror;
uniform vec4 uHold;
uniform float uHoldAmount;
void main() {
  float t = uTime;
  vec2 uv = vUv;
  if (uMirror > 0.5) uv.x = 1.0 - uv.x;
  // the curtains lean: further down, further along
  vec2 q = vec2(uv.x - uv.y * ${n(p.lean)}, uv.y);
  float I = 0.0;${curtains}
  // they come in under the bar at the top
  I *= smoothstep(0.0, 0.07, uv.y);
  // held back behind the title (uHold: its middle and half-size, as shares of the layer)
  vec2 h = (vUv - uHold.xy) / max(uHold.zw, vec2(0.001));
  I *= 1.0 - uHoldAmount * (1.0 - smoothstep(0.55, 1.05, length(h)));
  I *= uGain;
  // light, not paint: the red saturates softly, the brightest cores warm a little
  float a = 1.0 - exp(-I * 1.5);
  vec3 col = vec3(1.0, 0.0, 0.0) * a + vec3(0.0, 0.16, 0.1) * a * smoothstep(0.55, 0.95, a);
  gl_FragColor = vec4(min(col, vec3(a)), a);
}`;
}

const VERTEX = `attribute vec2 aPos;
varying vec2 vUv;
void main() {
  vUv = vec2(aPos.x * 0.5 + 0.5, 0.5 - aPos.y * 0.5);
  gl_Position = vec4(aPos, 0.0, 1.0);
}`;

export default function HeroAurora({ compact }: { compact: boolean }) {
  const reduced = useReducedMotion();
  const ref = useRef<HTMLCanvasElement>(null);
  const clock = useRef(20); // seconds of motion so far
  const [shown, setShown] = useState(false);

  useEffect(() => {
    const canvas = ref.current;
    if (!canvas) return;
    const profile = compact ? PHONE : DESKTOP;
    const frameMs = 1000 / profile.fps;
    const title = canvas.closest('.hero')?.querySelector<HTMLElement>('.display-hero') ?? null;
    const root = document.documentElement;

    let gl: WebGLRenderingContext | null = null;
    let uniforms: Record<string, WebGLUniformLocation | null> = {};
    let raf = 0;
    let last = 0;
    let onScreen = true;
    let lost = false;
    const moving = !reduced;

    const init = (): boolean => {
      gl = canvas.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, stencil: false, preserveDrawingBuffer: true, powerPreference: 'low-power' });
      if (!gl) return false;
      const compile = (type: number, src: string) => {
        const s = gl!.createShader(type)!;
        gl!.shaderSource(s, src);
        gl!.compileShader(s);
        return gl!.getShaderParameter(s, gl!.COMPILE_STATUS) ? s : null;
      };
      const vs = compile(gl.VERTEX_SHADER, VERTEX);
      const fs = compile(gl.FRAGMENT_SHADER, fragmentSource(profile));
      if (!vs || !fs) return false;
      const prog = gl.createProgram()!;
      gl.attachShader(prog, vs);
      gl.attachShader(prog, fs);
      gl.linkProgram(prog);
      if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return false;
      gl.useProgram(prog);
      const buf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, buf);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
      const loc = gl.getAttribLocation(prog, 'aPos');
      gl.enableVertexAttribArray(loc);
      gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
      uniforms = Object.fromEntries(['uTime', 'uGain', 'uMirror', 'uHold', 'uHoldAmount'].map(u => [u, gl!.getUniformLocation(prog, u)]));
      return true;
    };

    const size = () => {
      if (!gl) return;
      const dpr = Math.min(window.devicePixelRatio || 1, profile.maxDpr);
      canvas.width = Math.max(1, Math.round(canvas.clientWidth * dpr * profile.scale));
      canvas.height = Math.max(1, Math.round(canvas.clientHeight * dpr * profile.scale));
      gl.viewport(0, 0, canvas.width, canvas.height);
      const c = canvas.getBoundingClientRect();
      const r = title?.getBoundingClientRect();
      if (r && r.width && c.width && c.height) {
        gl.uniform4f(uniforms.uHold, (r.left + r.width / 2 - c.left) / c.width, (r.top + r.height / 2 - c.top) / c.height,
          (r.width * 0.6) / c.width, (r.height * 0.72) / c.height);
        gl.uniform1f(uniforms.uHoldAmount, profile.hold);
      } else {
        gl.uniform1f(uniforms.uHoldAmount, 0);
      }
    };

    const draw = () => {
      if (!gl || lost) return;
      // light pages: the same light, softer, so the page stays white
      gl.uniform1f(uniforms.uGain, profile.gain * (root.dataset.theme === 'light' ? 0.42 : 1));
      gl.uniform1f(uniforms.uMirror, root.dir === 'rtl' ? 1 : 0);
      gl.uniform1f(uniforms.uTime, clock.current * profile.tempo);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    };

    const frame = (now: number) => {
      raf = 0;
      if (!moving || !onScreen || document.hidden || lost) return;
      if (now - last >= frameMs) {
        clock.current += Math.min(0.1, (now - (last || now)) / 1000);
        last = now;
        draw();
      }
      raf = requestAnimationFrame(frame);
    };
    const start = () => {
      if (!moving || raf || !onScreen || document.hidden || lost) return;
      last = 0;
      raf = requestAnimationFrame(frame);
    };
    const stop = () => { if (raf) cancelAnimationFrame(raf); raf = 0; };

    if (!init()) return; // no WebGL: the CSS glow is the picture
    size();
    draw();
    setShown(true);
    start();

    const onLost = (e: Event) => { e.preventDefault(); lost = true; stop(); setShown(false); };
    const onRestored = () => { lost = false; if (init()) { size(); draw(); setShown(true); start(); } };
    canvas.addEventListener('webglcontextlost', onLost);
    canvas.addEventListener('webglcontextrestored', onRestored);
    const ro = new ResizeObserver(() => { size(); draw(); });
    ro.observe(canvas);
    if (title) ro.observe(title);
    const io = new IntersectionObserver(([entry]) => {
      onScreen = entry.isIntersecting;
      if (onScreen) start(); else stop();
    });
    io.observe(canvas);
    const onVisibility = () => { if (document.hidden) stop(); else start(); };
    document.addEventListener('visibilitychange', onVisibility);
    const pageWatch = new MutationObserver(() => { size(); draw(); });
    pageWatch.observe(root, { attributes: true, attributeFilter: ['data-theme', 'dir', 'lang'] });

    return () => {
      stop();
      ro.disconnect();
      io.disconnect();
      pageWatch.disconnect();
      document.removeEventListener('visibilitychange', onVisibility);
      canvas.removeEventListener('webglcontextlost', onLost);
      canvas.removeEventListener('webglcontextrestored', onRestored);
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
