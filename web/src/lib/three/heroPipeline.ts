/* ============================================================
   DEMLX — the home hero's data pipeline, live (three.js)
   The data-engineering side of the hero rig, the same story as the flat
   drawing it stands in for (the left wing of features/home/HeroRig.tsx),
   now with depth:

     sources    a database, a document and a JSON record, solid, each a
                little apart in depth
     pipes      glass, each carrying a steady line of red packets into
                the transform step
     transform  a dark block with a red edge and a filter mark on its
                face, its bars lighting in turn as the data passes
     load       one brighter line of packets on into the phone

   The parts and the layout are built in Blender (design/blender/
   hero_pipeline.py → public/models/hero-pipeline.glb, meshopt). This file
   lights them per theme, frames them so the load line runs in under the
   phone, and moves the packets. It is the mirror of the network on the
   right (lib/three/heroNetwork.ts): seen from the phone's side, lit from
   it, swaying a few degrees and leaning a little towards a desktop
   pointer. The canvas is transparent: the hero's own background is the
   scene's. Shown only where the network is (HeroRig.tsx); everywhere
   else the flat drawing stays.
   ============================================================ */
import {
  AmbientLight, Box3, Color, DirectionalLight, Group, Material, Mesh, MeshBasicMaterial, MeshStandardMaterial,
  AdditiveBlending, NormalBlending, Object3D, PMREMGenerator, Vector3,
} from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { createStage, softDot } from '@/lib/three/stage';
import { framer, glowPoints, pointScale, pointerLean, smooth } from '@/lib/three/parts';

export type Theme = 'dark' | 'light';

export interface Pipeline {
  setTheme(theme: Theme): void;
  destroy(): void;
}

const SPACING = 0.2;   // between packets, in scene units
const SPEED = 0.16;    // units a second: about the flat drawing's pace
const OUT_SPACING = 0.16;
const OUT_SPEED = 0.2;
const FADE = 0.12;     // packets fade in and out over this length at each end
const BARS = 1.8;      // seconds for the filter's bars to light in turn

const PALETTE = {
  dark: {
    body: 0x55555e, ink: 0xb4b4bc, core: 0x17171b, pipe: 0xc8c8d0, pipeOpacity: 0.13,
    signal: 0xff1a1a, env: 0.9,
  },
  light: {
    body: 0x4a4a52, ink: 0xe4e4e8, core: 0xf2f2f5, pipe: 0x4a4a52, pipeOpacity: 0.2,
    signal: 0xd40000, env: 0.75,
  },
} as const;

/** A line of points, read left to right, with its length along the way. */
interface Path { pts: Vector3[]; at: number[]; length: number }

function path(points: Vector3[]): Path {
  const pts = [...points].sort((a, b) => a.x - b.x);
  const at = [0];
  for (let i = 1; i < pts.length; i++) at.push(at[i - 1] + pts[i].distanceTo(pts[i - 1]));
  return { pts, at, length: at[at.length - 1] };
}

/** The point `s` along a path. */
function along(p: Path, s: number, out: Vector3): Vector3 {
  let i = 1;
  while (i < p.at.length - 1 && p.at[i] < s) i++;
  const seg = p.at[i] - p.at[i - 1] || 1;
  return out.copy(p.pts[i - 1]).lerp(p.pts[i], Math.min(1, Math.max(0, (s - p.at[i - 1]) / seg)));
}

export async function mountPipeline(
  canvas: HTMLCanvasElement,
  opts: { url: string; theme: Theme; onSlow: () => void },
): Promise<Pipeline> {
  const stage = createStage(canvas, { fov: 32, maxDpr: 1.6, onSlow: opts.onSlow });
  const { scene, camera, renderer } = stage;

  const pmrem = new PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  pmrem.dispose();
  scene.add(new AmbientLight(0xffffff, 0.5));
  /* lit from the phone's side, as the network is from the other */
  const key = new DirectionalLight(0xffffff, 1.4);
  key.position.set(3, 4, 5);
  scene.add(key);

  const loader = new GLTFLoader();
  loader.setMeshoptDecoder(MeshoptDecoder);
  const gltf = await loader.loadAsync(opts.url);
  const model = gltf.scene;
  const world = new Group();
  world.add(model);
  scene.add(world);
  model.updateMatrixWorld(true);

  const byName = (name: string) => model.getObjectByName(name);
  const linePoints = (name: string): Vector3[] => {
    let found: Mesh | undefined;
    byName(name)?.traverse(c => { if (!found && 'geometry' in c) found = c as Mesh; });
    if (!found) return [];
    const m = found;
    const pos = m.geometry.getAttribute('position');
    return Array.from({ length: pos.count }, (_, i) => new Vector3().fromBufferAttribute(pos, i).applyMatrix4(m.matrixWorld));
  };

  /* ---------- materials, by the names Blender gave them ---------- */
  const bodyMat = new MeshStandardMaterial({ metalness: 0.5, roughness: 0.3 });
  const inkMat = new MeshStandardMaterial({ metalness: 0.1, roughness: 0.45 });
  const coreMat = new MeshStandardMaterial({ metalness: 0.5, roughness: 0.22 });
  const rimMat = new MeshBasicMaterial({ toneMapped: false });
  const pipeMat = new MeshStandardMaterial({ metalness: 0.2, roughness: 0.12, transparent: true, depthWrite: false });
  const barMats: MeshBasicMaterial[] = [];
  model.traverse(o => {
    const m = o as Mesh;
    if (!('material' in m) || !m.material) return;
    const made = m.material as Material;
    const kind = made.name ?? '';
    const owner = o.parent?.name ?? '';
    made.dispose();
    if (/Signal/.test(kind)) {
      if (/^Bar_/.test(owner)) {
        const mat = new MeshBasicMaterial({ toneMapped: false });
        mat.userData.index = Number(owner.slice(4)) - 1;
        barMats.push(mat);
        m.material = mat;
      } else m.material = rimMat;
    } else if (/Pipe/.test(kind)) m.material = pipeMat;
    else if (/Core/.test(kind)) m.material = coreMat;
    else if (/Ink/.test(kind)) m.material = inkMat;
    else if (/Body/.test(kind)) m.material = bodyMat;
    else o.visible = false; // the centre lines: read below, not drawn
  });

  /* ---------- the paths the packets run along ---------- */
  const inputs = ['Path_db', 'Path_doc', 'Path_json'].map(n => path(linePoints(n))).filter(p => p.length > 0);
  const output = path(linePoints('Path_out'));
  const lanes = [
    ...inputs.map((p, i) => ({ p, spacing: SPACING, speed: SPEED, phase: i * 0.37, size: 1, strength: 0.8 })),
    ...(output.length ? [{ p: output, spacing: OUT_SPACING, speed: OUT_SPEED, phase: 0, size: 1.2, strength: 1 }] : []),
  ].map(l => ({ ...l, count: Math.ceil(l.p.length / l.spacing) + 1 }));
  const total = lanes.reduce((n, l) => n + l.count, 0);
  const dot = softDot();
  const packets = glowPoints(total, dot, 0.07);
  /* a faint red glow on the transform block's face */
  const nodeBox = new Box3();
  const node = byName('Node');
  if (node) nodeBox.setFromObject(node);
  const face = nodeBox.isEmpty() ? new Vector3(0, 0, 0.15) : new Vector3(0, 0, nodeBox.max.z + 0.02);
  const halo = glowPoints(1, dot, 0.9);
  halo.pos.set([face.x, face.y, face.z]);
  world.add(packets.points, halo.points);

  /* ---------- theme ---------- */
  let theme: Theme = opts.theme;
  const signal = new Color();
  const paint = () => {
    const p = PALETTE[theme];
    bodyMat.color.set(p.body);
    bodyMat.envMapIntensity = p.env;
    inkMat.color.set(p.ink);
    coreMat.color.set(p.core);
    coreMat.envMapIntensity = p.env;
    pipeMat.color.set(p.pipe);
    pipeMat.opacity = p.pipeOpacity;
    pipeMat.envMapIntensity = p.env;
    signal.set(p.signal);
    rimMat.color.copy(signal);
    const blend = theme === 'dark' ? AdditiveBlending : NormalBlending;
    for (const g of [packets, halo]) {
      g.mat.blending = blend;
      g.mat.uniforms.color.value.copy(signal);
      g.mat.needsUpdate = true;
    }
  };
  paint();

  /* ---------- framing: every part in view, the load line running in
     under the phone at the canvas's near edge ---------- */
  const keyPoints: Vector3[] = [];
  const box = new Box3();
  for (const name of ['Db', 'Doc', 'Json', 'Node']) {
    const o: Object3D | undefined = byName(name);
    if (!o) continue;
    box.setFromObject(o);
    for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y]) for (const z of [box.min.z, box.max.z]) {
      keyPoints.push(new Vector3(x, y, z));
    }
  }
  if (output.length) keyPoints.push(output.pts[output.pts.length - 1].clone());
  const target = new Vector3(-0.35, 0, 0);
  const yaw = 0.36;
  const pitch = 0.3;
  let distance = 9;
  /* no taller than the network beside it; the load line's end kept at the
     near edge, under the phone, whatever the width */
  const view = framer(camera, target, keyPoints, { x: 0.97, y: 0.52, align: 'right' });
  stage.onResize((w, h) => {
    distance = view.frame(yaw, pitch, w, h);
    const scale = pointScale(camera, h, renderer.getPixelRatio());
    packets.mat.uniforms.scale.value = scale;
    halo.mat.uniforms.scale.value = scale;
  });

  const lean = pointerLean();

  /* ---------- the loop ---------- */
  const tmp = new Vector3();
  const bar = new Color();
  const dark = new Color();
  stage.onFrame((t, dt) => {
    const intro = smooth(t / 1.6);
    lean.step(dt);
    const sway = Math.sin(t * 0.26 + 1.3) * 0.06;
    view.place(yaw + sway + lean.x * 0.07 + (1 - intro) * 0.18, pitch + lean.y * 0.04, distance);

    /* the packets: evenly spaced, moving at a steady pace, fading in as
       they leave a source and out as they enter the block */
    let k = 0;
    for (const lane of lanes) {
      const loop = lane.count * lane.spacing;
      for (let i = 0; i < lane.count; i++) {
        const s = (((t + lane.phase) * lane.speed + i * lane.spacing) % loop + loop) % loop;
        const inside = s <= lane.p.length;
        if (inside) {
          along(lane.p, s, tmp);
          packets.pos.set([tmp.x, tmp.y, tmp.z], k * 3);
        }
        const fade = Math.min(smooth(s / FADE), smooth((lane.p.length - s) / FADE));
        packets.alpha[k] = inside ? intro * fade * lane.strength : 0;
        k += 1;
      }
    }
    packets.geo.attributes.position.needsUpdate = true;
    packets.geo.attributes.alpha.needsUpdate = true;

    /* the filter: its bars light one after another, top to bottom */
    const ph = (t % BARS) / BARS;
    dark.copy(signal).multiplyScalar(theme === 'dark' ? 0.45 : 0.55);
    for (const m of barMats) {
      const i = m.userData.index as number;
      const d = Math.abs(ph - i / 3 - 0.1);
      const lit = Math.exp(-Math.min(d, 1 - d) * Math.min(d, 1 - d) * 60);
      m.color.copy(bar.copy(dark).lerp(signal, lit));
    }
    halo.alpha[0] = intro * (theme === 'dark' ? 0.16 + 0.04 * Math.sin(t * 1.1) : 0.1);
    halo.geo.attributes.alpha.needsUpdate = true;
  });

  stage.start();

  return {
    setTheme(next) { if (next !== theme) { theme = next; paint(); } },
    destroy() {
      lean.dispose();
      dot.dispose();
      stage.destroy();
    },
  };
}
