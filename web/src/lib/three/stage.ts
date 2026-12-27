/* ============================================================
   DEMLX — the shared WebGL stage for the site's 3D scenes
   (lib/three/authSculpture.ts, lib/three/heroNetwork.ts).

   What every scene gets from here, so none of them can forget it:
     - a transparent renderer: the page's own background shows through,
       there is never a panel behind a scene
     - a pixel ratio capped per scene, and lowered on a slow device; if
       even that is too slow the scene asks to be replaced by its still
     - no frames at all while the canvas is off screen or the tab hidden
     - one requestAnimationFrame loop, stopped and fully disposed on
       unmount: geometries, materials, textures, the renderer, and the GL
       context itself, so returning to a page never leaks GPU memory
   Scenes are loaded with dynamic import() only where they are shown;
   nothing of three.js is in the main bundle.
   ============================================================ */
import {
  ACESFilmicToneMapping, CanvasTexture, Material, Mesh, Object3D, PerspectiveCamera, Points, LineSegments, Scene,
  SRGBColorSpace, Texture, WebGLRenderer,
} from 'three';

/** A soft round sprite: the glow of a nucleus, a neuron or a pulse. */
export function softDot(): CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d')!;
  const grad = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  grad.addColorStop(0, 'rgba(255,255,255,1)');
  grad.addColorStop(0.25, 'rgba(255,255,255,0.55)');
  grad.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grad;
  g.fillRect(0, 0, 128, 128);
  return new CanvasTexture(c);
}

export interface StageOptions {
  fov: number;
  near?: number;
  far?: number;
  /** the highest device pixel ratio worth drawing at */
  maxDpr: number;
  /** frames per second to aim for; the loop skips frames above it */
  fps?: number;
  /** called when the device cannot keep up even at a pixel ratio of 1 */
  onSlow?: () => void;
}

export interface Stage {
  renderer: WebGLRenderer;
  scene: Scene;
  camera: PerspectiveCamera;
  /** the frame callback: seconds since start, and since the last frame */
  onFrame(fn: (t: number, dt: number) => void): void;
  onResize(fn: (w: number, h: number) => void): void;
  start(): void;
  destroy(): void;
}

function disposeTree(root: Object3D) {
  root.traverse(o => {
    const m = o as Mesh | Points | LineSegments;
    if ('geometry' in m && m.geometry) m.geometry.dispose();
    const mats = ('material' in m && m.material) ? (Array.isArray(m.material) ? m.material : [m.material]) : [];
    for (const mat of mats as Material[]) {
      for (const value of Object.values(mat)) if (value instanceof Texture) value.dispose();
      mat.dispose();
    }
  });
}

export function createStage(canvas: HTMLCanvasElement, opts: StageOptions): Stage {
  const renderer = new WebGLRenderer({
    canvas, alpha: true, antialias: true, powerPreference: 'low-power', premultipliedAlpha: true,
  });
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = SRGBColorSpace;
  renderer.toneMapping = ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;

  const scene = new Scene();
  const camera = new PerspectiveCamera(opts.fov, 1, opts.near ?? 0.1, opts.far ?? 60);
  let dpr = Math.min(window.devicePixelRatio || 1, opts.maxDpr);
  renderer.setPixelRatio(dpr);

  const frames: ((t: number, dt: number) => void)[] = [];
  const resizers: ((w: number, h: number) => void)[] = [];
  let raf = 0;
  let running = false;
  let visible = true;
  let onScreen = true;
  let last = 0;
  let clock = 0;
  const minStep = 1000 / (opts.fps ?? 60) - 1;

  /* adaptive quality: the average frame time over windows of about two
     seconds (at least 20 frames), so a slow device - or two scenes
     sharing one - is caught in seconds whatever its frame rate */
  let sampleSum = 0;
  let sampleCount = 0;
  let lowered = false;
  let gaveUp = false;

  const size = () => {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    for (const fn of resizers) fn(w, h);
  };

  const loop = (now: number) => {
    raf = requestAnimationFrame(loop);
    if (last && now - last < minStep) return;
    const dt = last ? Math.min(0.1, (now - last) / 1000) : 0;
    /* a lone long frame (compiling a scene, the page busy for a moment) is
       a hiccup, not a slow device: only ordinary frames are counted */
    if (last && now - last < 250) {
      sampleSum += now - last;
      sampleCount += 1;
      if (sampleSum >= 2000 && sampleCount >= 20) {
        const avg = sampleSum / sampleCount;
        sampleSum = 0;
        sampleCount = 0;
        if (avg > 1000 / 36 && !lowered) {
          lowered = true;
          dpr = 1;
          renderer.setPixelRatio(dpr);
          size();
        } else if (avg > 1000 / 26 && lowered && !gaveUp) {
          gaveUp = true;
          opts.onSlow?.();
        }
      }
    }
    last = now;
    clock += dt;
    for (const fn of frames) fn(clock, dt);
    renderer.render(scene, camera);
  };

  const update = () => {
    const should = visible && onScreen;
    if (should && !running) {
      running = true;
      last = 0;
      raf = requestAnimationFrame(loop);
    } else if (!should && running) {
      running = false;
      cancelAnimationFrame(raf);
    }
  };

  const io = new IntersectionObserver(([e]) => { onScreen = e.isIntersecting; update(); });
  const ro = new ResizeObserver(() => size());
  const onVisibility = () => { visible = document.visibilityState === 'visible'; update(); };

  return {
    renderer, scene, camera,
    onFrame: fn => { frames.push(fn); },
    onResize: fn => { resizers.push(fn); },
    start() {
      size();
      io.observe(canvas);
      ro.observe(canvas);
      document.addEventListener('visibilitychange', onVisibility);
      update();
    },
    destroy() {
      running = false;
      cancelAnimationFrame(raf);
      io.disconnect();
      ro.disconnect();
      document.removeEventListener('visibilitychange', onVisibility);
      disposeTree(scene);
      if (scene.environment) scene.environment.dispose();
      renderer.dispose();
      renderer.forceContextLoss();
    },
  };
}
