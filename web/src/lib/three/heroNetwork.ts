/* ============================================================
   DEMLX — the home hero's deep network, live (three.js)
   The machine-learning side of the hero rig, the same story as the flat
   drawing it stands in for (features/home/DeepNet.tsx), now with depth:

     input    data leaves the phone and lands on a stack of feature maps,
              where a 3 x 3 kernel steps across the front map
     hidden   two layers of neurons, each a plane of them receding from
              the viewer; a pass runs forward layer by layer, a fresh set
              of connections carrying it each time, and each neuron
              lights as its signal arrives
     output   two classes; the winner glows, its score beside it

   The parts and the layout are built in Blender (design/blender/
   hero_network.py → public/models/hero-network.glb, meshopt). This file
   instances the neuron, lights the scene per theme, frames it so the
   data line leaves from under the phone, and runs the passes. The view
   sways a few degrees, and leans a little towards a desktop pointer.
   The canvas is transparent: the hero's own background is the scene's.
   Shown only on desktops with WebGL and motion allowed (HeroRig.tsx);
   everywhere else the flat drawing stays.
   ============================================================ */
import {
  AdditiveBlending, AmbientLight, BufferAttribute, BufferGeometry, CanvasTexture, Color, DirectionalLight,
  Group, InstancedMesh, LineBasicMaterial, LineSegments, Material, Matrix3, Matrix4, Mesh, MeshStandardMaterial,
  NormalBlending, Object3D, PMREMGenerator, Points, ShaderMaterial, Sprite, SpriteMaterial, Texture, Vector3,
} from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { createStage, softDot } from '@/lib/three/stage';

export type Theme = 'dark' | 'light';

export interface Network {
  setTheme(theme: Theme): void;
  destroy(): void;
}

const PERIOD = 3.4; // seconds per forward pass
/* when each stage of a pass runs, as fractions of the period */
const FEED: [number, number] = [0.0, 0.16];
const HOPS: [number, number][] = [[0.16, 0.4], [0.4, 0.64], [0.64, 0.86]];
const SCORES = ['0.94', '0.06'];
const MAP_X = -1.45;
const MAP_DEPTH = 0.12;
const CELL = 0.95 / 6;

const PALETTE = {
  dark: {
    neuron: 0x8f8f98, tile: 0x141417, tileOpacity: 0.86, grid: 0x8a8a93, gridOpacity: 0.42,
    edge: 0xa0a0a8, edgeOpacity: 0.2, edgeDense: 0.11, score: '#8B8B94', win: '#FF2323', env: 0.8,
  },
  light: {
    neuron: 0x2c2c31, tile: 0xe2e2e7, tileOpacity: 0.92, grid: 0x6c6c73, gridOpacity: 0.5,
    edge: 0x56565d, edgeOpacity: 0.22, edgeDense: 0.12, score: '#6E6E76', win: '#B20000', env: 0.7,
  },
} as const;
const RED = new Color(0xff1a1a);

const smooth = (x: number) => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };

/** The same soft S the Blender script draws (curve()): x straight, the cross-axes eased. */
function along(a: Vector3, b: Vector3, t: number, out: Vector3): Vector3 {
  const e = smooth(t);
  return out.set(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * e, a.z + (b.z - a.z) * e);
}

/** A mesh's geometry with its node transform baked in, in plain floats
    (the compressed file stores quantized positions under a scale). */
function bake(mesh: Mesh): BufferGeometry {
  mesh.updateMatrix();
  const m = mesh.matrix;
  const nm = new Matrix3().getNormalMatrix(m);
  const src = mesh.geometry;
  const pos = src.getAttribute('position');
  const nor = src.getAttribute('normal');
  const out = new BufferGeometry();
  const p = new Float32Array(pos.count * 3);
  const n = new Float32Array(pos.count * 3);
  const v = new Vector3();
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i).applyMatrix4(m);
    p.set([v.x, v.y, v.z], i * 3);
    if (nor) {
      v.fromBufferAttribute(nor, i).applyMatrix3(nm).normalize();
      n.set([v.x, v.y, v.z], i * 3);
    }
  }
  out.setAttribute('position', new BufferAttribute(p, 3));
  if (nor) out.setAttribute('normal', new BufferAttribute(n, 3));
  if (src.index) out.setIndex(Array.from(src.index.array as ArrayLike<number>));
  if (!nor) out.computeVertexNormals();
  return out;
}

/** Points that fade one by one: the pulses and the neurons' glow. */
function glowPoints(count: number, map: Texture, size: number) {
  const geo = new BufferGeometry();
  const pos = new Float32Array(count * 3);
  const alpha = new Float32Array(count);
  geo.setAttribute('position', new BufferAttribute(pos, 3));
  geo.setAttribute('alpha', new BufferAttribute(alpha, 1));
  const mat = new ShaderMaterial({
    uniforms: { map: { value: map }, color: { value: RED.clone() }, size: { value: size }, scale: { value: 500 } },
    vertexShader: /* glsl */`
      attribute float alpha; varying float vA; uniform float size; uniform float scale;
      void main() {
        vA = alpha;
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        gl_PointSize = size * scale / -mv.z;
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: /* glsl */`
      uniform sampler2D map; uniform vec3 color; varying float vA;
      void main() {
        float a = texture2D(map, gl_PointCoord).a * vA;
        if (a < 0.004) discard;
        gl_FragColor = vec4(color, a);
        #include <colorspace_fragment>
      }`,
    transparent: true, depthWrite: false, blending: AdditiveBlending,
  });
  const points = new Points(geo, mat);
  points.frustumCulled = false;
  return { points, pos, alpha, geo, mat };
}

/** A score, drawn once into a small texture. */
function label(text: string, color: string): CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 96;
  const g = c.getContext('2d')!;
  g.font = '600 60px "IBM Plex Mono", ui-monospace, monospace';
  g.textBaseline = 'middle';
  g.fillStyle = color;
  g.fillText(text, 8, 50);
  const t = new CanvasTexture(c);
  t.anisotropy = 4;
  return t;
}

export async function mountNetwork(
  canvas: HTMLCanvasElement,
  opts: { url: string; theme: Theme; onSlow: () => void },
): Promise<Network> {
  const stage = createStage(canvas, { fov: 32, maxDpr: 1.6, onSlow: opts.onSlow });
  const { scene, camera, renderer } = stage;

  const pmrem = new PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  pmrem.dispose();
  scene.add(new AmbientLight(0xffffff, 0.5));
  const key = new DirectionalLight(0xffffff, 1.4);
  key.position.set(-3, 4, 5);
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
  const firstMesh = (o: Object3D | undefined) => {
    let found: Mesh | undefined;
    o?.traverse(c => { if (!found && ((c as Mesh).isMesh || (c as Points).isPoints || (c as LineSegments).isLineSegments)) found = c as Mesh; });
    return found;
  };
  const worldPoints = (name: string): Vector3[] => {
    const m = firstMesh(byName(name));
    if (!m) return [];
    const pos = m.geometry.getAttribute('position');
    return Array.from({ length: pos.count }, (_, i) => new Vector3().fromBufferAttribute(pos, i).applyMatrix4(m.matrixWorld));
  };

  /* ---------- materials, by the names Blender gave them ---------- */
  const tileMat = new MeshStandardMaterial({ transparent: true, metalness: 0.35, roughness: 0.25 });
  const gridMat = new LineBasicMaterial({ transparent: true, depthWrite: false });
  const signalMat = new LineBasicMaterial({ color: RED, transparent: true, opacity: 0.9, toneMapped: false });
  const edgeMat = new LineBasicMaterial({ transparent: true, depthWrite: false });
  const denseMat = new LineBasicMaterial({ transparent: true, depthWrite: false });
  model.traverse(o => {
    const m = o as Mesh;
    if (!m.isMesh && !(o as LineSegments).isLineSegments && !(o as Points).isPoints) return;
    const made = m.material as Material;
    const kind = made?.name ?? '';
    const owner = o.parent?.name ?? '';
    made?.dispose();
    if (/Signal/.test(kind)) m.material = signalMat;
    else if (/Grid/.test(kind)) m.material = gridMat;
    else if (/Edge/.test(kind)) m.material = owner === 'Links_1' ? denseMat : edgeMat;
    else if (/MapGlass/.test(kind)) m.material = tileMat;
    else o.visible = false; // the neuron template and the layer points: used below, not drawn
  });

  /* three maps, back to front: the file holds one tile */
  const tileNode = byName('MapTile');
  if (tileNode) {
    for (let k = 1; k < 3; k++) {
      const copy = tileNode.clone();
      copy.position.x += MAP_DEPTH * k;
      tileNode.parent?.add(copy);
    }
  }
  const kernel = byName('Kernel');

  /* ---------- neurons: one Blender sphere, instanced ---------- */
  const layers = ['Layer_1', 'Layer_2', 'Layer_3'].map(worldPoints);
  const neuronMesh = firstMesh(byName('Neuron'));
  const neurons = layers.flat();
  const radius = (l: number) => (l === 2 ? 0.095 : 0.066);
  const layerOf: number[] = layers.flatMap((ps, l) => ps.map(() => l));
  const neuronMat = new MeshStandardMaterial({ metalness: 0.25, roughness: 0.36 });
  const neuronGeo = neuronMesh ? bake(neuronMesh) : new BufferGeometry();
  const inst = new InstancedMesh(neuronGeo, neuronMat, neurons.length);
  const mtx = new Matrix4();
  neurons.forEach((p, i) => {
    const r = radius(layerOf[i]);
    inst.setMatrixAt(i, mtx.makeScale(r, r, r).setPosition(p));
    inst.setColorAt(i, new Color(0xffffff));
  });
  world.add(inst);

  /* the winner is the upper output, as in the flat drawing */
  const outStart = layers[0].length + layers[1].length;
  const outputs = layers[2];
  const win = outputs.length > 1 && outputs[1].y > outputs[0].y ? 1 : 0;

  /* ---------- the passes: every connection as a curve to run along ---------- */
  const exit = new Vector3(MAP_X + MAP_DEPTH * 2 + 0.05, 0, 0);
  const feedFrom = new Vector3(-2.55, -0.05, 0);
  const feedTo = new Vector3(MAP_X - 0.03, 0, 0);
  const hops: { a: Vector3; b: Vector3; to: number }[][] = [
    layers[0].map((b, j) => ({ a: exit, b, to: j })),
    layers[0].flatMap(a => layers[1].map((b, j) => ({ a, b, to: layers[0].length + j }))),
    layers[1].flatMap(a => layers[2].map((b, j) => ({ a, b, to: outStart + j }))),
  ];
  const dot = softDot();
  const pulses = glowPoints(1 + hops[0].length + hops[1].length + hops[2].length, dot, 0.075);
  const glows = glowPoints(neurons.length, dot, 0.34);
  neurons.forEach((p, i) => glows.pos.set([p.x, p.y, p.z], i * 3));
  glows.geo.attributes.position.needsUpdate = true;
  world.add(pulses.points, glows.points);

  /* which connections carry each pass: a fresh, sparse set every time */
  let carry: boolean[][] = [];
  const choose = () => {
    carry = hops.map((hop, h) => hop.map(() => h === 1 ? Math.random() < 0.3 : h === 0 ? Math.random() < 0.75 : true));
  };
  choose();

  /* ---------- the scores ---------- */
  const scoreSprites = outputs.map((p, i) => {
    const s = new Sprite(new SpriteMaterial({ transparent: true, depthWrite: false }));
    s.scale.set(0.42, 0.158, 1);
    s.position.set(p.x + 0.42, p.y - 0.005, p.z);
    s.userData.index = i;
    world.add(s);
    return s;
  });

  /* ---------- theme ---------- */
  let theme: Theme = opts.theme;
  const base = new Color();
  const paint = () => {
    const p = PALETTE[theme];
    tileMat.color.set(p.tile);
    tileMat.opacity = p.tileOpacity;
    tileMat.envMapIntensity = p.env;
    gridMat.color.set(p.grid);
    gridMat.opacity = p.gridOpacity;
    edgeMat.color.set(p.edge);
    edgeMat.opacity = p.edgeOpacity;
    denseMat.color.set(p.edge);
    denseMat.opacity = p.edgeDense;
    neuronMat.envMapIntensity = p.env;
    base.set(p.neuron);
    const blend = theme === 'dark' ? AdditiveBlending : NormalBlending;
    pulses.mat.blending = blend;
    glows.mat.blending = blend;
    pulses.mat.needsUpdate = true;
    glows.mat.needsUpdate = true;
    for (const s of scoreSprites) {
      const i = s.userData.index as number;
      const mat = s.material as SpriteMaterial;
      mat.map?.dispose();
      mat.map = label(SCORES[i === win ? 0 : 1], i === win ? p.win : p.score);
      mat.needsUpdate = true;
    }
  };
  paint();
  void document.fonts?.ready.then(() => paint());

  /* ---------- framing: the whole network in view, the data line leaving
     from the canvas's near edge, where the phone sits over it ---------- */
  const target = new Vector3(-0.3, 0, -0.1);
  const keyPoints = [
    feedFrom,
    ...outputs.map(p => new Vector3(p.x + 0.66, p.y, p.z)),
    ...layers[0], ...layers[1],
    new Vector3(MAP_X, 0.5, 0.5), new Vector3(MAP_X, -0.5, -0.5), new Vector3(MAP_X, 0.5, -0.5), new Vector3(MAP_X, -0.5, 0.5),
  ];
  const ndc = new Vector3();
  let yaw = -0.36;
  let pitch = 0.34;
  let distance = 9;
  let size = { w: 1, h: 1 };
  const place = (y: number, p: number, d: number) => {
    camera.position.set(
      target.x + d * Math.sin(y) * Math.cos(p),
      target.y + d * Math.sin(p),
      target.z + d * Math.cos(y) * Math.cos(p),
    );
    camera.lookAt(target);
    camera.updateMatrixWorld();
  };
  const bounds = () => {
    let x0 = Infinity; let x1 = -Infinity; let y0 = Infinity; let y1 = -Infinity;
    for (const k of keyPoints) {
      ndc.copy(k).applyMatrix4(world.matrixWorld).project(camera);
      x0 = Math.min(x0, ndc.x); x1 = Math.max(x1, ndc.x);
      y0 = Math.min(y0, ndc.y); y1 = Math.max(y1, ndc.y);
    }
    return { x0, x1, y0, y1 };
  };
  const frame = () => {
    camera.clearViewOffset();
    let lo = 3; let hi = 40;
    for (let i = 0; i < 24; i++) {
      const mid = (lo + hi) / 2;
      place(yaw, pitch, mid);
      const b = bounds();
      if ((b.x1 - b.x0) / 2 <= 0.97 && (b.y1 - b.y0) / 2 <= 0.9) hi = mid; else lo = mid;
    }
    distance = hi;
    place(yaw, pitch, distance);
    const b = bounds();
    /* centre what is drawn: move the view window, not the camera */
    camera.setViewOffset(size.w, size.h, ((b.x1 + b.x0) / 4) * size.w, -((b.y1 + b.y0) / 4) * size.h, size.w, size.h);
  };
  stage.onResize((w, h) => {
    size = { w, h };
    frame();
    const scale = (h * renderer.getPixelRatio()) / (2 * Math.tan((camera.fov * Math.PI) / 360));
    pulses.mat.uniforms.scale.value = scale;
    glows.mat.uniforms.scale.value = scale;
  });

  /* ---------- the pointer: a few degrees of lean, on fine pointers ---------- */
  const lean = { x: 0, y: 0, tx: 0, ty: 0 };
  const fine = window.matchMedia('(pointer: fine)').matches;
  const onPointer = (e: PointerEvent) => {
    lean.tx = (e.clientX / window.innerWidth - 0.5) * 2;
    lean.ty = (e.clientY / window.innerHeight - 0.5) * 2;
  };
  if (fine) window.addEventListener('pointermove', onPointer, { passive: true });

  /* ---------- the loop ---------- */
  const tmp = new Vector3();
  const fired = new Float32Array(neurons.length).fill(-10);
  const col = new Color();
  let lastPass = -1;
  let kernelStep = -1;
  stage.onFrame((t, dt) => {
    const intro = smooth(t / 1.6);
    lean.x += (lean.tx - lean.x) * Math.min(1, dt * 2);
    lean.y += (lean.ty - lean.y) * Math.min(1, dt * 2);
    const sway = Math.sin(t * 0.26) * 0.06;
    place(yaw + sway + lean.x * 0.07 - (1 - intro) * 0.18, pitch + lean.y * 0.04, distance);

    /* the kernel: one step every 0.55s, along the rows, eased between cells */
    const steps = t / 0.55;
    const n = Math.floor(steps) % 16;
    const f = smooth((steps % 1) / 0.45);
    const row = Math.floor(n / 4);
    const colIdx = row % 2 === 0 ? n % 4 : 3 - (n % 4);
    const next = (n + 1) % 16;
    const nRow = Math.floor(next / 4);
    const nCol = nRow % 2 === 0 ? next % 4 : 3 - (next % 4);
    if (kernel) {
      const cy = (row + (nRow - row) * f) * CELL;
      const cz = (colIdx + (nCol - colIdx) * f) * CELL;
      kernel.position.set(0, cy, -cz);
      if (n !== kernelStep) kernelStep = n;
    }

    /* the pass */
    const pass = Math.floor(t / PERIOD);
    const ph = (t % PERIOD) / PERIOD;
    if (pass !== lastPass) { lastPass = pass; choose(); }
    let k = 0;
    const put = (p: Vector3 | null, a: number) => {
      if (p) pulses.pos.set([p.x, p.y, p.z], k * 3);
      pulses.alpha[k] = a;
      k += 1;
    };
    const feedU = (ph - FEED[0]) / (FEED[1] - FEED[0]);
    put(feedU >= 0 && feedU <= 1 ? along(feedFrom, feedTo, smooth(feedU), tmp) : null, feedU >= 0 && feedU <= 1 ? intro : 0);
    hops.forEach((hop, h) => {
      const [s0, s1] = HOPS[h];
      const u = (ph - s0) / (s1 - s0);
      const on = u >= 0 && u <= 1;
      hop.forEach((edge, e) => {
        const live = on && carry[h][e];
        put(live ? along(edge.a, edge.b, smooth(u), tmp) : null, live ? intro * (h === 1 ? 0.75 : 0.95) : 0);
        if (live && u > 0.97) fired[edge.to] = t;
      });
    });
    pulses.geo.attributes.position.needsUpdate = true;
    pulses.geo.attributes.alpha.needsUpdate = true;

    /* neurons light as their signal arrives, and fade */
    for (let i = 0; i < neurons.length; i++) {
      const since = t - fired[i];
      let glow = since >= 0 ? Math.exp(-since * 3.2) : 0;
      if (i === outStart + win) glow = Math.max(glow, 0.32 + 0.1 * Math.sin(t * 1.4));
      col.copy(base).lerp(RED, Math.min(1, glow * 1.4));
      inst.setColorAt(i, col);
      glows.alpha[i] = intro * glow * (layerOf[i] === 2 ? 0.95 : 0.7);
    }
    if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
    glows.geo.attributes.alpha.needsUpdate = true;
    for (const s of scoreSprites) (s.material as SpriteMaterial).opacity = intro;
  });

  stage.start();

  return {
    setTheme(next) { if (next !== theme) { theme = next; paint(); } },
    destroy() {
      if (fine) window.removeEventListener('pointermove', onPointer);
      dot.dispose();
      stage.destroy();
    },
  };
}
