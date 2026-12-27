/* ============================================================
   DEMLX — the parts the site's 3D scenes share (lib/three/heroNetwork.ts,
   heroPipeline.ts, authSculpture.ts): the red of the signal, the glowing
   points that carry it, the easing, a Blender template made ready for
   instancing, the framing of a scene in its canvas, and the lean
   towards a desktop pointer.
   ============================================================ */
import {
  AdditiveBlending, BufferAttribute, BufferGeometry, Color, Matrix3, Mesh, PerspectiveCamera, Points, ShaderMaterial,
  Texture, Vector3,
} from 'three';

export const RED = new Color(0xff1a1a);

export const smooth = (x: number) => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };

/** A mesh's geometry with its own node transform baked in, in plain floats
    (the compressed file stores quantized positions under a scale): a
    Blender template, ready to be instanced. */
export function bake(mesh: Mesh): BufferGeometry {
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

/** Points that fade one by one: pulses, packets and glows. Size is in
    world units; set uniforms.scale from the canvas height on resize. */
export function glowPoints(count: number, map: Texture, size: number) {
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

/** The point size scale for a canvas of height h. */
export const pointScale = (camera: PerspectiveCamera, h: number, dpr: number) =>
  (h * dpr) / (2 * Math.tan((camera.fov * Math.PI) / 360));

/** An orbit round `target`, and the framing that fits `keyPoints` in the
    canvas (all of them within fit.x / fit.y of the edges, in clip space)
    and places what is drawn by moving the view window, not the camera:
    centred, or with its right edge at fit.x (align 'right'). */
export function framer(
  camera: PerspectiveCamera, target: Vector3, keyPoints: Vector3[],
  fit: { x: number; y: number; align?: 'centre' | 'right' } = { x: 0.97, y: 0.9 },
) {
  const ndc = new Vector3();
  const place = (yaw: number, pitch: number, d: number) => {
    camera.position.set(
      target.x + d * Math.sin(yaw) * Math.cos(pitch),
      target.y + d * Math.sin(pitch),
      target.z + d * Math.cos(yaw) * Math.cos(pitch),
    );
    camera.lookAt(target);
    camera.updateMatrixWorld();
  };
  const bounds = () => {
    let x0 = Infinity; let x1 = -Infinity; let y0 = Infinity; let y1 = -Infinity;
    for (const k of keyPoints) {
      ndc.copy(k).project(camera);
      x0 = Math.min(x0, ndc.x); x1 = Math.max(x1, ndc.x);
      y0 = Math.min(y0, ndc.y); y1 = Math.max(y1, ndc.y);
    }
    return { x0, x1, y0, y1 };
  };
  /** returns the distance that fits; the view window is set for w x h */
  const frame = (yaw: number, pitch: number, w: number, h: number) => {
    camera.clearViewOffset();
    let lo = 3; let hi = 40;
    for (let i = 0; i < 24; i++) {
      const mid = (lo + hi) / 2;
      place(yaw, pitch, mid);
      const b = bounds();
      if ((b.x1 - b.x0) / 2 <= fit.x && (b.y1 - b.y0) / 2 <= fit.y) hi = mid; else lo = mid;
    }
    place(yaw, pitch, hi);
    const b = bounds();
    const dx = fit.align === 'right' ? b.x1 - fit.x : (b.x1 + b.x0) / 2;
    camera.setViewOffset(w, h, (dx / 2) * w, -((b.y1 + b.y0) / 4) * h, w, h);
    return hi;
  };
  return { place, frame };
}

/** Where a desktop pointer is, -1..1 on each axis, eased; still elsewhere. */
export function pointerLean() {
  const lean = { x: 0, y: 0, tx: 0, ty: 0 };
  const fine = window.matchMedia('(pointer: fine)').matches;
  const onPointer = (e: PointerEvent) => {
    lean.tx = (e.clientX / window.innerWidth - 0.5) * 2;
    lean.ty = (e.clientY / window.innerHeight - 0.5) * 2;
  };
  if (fine) window.addEventListener('pointermove', onPointer, { passive: true });
  return {
    get x() { return lean.x; },
    get y() { return lean.y; },
    step(dt: number) {
      lean.x += (lean.tx - lean.x) * Math.min(1, dt * 2);
      lean.y += (lean.ty - lean.y) * Math.min(1, dt * 2);
    },
    dispose() { if (fine) window.removeEventListener('pointermove', onPointer); },
  };
}
