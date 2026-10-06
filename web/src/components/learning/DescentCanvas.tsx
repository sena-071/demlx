import { useEffect, useRef } from 'react';
import { mountDescent } from '@/lib/descent';
import type { DescentOptions } from '@/lib/descent';

/**
 * The DEMLX hero: points fall, gather into streams and resolve into one
 * red core. The canvas pauses off screen and renders a single frame when
 * the visitor asks for reduced motion.
 */
export function DescentCanvas(options: DescentOptions) {
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const handle = mountDescent(ref.current, options);
    return () => handle?.destroy();
    // options are literals at every call site; the canvas re-reads them on refresh
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return <canvas className="descent" id="descent" aria-hidden="true" ref={ref} />;
}
