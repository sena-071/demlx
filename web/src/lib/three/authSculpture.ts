/* ============================================================
   DEMLX — the sign-in sculpture, live (three.js)
   The model is built in Blender (design/blender/auth_sculpture.py) and
   served compressed (public/models/auth-sculpture.glb, meshopt). This file
   lights it, gives it its materials per theme and moves it:

     - the whole piece turns slowly, and floats a few millimetres
     - each layer turns on its own: the broken outer layers a little
       faster, the whole middle layers calmly (order is stillness)
     - points of light run along the four streams into the nucleus,
       which brightens a touch as each one arrives
     - on a desktop the piece leans a few degrees towards the pointer
     - it fades and settles in once, and slows right down while the
       learner types in the form
   The canvas is transparent: the page's background is the scene's.
   Only desktops with WebGL get this (components/auth/AuthVisual.tsx);
   everything else gets the still Blender rendered of the same object.
   ============================================================ */
import {
  AdditiveBlending, AmbientLight, BufferAttribute, BufferGeometry, Color, DirectionalLight,
  Group, LineBasicMaterial, LineSegments, Material, Mesh, MeshBasicMaterial, MeshStandardMaterial, NormalBlending,
  Object3D, PMREMGenerator, PointLight, Points, PointsMaterial, Sprite, SpriteMaterial, Vector3,
} from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { createStage, softDot } from '@/lib/three/stage';

export type Theme = 'dark' | 'light';

export interface Sculpture {
  setTheme(theme: Theme): void;
  setCalm(calm: boolean): void;
  destroy(): void;
}

/* the streams, the same curve the Blender script draws (stream_point),
   in three.js axes: Blender (x, y, z) is three (x, z, -y) */
const TAU = Math.PI * 2;
const STREAMS = 4;
function streamPoint(k: number, s: number, out: Vector3): Vector3 {
  const sign = k % 2 === 0 ? -1 : 1;
  const a0 = ((k * 90 + 18) * Math.PI) / 180;
  const r = 1.85 + (0.05 - 1.85) * s ** 0.85;
  const z = sign * 1.5 * (1 - s) ** 1.3;
  const a = a0 + TAU * 0.85 * s;
  return out.set(r * Math.cos(a), z, -r * Math.sin(a));
}

const PALETTE = {
  dark: { layer: 0x2a2a30, layerOpacity: 0.94, fragment: 0x5a5a62, stream: 0.55, glow: 0.9, metal: 0.75, rough: 0.3, env: 0.9 },
  light: { layer: 0x868991, layerOpacity: 0.92, fragment: 0x6e7078, stream: 0.5, glow: 0.45, metal: 0.35, rough: 0.38, env: 0.75 },
} as const;
const RED = new Color(0xff1a1a);

export async function mountSculpture(
  canvas: HTMLCanvasElement,
  opts: { url: string; theme: Theme; onSlow: () => void },
): Promise<Sculpture> {
  const stage = createStage(canvas, { fov: 30, maxDpr: 1.75, onSlow: opts.onSlow });
  const { scene, camera, renderer } = stage;
  camera.position.set(0, 2.25, 8.3);
  camera.lookAt(0, 0, 0);

  /* reflections: a small studio, made once, for the graphite to catch */
  const pmrem = new PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  pmrem.dispose();

  scene.add(new AmbientLight(0xffffff, 0.35));
  const key = new DirectionalLight(0xffffff, 1.6);
  key.position.set(-3.5, 4.5, 4);
  const rim = new DirectionalLight(0xffffff, 1.2);
  rim.position.set(3.8, 1.2, -3.4);
  const heart = new PointLight(0xff2020, 5, 2.6, 1.8);
  scene.add(key, rim, heart);

  const loader = new GLTFLoader();
  loader.setMeshoptDecoder(MeshoptDecoder);
  const gltf = await loader.loadAsync(opts.url);

  /* tilt (pointer) > spin (slow turn) > the model */
  const tilt = new Group();
  const spin = new Group();
  tilt.add(spin);
  scene.add(tilt);

  const layerMat = new MeshStandardMaterial({ transparent: true });
  const fragMat = new MeshStandardMaterial();
  const coreMat = new MeshBasicMaterial({ color: RED, toneMapped: false });
  /* the nucleus: a faceted red stone, lit from inside, catching the room */
  const nucleusMat = new MeshStandardMaterial({
    color: 0x2a0000, emissive: RED, emissiveIntensity: 1.25, metalness: 0.4, roughness: 0.22, flatShading: true,
  });
  const lineMat = new LineBasicMaterial({ color: RED, transparent: true, depthWrite: false, vertexColors: true });

  /* each layer on a pivot at the axis, so it can turn on its own whatever
     transform the compressed file gave its node */
  const layers: { pivot: Group; speed: number }[] = [];
  const model = gltf.scene;
  spin.add(model);
  scene.updateMatrixWorld(true);
  const named: Object3D[] = [];
  model.traverse(o => { if (o.name) named.push(o); });
  for (const o of named) {
    const m = o.name.match(/^Layer_(\d+)$/);
    if (m && o.parent) {
      const i = Number(m[1]);
      const pivot = new Group();
      o.parent.add(pivot);
      pivot.attach(o);
      const away = Math.abs(i - 5) / 5;
      layers.push({ pivot, speed: (i % 2 ? -1 : 1) * (0.025 + 0.05 * away) });
    }
  }
  /* materials by the names Blender gave them (the compressed file keeps
     those; the meshes themselves come back unnamed) */
  model.traverse(o => {
    const mesh = o as Mesh;
    if (!mesh.isMesh && !(o as LineSegments).isLineSegments) return;
    const made = (Array.isArray(mesh.material) ? mesh.material[0] : mesh.material) as Material | undefined;
    const kind = made?.name ?? '';
    made?.dispose();
    if ((o as LineSegments).isLineSegments) {
      /* the streams: brighter towards the nucleus, fading out at the far ends */
      const line = o as LineSegments;
      const pos = line.geometry.getAttribute('position');
      const colors = new Float32Array(pos.count * 3);
      const v = new Vector3();
      for (let i = 0; i < pos.count; i++) {
        v.fromBufferAttribute(pos, i).applyMatrix4(line.matrixWorld);
        const near = Math.max(0, 1 - v.length() / 2.2);
        const f = 0.15 + 0.85 * near ** 0.8;
        colors.set([f, f, f], i * 3);
      }
      line.geometry.setAttribute('color', new BufferAttribute(colors, 3));
      line.material = lineMat;
      return;
    }
    if (o.parent?.name === 'Nucleus') mesh.material = nucleusMat;
    else if (/Core/.test(kind)) mesh.material = coreMat;
    else if (/Fragment/.test(kind)) mesh.material = fragMat;
    else mesh.material = layerMat;
  });

  /* the nucleus's glow, and the points running down the streams */
  const dot = softDot();
  const glowMat = new SpriteMaterial({ map: dot, color: RED, transparent: true, depthWrite: false, toneMapped: false });
  const glow = new Sprite(glowMat);
  glow.scale.setScalar(1.1);
  spin.add(glow);

  const PULSES = 14;
  const pulsePos = new Float32Array(PULSES * 3);
  const pulseGeo = new BufferGeometry();
  pulseGeo.setAttribute('position', new BufferAttribute(pulsePos, 3));
  const pulseMat = new PointsMaterial({
    map: dot, color: RED, size: 0.11, transparent: true, depthWrite: false, sizeAttenuation: true, toneMapped: false,
  });
  const pulses = new Points(pulseGeo, pulseMat);
  spin.add(pulses);
  const runs = Array.from({ length: PULSES }, (_, i) => ({
    k: i % STREAMS,
    s: (i / PULSES) % 1,
    rate: 1 / (7 + ((i * 37) % 5)),
  }));

  let theme: Theme = opts.theme;
  const paint = () => {
    const p = PALETTE[theme];
    layerMat.color.set(p.layer);
    layerMat.opacity = p.layerOpacity;
    layerMat.metalness = p.metal;
    layerMat.roughness = p.rough;
    layerMat.envMapIntensity = p.env;
    fragMat.color.set(p.fragment);
    fragMat.metalness = p.metal;
    fragMat.roughness = p.rough + 0.05;
    fragMat.envMapIntensity = p.env;
    const add = theme === 'dark' ? AdditiveBlending : NormalBlending;
    lineMat.blending = add;
    lineMat.opacity = p.stream;
    glowMat.blending = add;
    pulseMat.blending = add;
    for (const m of [layerMat, fragMat, lineMat, glowMat, pulseMat]) m.needsUpdate = true;
  };
  paint();

  /* the pointer: a few degrees of lean, eased, on fine pointers only */
  const lean = { x: 0, y: 0, tx: 0, ty: 0 };
  const fine = window.matchMedia('(pointer: fine)').matches;
  const onPointer = (e: PointerEvent) => {
    lean.tx = (e.clientX / window.innerWidth - 0.5) * 2;
    lean.ty = (e.clientY / window.innerHeight - 0.5) * 2;
  };
  if (fine) window.addEventListener('pointermove', onPointer, { passive: true });

  let speed = 1;
  let target = 1;
  let flash = 0;
  const p = new Vector3();
  stage.onFrame((t, dt) => {
    speed += (target - speed) * Math.min(1, dt * 2.5);
    const step = dt * speed;

    /* entrance: 1.8s, scale and settle */
    const intro = Math.min(1, t / 1.8);
    const ease = 1 - (1 - intro) ** 3;
    spin.scale.setScalar(0.94 + 0.06 * ease);

    spin.rotation.y += step * 0.06;
    spin.position.y = Math.sin(t * 0.55) * 0.035;
    for (const l of layers) l.pivot.rotation.y += step * l.speed;

    lean.x += (lean.tx - lean.x) * Math.min(1, dt * 2);
    lean.y += (lean.ty - lean.y) * Math.min(1, dt * 2);
    tilt.rotation.y = lean.x * 0.16;
    tilt.rotation.x = lean.y * 0.08;

    for (let i = 0; i < PULSES; i++) {
      const r = runs[i];
      r.s += step * r.rate;
      if (r.s >= 1) { r.s -= 1; flash = Math.min(1, flash + 0.35); }
      streamPoint(r.k, r.s, p);
      pulsePos.set([p.x, p.y, p.z], i * 3);
    }
    pulseGeo.attributes.position.needsUpdate = true;
    pulseMat.opacity = ease * (theme === 'dark' ? 0.95 : 0.8);

    flash = Math.max(0, flash - dt * 0.9);
    const breathe = 0.5 + 0.5 * Math.sin(t * 0.9);
    glowMat.opacity = ease * PALETTE[theme].glow * (0.75 + 0.15 * breathe + 0.25 * flash);
    glow.scale.setScalar(1.0 + 0.12 * breathe + 0.2 * flash);
    heart.intensity = ease * (4.5 + 2 * breathe + 3 * flash);
  });

  stage.start();

  return {
    setTheme(next) { if (next !== theme) { theme = next; paint(); } },
    setCalm(calm) { target = calm ? 0.3 : 1; },
    destroy() {
      if (fine) window.removeEventListener('pointermove', onPointer);
      dot.dispose();
      stage.destroy();
    },
  };
}
