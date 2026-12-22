import { useEffect, useRef, useState } from 'react';
import { useReducedMotion } from './useMediaQuery';

/** Count a number up once, when it first scrolls into view. */
export function useCountUp<T extends HTMLElement = HTMLDivElement>(target: number, duration = 900) {
  const ref = useRef<T>(null);
  const [value, setValue] = useState(0);
  const reduced = useReducedMotion();

  useEffect(() => {
    const node = ref.current;
    if (!node) return;
    if (reduced || !('IntersectionObserver' in window)) { setValue(target); return; }

    let frame = 0;
    const io = new IntersectionObserver(([entry], obs) => {
      if (!entry.isIntersecting) return;
      obs.disconnect();
      const started = performance.now();
      const tick = (now: number) => {
        const p = Math.min(1, (now - started) / duration);
        setValue(Math.round(target * (1 - Math.pow(1 - p, 3))));
        if (p < 1) frame = requestAnimationFrame(tick);
      };
      frame = requestAnimationFrame(tick);
    }, { threshold: 0.6 });

    io.observe(node);
    return () => { io.disconnect(); cancelAnimationFrame(frame); };
  }, [target, duration, reduced]);

  return { ref, value };
}
