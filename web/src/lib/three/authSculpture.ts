/* ============================================================
   DEMLX — the sign-in sculpture, "Refinery", live (three.js)
   Raw data becoming intelligence, in four stages read top to bottom.
   The structure is built in Blender (design/blender/auth_sculpture.py)
   and served compressed (public/models/auth-sculpture.glb, meshopt);
   this file lights it, instances its templates and runs the data
   through it:

     1  raw           fragments of every shape tumble in from above,
                      loose, through the open intake frame
     2  cleaning      they land on two glass filters in turn; some stop
                      there, grey out and are gone; the rest pass, each
                      leaving a small red mark on the glass
     3  transforming  the survivors turn square, upright and the same
                      size, and take their places in the lattice's 4 x 4
                      openings, then go on down in ordered columns, warming
                      to red as they near the core
     4  intelligence  each one that reaches the red core lights one of its
                      cells and sends a packet down to the plate below,
                      where it raises one bar of a smooth surface: the
                      result. When the surface is whole it holds a moment,
                      settles, and builds again

   The whole piece turns slowly and floats; each layer drifts a little on
   its own; on a desktop it leans a few degrees towards the pointer; it
   slows right down while the learner types in the form. The canvas is
   transparent: the page's background is the scene's. Only desktops with
   WebGL get this (components/auth/AuthVisual.tsx); everything else gets
   the still Blender rendered of the same piece.
   ============================================================ */
import {
  AdditiveBlending, AmbientLight, Box3, Color, DirectionalLight, DoubleSide, Group, InstancedMesh, LineBasicMaterial,
  Material, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, NormalBlending, Object3D, PMREMGenerator,
  PointLight, Quaternion, Vector3,
} from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { createStage, softDot } from '@/lib/three/stage';
import { bake, framer, glowPoints, pointScale, pointerLean, smooth } from '@/lib/three/parts';

export type Theme = 'dark' | 'light';

export interface Sculpture {
  setTheme(theme: Theme): void;
  setCalm(calm: boolean): void;
  destroy(): void;
}

const ITEMS = 40;          // fragments in flight
const CYCLE = 16;          // seconds for one fragment's whole journey
const REJECT = [0.3, 0.25]; // the share each filter removes
/* when each stage of a fragment's journey ends, as fractions of CYCLE */
const U_A = 0.3; const U_B = 0.44; const U_T = 0.62; const U_L = 0.68; const U_C = 0.84;
const GRID = 4;            // the lattice's openings, each way
const BARS = 5;            // the result's bars, each way
const PACKET = 1.4;        // seconds for a packet from the core to its bar
const HOLD = 4.5;          // seconds the finished surface holds

/* the result: a smooth rise with one clear peak, the same every time */
const HEIGHTS = Array.from({ length: BARS * BARS }, (_, k) => {
  const i = k % BARS; const j = Math.floor(k / BARS);
  return 0.035 + 0.17 * Math.exp(-((i - 3.1) ** 2 + (j - 1.3) ** 2) / 4.2) + 0.035 * (j / (BARS - 1));
});

const PALETTE = {
  dark: {
    metal: 0x3c3c43, metalEnv: 0.9, graphite: 0x1b1b20, graphiteOpacity: 0.9, glass: 0xa6abb4, glassOpacity: 0.1,
    hairline: 0xa9a9b2, hairlineOpacity: 0.18, bar: 0x2c2c33, raw: 0x46464e, removed: 0x222227,
    cell: 0xb01010, cellGlow: 0x3a0000, red: 0xff1a1a, heart: 1, glow: 0.7,
  },
  light: {
    metal: 0x8f9199, metalEnv: 0.75, graphite: 0x6f7179, graphiteOpacity: 0.88, glass: 0x7d838d, glassOpacity: 0.14,
    hairline: 0x4a4a52, hairlineOpacity: 0.26, bar: 0x6c6e76, raw: 0x5c5e66, removed: 0xc4c6cc,
    cell: 0xc41212, cellGlow: 0x300000, red: 0xd40000, heart: 0.6, glow: 0.35,
  },
} as const;

/** The shapes raw data comes in: slabs, rods, chunks and shards. */
const SHAPES: [number, number, number][] = [[0.085, 0.016, 0.05], [0.11, 0.02, 0.02], [0.05, 0.04, 0.045], [0.075, 0.012, 0.03]];

interface Item {
  from: Vector3; at: number; reject: number; cell: number;
  q0: Quaternion; axis: Vector3; spin: number; shape: Vector3; crossed: number; arrived: boolean; cycle: number;
}

export async function mountSculpture(
  canvas: HTMLCanvasElement,
  opts: { url: string; theme: Theme; onSlow: () => void },
): Promise<Sculpture> {
  const stage = createStage(canvas, { fov: 30, maxDpr: 1.75, onSlow: opts.onSlow });
  const { scene, camera, renderer } = stage;

  /* reflections: a small studio, made once, for the metal and glass to catch */
  const pmrem = new PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  pmrem.dispose();
  scene.add(new AmbientLight(0xffffff, 0.35));
  const key = new DirectionalLight(0xffffff, 1.5);
  key.position.set(-3.5, 4.5, 4);
  const rim = new DirectionalLight(0xffffff, 1.0);
  rim.position.set(3.8, 1.2, -3.4);
  scene.add(key, rim);

  const loader = new GLTFLoader();
  loader.setMeshoptDecoder(MeshoptDecoder);
  const gltf = await loader.loadAsync(opts.url);
  const model = gltf.scene;

  /* tilt (pointer) > spin (slow turn) > the model */
  const tilt = new Group();
  const spin = new Group();
  tilt.add(spin);
  spin.add(model);
  scene.add(tilt);
  scene.updateMatrixWorld(true);

  /* ---------- materials, by the names Blender gave them ---------- */
  const metalMat = new MeshStandardMaterial({ metalness: 0.85, roughness: 0.3 });
  const graphiteMat = new MeshStandardMaterial({ metalness: 0.5, roughness: 0.26, transparent: true });
  const glassMat = new MeshStandardMaterial({
    metalness: 0.2, roughness: 0.06, transparent: true, depthWrite: false, side: DoubleSide,
  });
  const hairMat = new LineBasicMaterial({ transparent: true, depthWrite: false });
  const fragMat = new MeshStandardMaterial({ metalness: 0.45, roughness: 0.34 });
  const barMat = new MeshStandardMaterial({ metalness: 0.55, roughness: 0.3 });
  /* the core's cells: shaded red stone, each lit from inside as data arrives */
  const cellMat = new MeshStandardMaterial({ metalness: 0.25, roughness: 0.32 });
  const capMat = new MeshBasicMaterial({ toneMapped: false });

  const byName = (name: string) => model.getObjectByName(name);
  const meshOf = (name: string) => {
    let found: Mesh | undefined;
    byName(name)?.traverse(c => { if (!found && (c as Mesh).isMesh) found = c as Mesh; });
    return found;
  };
  const templates = ['Fragment', 'CoreCell', 'Bar', 'Cap'];
  model.traverse(o => {
    const m = o as Mesh;
    if (!('material' in m) || !m.material) return;
    const made = m.material as Material;
    const kind = made.name ?? '';
    made.dispose();
    if (/Hairline/.test(kind)) m.material = hairMat;
    else if (/Glass/.test(kind)) m.material = glassMat;
    else if (/Graphite/.test(kind)) m.material = graphiteMat;
    else if (/Metal/.test(kind)) m.material = metalMat;
  });
  for (const name of templates) { const o = byName(name); if (o) o.visible = false; }

  /* ---------- where each layer is, read from the model ---------- */
  const box = new Box3();
  const level = (name: string) => {
    const o = byName(name);
    if (!o) return { y: 0, top: 0, bottom: 0, half: 0.5, centre: new Vector3() };
    box.setFromObject(o);
    return { y: (box.min.y + box.max.y) / 2, top: box.max.y, bottom: box.min.y, half: box.max.x, centre: box.getCenter(new Vector3()) };
  };
  const filterA = level('FilterA');
  const filterB = level('FilterB');
  const lattice = level('Lattice');
  const cage = level('Cage');
  const base = level('Base');
  const intake = level('Intake');

  /* the layers drift a little, each on its own */
  const drifting = [
    ['Intake'], ['FilterA', 'FilterAGrid', 'FilterARim'], ['FilterB', 'FilterBGrid', 'FilterBRim'], ['Lattice', 'Ticks'],
  ].map(names => names.map(byName).filter((o): o is Object3D => !!o).map(o => ({ o, y: o.position.y })));

  /* ---------- the instanced parts ---------- */
  const instanced = (name: string, mat: Material, count: number) => {
    const m = meshOf(name);
    const inst = new InstancedMesh(m ? bake(m) : new Mesh().geometry, mat, count);
    inst.frustumCulled = false;
    for (let i = 0; i < count; i++) inst.setColorAt(i, new Color(0xffffff));
    spin.add(inst);
    return inst;
  };
  const frags = instanced('Fragment', fragMat, ITEMS);
  const cells = instanced('CoreCell', cellMat, 27);
  const bars = instanced('Bar', barMat, BARS * BARS);
  const caps = instanced('Cap', capMat, BARS * BARS);

  const mtx = new Matrix4();
  const pos = new Vector3();
  const quat = new Quaternion();
  const scl = new Vector3();
  const ident = new Quaternion();

  /* the core's 3 x 3 x 3 cells, still */
  const cellSize = 0.074; const cellPitch = 0.122;
  const cellAt = Array.from({ length: 27 }, (_, k) =>
    new Vector3((k % 3) - 1, Math.floor(k / 3) % 3 - 1, Math.floor(k / 9) - 1).multiplyScalar(cellPitch).add(cage.centre));
  cellAt.forEach((at, k) => cells.setMatrixAt(k, mtx.compose(at, ident, scl.setScalar(cellSize))));
  /* the result's bars, on the plate's grid */
  const pitch = (2 * (base.half - 0.06)) / BARS;
  const barXZ = HEIGHTS.map((_, k) => new Vector3(
    -base.half + 0.06 + pitch * ((k % BARS) + 0.5), 0, -base.half + 0.06 + pitch * (Math.floor(k / BARS) + 0.5),
  ));
  const barH = HEIGHTS.map(() => 0.012);
  const barTo = HEIGHTS.map(() => 0.012);
  const capFlash = HEIGHTS.map(() => 0);

  /* the lattice's openings, and where each column meets the core */
  const inner = lattice.half - 0.05;
  const opening = (c: number) => new Vector3(
    -inner + (2 * inner) * ((c % GRID) + 0.5) / GRID, 0, -inner + (2 * inner) * (Math.floor(c / GRID) + 0.5) / GRID,
  );
  const ports = Array.from({ length: GRID * GRID }, (_, c) => opening(c).multiplyScalar(0.36));
  const openings = Array.from({ length: GRID * GRID }, (_, c) => opening(c));

  /* ---------- the fragments ---------- */
  const rand = (a: number, b: number) => a + Math.random() * (b - a);
  const items: Item[] = Array.from({ length: ITEMS }, () => ({
    from: new Vector3(), at: 0, reject: 0, cell: 0, q0: new Quaternion(), axis: new Vector3(0, 1, 0), spin: 0,
    shape: new Vector3(), crossed: 0, arrived: false, cycle: -1,
  }));
  let deals = 0;
  const deal = (it: Item, cycle: number) => {
    const a = rand(0, Math.PI * 2);
    const r = rand(0.22, 0.95) * intake.half;
    it.from.set(Math.cos(a) * r, rand(intake.top + 0.18, intake.top + 0.7), Math.sin(a) * r);
    const roll = Math.random();
    it.reject = roll < REJECT[0] ? 1 : roll < REJECT[0] + (1 - REJECT[0]) * REJECT[1] ? 2 : 0;
    it.cell = (deals * 7) % (GRID * GRID);
    deals += 1;
    it.q0.setFromAxisAngle(new Vector3(rand(-1, 1), rand(-1, 1), rand(-1, 1)).normalize(), rand(0, Math.PI));
    it.axis.set(rand(-1, 1), rand(-1, 1), rand(-1, 1)).normalize();
    it.spin = rand(0.4, 0.9) * (Math.random() < 0.5 ? -1 : 1);
    const s = SHAPES[Math.floor(Math.random() * SHAPES.length)];
    const j = rand(0.8, 1.2);
    it.shape.set(s[0] * j, s[1] * j, s[2] * j);
    it.arrived = false;
    it.cycle = cycle;
  };
  items.forEach((it, i) => { it.at = i / ITEMS + rand(-0.008, 0.008); deal(it, -1); });

  /* ---------- light: the core's glow, the marks, the packets ---------- */
  const dot = softDot();
  const marks = glowPoints(ITEMS, dot, 0.07);   // follow each fragment
  const sparks = glowPoints(27, dot, 0.22);     // a core cell, lit
  cellAt.forEach((at, k) => sparks.pos.set([at.x, at.y, at.z], k * 3));
  const packets = glowPoints(8, dot, 0.08);     // core -> result
  const halo = glowPoints(1, dot, 1.2);
  halo.pos.set([cage.centre.x, cage.centre.y, cage.centre.z]);
  spin.add(marks.points, sparks.points, packets.points, halo.points);
  const heart = new PointLight(0xff2020, 3, 2.2, 1.8);
  heart.position.copy(cage.centre);
  spin.add(heart);
  const flights: { bar: number; start: number; live: boolean }[] = Array.from({ length: 8 }, () => ({ bar: 0, start: 0, live: false }));

  /* ---------- theme ---------- */
  let theme: Theme = opts.theme;
  const red = new Color();
  const rawC = new Color();
  const goneC = new Color();
  const barC = new Color();
  const cellC = new Color();
  const paint = () => {
    const p = PALETTE[theme];
    metalMat.color.set(p.metal);
    metalMat.envMapIntensity = p.metalEnv;
    graphiteMat.color.set(p.graphite);
    graphiteMat.opacity = p.graphiteOpacity;
    glassMat.color.set(p.glass);
    glassMat.opacity = p.glassOpacity;
    hairMat.color.set(p.hairline);
    hairMat.opacity = p.hairlineOpacity;
    barMat.color.set(p.bar);
    cellMat.emissive.set(p.cellGlow);
    barC.set(p.bar);
    cellC.set(p.cell);
    red.set(p.red);
    rawC.set(p.raw);
    goneC.set(p.removed);
    const blend = theme === 'dark' ? AdditiveBlending : NormalBlending;
    for (const g of [marks, sparks, packets, halo]) {
      g.mat.blending = blend;
      g.mat.uniforms.color.value.copy(red);
      g.mat.needsUpdate = true;
    }
  };
  paint();

  /* ---------- framing: the whole piece, as it turns, in view ---------- */
  const radius = intake.half * Math.SQRT2;
  const keyPoints: Vector3[] = [];
  for (const y of [intake.top + 0.72, base.bottom]) {
    for (let k = 0; k < 8; k++) keyPoints.push(new Vector3(Math.cos(k * Math.PI / 4) * radius, y, Math.sin(k * Math.PI / 4) * radius));
  }
  const target = new Vector3(0, (intake.top + base.bottom) / 2, 0);
  const pitchAngle = 0.3;
  let distance = 10;
  const view = framer(camera, target, keyPoints, { x: 0.78, y: 0.84 });
  stage.onResize((w, h) => {
    distance = view.frame(0, pitchAngle, w, h);
    const scale = pointScale(camera, h, renderer.getPixelRatio());
    for (const g of [marks, sparks, packets, halo]) g.mat.uniforms.scale.value = scale;
  });

  const lean = pointerLean();

  /* ---------- the loop ---------- */
  let speed = 1;
  let goal = 1;
  let clock = 0;          // the piece's own time: slows while the learner types
  let flash = 0;
  let written = 0;        // bars raised in this round
  let holdUntil = -1;
  let settleUntil = -1;
  const cellGlow = new Float32Array(27);
  const c = new Color();
  const from = new Vector3();
  const to = new Vector3();
  const lane = new Vector3();

  const arrive = (it: Item) => {
    it.arrived = true;
    flash = Math.min(1, flash + 0.45);
    cellGlow[(it.cell * 5 + it.cycle * 3 + 13) % 27] = 1;
    if (holdUntil > 0 || settleUntil > 0 || written >= BARS * BARS) return;
    const f = flights.find(x => !x.live);
    if (!f) return;
    f.bar = written;
    f.start = clock;
    f.live = true;
    written += 1;
  };

  stage.onFrame((t, dt) => {
    speed += (goal - speed) * Math.min(1, dt * 2.5);
    const step = dt * speed;
    clock += step;

    /* entrance: 1.8 s, scale and settle */
    const intro = smooth(t / 1.8);
    spin.scale.setScalar(0.94 + 0.06 * intro);
    spin.rotation.y += step * 0.05;
    spin.position.y = Math.sin(t * 0.55) * 0.03;
    drifting.forEach((parts, k) => {
      const dy = Math.sin(t * 0.5 + k * 1.3) * 0.012 + (1 - intro) * 0.06 * (k + 1);
      for (const { o, y } of parts) o.position.y = y + dy;
    });

    lean.step(dt);
    tilt.rotation.y = lean.x * 0.16;
    tilt.rotation.x = lean.y * 0.08;
    view.place(0, pitchAngle, distance);

    /* the fragments */
    for (let i = 0; i < ITEMS; i++) {
      const it = items[i];
      const run = clock / CYCLE + it.at;
      const cycle = Math.floor(run);
      const u = run - cycle;
      if (cycle !== it.cycle) deal(it, cycle);
      let shown = 1;
      let order = 0;   // 0 raw .. 1 aligned
      let warmth = 0;  // 0 graphite .. 1 red
      let glow = 0;
      const yA = filterA.top + it.shape.y / 2;
      const yB = filterB.top + it.shape.y / 2;
      if (u < U_A) {
        const f = u / U_A;
        pos.set(it.from.x * (1 - 0.15 * f), it.from.y + (yA - it.from.y) * f, it.from.z * (1 - 0.15 * f));
        pos.x += Math.sin(clock * 0.7 + i) * 0.02 * (1 - f);
        shown = smooth(u / 0.04);
      } else if (it.reject === 1 && u < U_A + 0.1) {
        /* removed by the first filter: it stops on the glass and fades */
        pos.set(it.from.x * 0.85, yA, it.from.z * 0.85);
        shown = 1 - smooth((u - U_A) / 0.1);
        order = -1;
      } else if (it.reject === 1) {
        shown = 0;
      } else if (u < U_B) {
        const f = (u - U_A) / (U_B - U_A);
        pos.set(it.from.x * (0.85 - 0.15 * f), yA + (yB - yA) * f, it.from.z * (0.85 - 0.15 * f));
        glow = Math.exp(-f * 9) * 0.9;
      } else if (it.reject === 2 && u < U_B + 0.1) {
        pos.set(it.from.x * 0.7, yB, it.from.z * 0.7);
        shown = 1 - smooth((u - U_B) / 0.1);
        order = -1;
      } else if (it.reject === 2) {
        shown = 0;
      } else if (u < U_T) {
        /* into place: square, upright, the same size, over its opening */
        const f = smooth((u - U_B) / (U_T - U_B));
        lane.copy(openings[it.cell]);
        pos.set(
          it.from.x * 0.7 + (lane.x - it.from.x * 0.7) * f,
          yB + (lattice.top + 0.03 - yB) * ((u - U_B) / (U_T - U_B)),
          it.from.z * 0.7 + (lane.z - it.from.z * 0.7) * f,
        );
        order = f;
        warmth = 0.15 * f;
        glow = Math.exp(-((u - U_B) / (U_T - U_B)) * 9) * 0.9;
      } else if (u < U_L) {
        const f = (u - U_T) / (U_L - U_T);
        lane.copy(openings[it.cell]);
        pos.set(lane.x, lattice.top + 0.03 + (lattice.bottom - 0.02 - lattice.top - 0.03) * f, lane.z);
        order = 1;
        warmth = 0.15 + 0.15 * f;
        glow = 0.15 * f;
      } else if (u < U_C) {
        /* down to the core in ordered columns, warming to red */
        const f = (u - U_L) / (U_C - U_L);
        from.copy(openings[it.cell]).setY(lattice.bottom - 0.02);
        to.copy(ports[it.cell]).setY(cage.top - 0.02);
        pos.copy(from).lerp(to, f);
        order = 1;
        warmth = 0.3 + 0.7 * f;
        glow = 0.15 + 0.6 * f;
        shown = 1 - smooth((f - 0.85) / 0.15) * 0.6;
      } else {
        if (!it.arrived) arrive(it);
        shown = 0;
      }

      /* shape: loose and tumbling when raw, a small upright cube once ordered */
      const o = Math.max(0, order);
      quat.setFromAxisAngle(it.axis, clock * it.spin * (1 - o)).multiply(it.q0);
      quat.slerp(ident, o);
      const cube = 0.04 - 0.012 * warmth;
      scl.set(
        it.shape.x + (cube - it.shape.x) * o,
        it.shape.y + (cube - it.shape.y) * o,
        it.shape.z + (cube - it.shape.z) * o,
      ).multiplyScalar(shown * intro);
      frags.setMatrixAt(i, mtx.compose(pos, quat, scl));
      if (order < 0) c.copy(rawC).lerp(goneC, 1 - shown);
      else c.copy(rawC).lerp(red, warmth);
      frags.setColorAt(i, c);
      marks.pos.set([pos.x, pos.y, pos.z], i * 3);
      marks.alpha[i] = intro * glow * shown;
    }
    frags.instanceMatrix.needsUpdate = true;
    if (frags.instanceColor) frags.instanceColor.needsUpdate = true;
    marks.geo.attributes.position.needsUpdate = true;
    marks.geo.attributes.alpha.needsUpdate = true;

    /* the core: its cells glow as data arrives, and settle */
    for (let k = 0; k < 27; k++) {
      cellGlow[k] = Math.max(0, cellGlow[k] - step * 0.7);
      cells.setColorAt(k, c.copy(cellC).multiplyScalar(0.75 + 0.9 * cellGlow[k]));
      sparks.alpha[k] = intro * 0.42 * cellGlow[k] * cellGlow[k];
    }
    if (cells.instanceColor) cells.instanceColor.needsUpdate = true;
    sparks.geo.attributes.alpha.needsUpdate = true;
    flash = Math.max(0, flash - step * 0.9);
    const breathe = 0.5 + 0.5 * Math.sin(clock * 0.9);
    const p = PALETTE[theme];
    heart.intensity = intro * p.heart * (2.4 + 1.2 * breathe + 2.4 * flash);
    halo.alpha[0] = intro * p.glow * (0.32 + 0.08 * breathe + 0.2 * flash);
    halo.geo.attributes.alpha.needsUpdate = true;

    /* packets from the core to the result, each raising one bar */
    let k = 0;
    for (const f of flights) {
      if (f.live) {
        const g = (clock - f.start) / PACKET;
        const b = f.bar;
        from.copy(cage.centre).setY(cage.bottom);
        from.x += barXZ[b].x * 0.3;
        from.z += barXZ[b].z * 0.3;
        to.set(barXZ[b].x, base.top + barH[b] + 0.012, barXZ[b].z);
        pos.copy(from).lerp(to, smooth(g));
        packets.pos.set([pos.x, pos.y, pos.z], k * 3);
        packets.alpha[k] = intro * Math.min(1, g * 6) * (1 - smooth((g - 0.85) / 0.15));
        if (g >= 1) {
          f.live = false;
          barTo[b] = HEIGHTS[b];
          capFlash[b] = 1;
          if (b === BARS * BARS - 1) holdUntil = clock + HOLD;
        }
      } else packets.alpha[k] = 0;
      k += 1;
    }
    packets.geo.attributes.position.needsUpdate = true;
    packets.geo.attributes.alpha.needsUpdate = true;
    if (holdUntil > 0 && clock > holdUntil) {
      holdUntil = -1;
      settleUntil = clock + 3;
      for (let b = 0; b < barTo.length; b++) barTo[b] = 0.012;
    }
    if (settleUntil > 0 && clock > settleUntil) { settleUntil = -1; written = 0; }

    for (let b = 0; b < HEIGHTS.length; b++) {
      barH[b] += (barTo[b] - barH[b]) * Math.min(1, step * (barTo[b] > barH[b] ? 2.2 : 1.2));
      capFlash[b] = Math.max(0, capFlash[b] - step * 0.8);
      const filled = Math.min(1, (barH[b] - 0.012) / Math.max(0.001, HEIGHTS[b] - 0.012));
      pos.set(barXZ[b].x, base.top, barXZ[b].z);
      bars.setMatrixAt(b, mtx.compose(pos, ident, scl.set(pitch * 0.54, barH[b], pitch * 0.54)));
      pos.y = base.top + barH[b] + 0.002;
      caps.setMatrixAt(b, mtx.compose(pos, ident, scl.set(pitch * 0.54, 0.004, pitch * 0.54)));
      /* an empty place is plain; a raised bar wears a red top, brighter as it lands */
      caps.setColorAt(b, c.copy(barC).lerp(red, filled * (0.42 + 0.58 * capFlash[b])));
    }
    bars.instanceMatrix.needsUpdate = true;
    caps.instanceMatrix.needsUpdate = true;
    if (caps.instanceColor) caps.instanceColor.needsUpdate = true;
  });

  stage.start();

  return {
    setTheme(next) { if (next !== theme) { theme = next; paint(); } },
    setCalm(calm) { goal = calm ? 0.3 : 1; },
    destroy() {
      lean.dispose();
      dot.dispose();
      stage.destroy();
    },
  };
}
