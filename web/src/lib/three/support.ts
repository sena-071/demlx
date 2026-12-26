/* ============================================================
   DEMLX — may this visitor have a live 3D scene?
   Kept apart from stage.ts on purpose: the pages import these checks
   at once, and three.js must only arrive with the scene itself.
   ============================================================ */

/** Can this browser draw WebGL at all? (a throwaway context, released at once) */
export function webglAvailable(): boolean {
  try {
    const c = document.createElement('canvas');
    const gl = c.getContext('webgl2') ?? c.getContext('webgl');
    if (!gl) return false;
    (gl as WebGLRenderingContext).getExtension('WEBGL_lose_context')?.loseContext();
    return true;
  } catch {
    return false;
  }
}

/** Is this device worth a live scene? A guess from what the browser tells. */
export function capableDevice(): boolean {
  const nav = navigator as Navigator & { deviceMemory?: number; connection?: { saveData?: boolean } };
  if (nav.connection?.saveData) return false;
  if (typeof nav.deviceMemory === 'number' && nav.deviceMemory < 4) return false;
  if (typeof nav.hardwareConcurrency === 'number' && nav.hardwareConcurrency < 4) return false;
  return true;
}
