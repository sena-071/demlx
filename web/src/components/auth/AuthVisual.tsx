import { useEffect, useRef, useState } from 'react';
import { mountFit } from '@/lib/fit';

const WIDE = '(min-width: 1024px)';

/**
 * The sign-in pages' visual (lib/fit.ts). Wide screens get the full plot,
 * learning one data set after another; phones get a quieter version behind
 * the heading that fits once and then holds still.
 */
export function AuthVisual() {
  const ref = useRef<HTMLCanvasElement>(null);
  const [wide, setWide] = useState(() => window.matchMedia(WIDE).matches);

  useEffect(() => {
    const mq = window.matchMedia(WIDE);
    const onChange = () => setWide(mq.matches);
    mq.addEventListener('change', onChange);
    return () => mq.removeEventListener('change', onChange);
  }, []);

  useEffect(() => {
    const fit = mountFit(ref.current, wide
      ? { loop: true, points: 48, centerY: 0.44, spanY: 0.24, marginX: 0.08 }
      : { loop: false, points: 30, centerY: 0.36, spanY: 0.18, marginX: 0.04, maxDpr: 1.5 });
    return () => fit?.destroy();
  }, [wide]);

  return <canvas className="auth-fit" ref={ref} />;
}
