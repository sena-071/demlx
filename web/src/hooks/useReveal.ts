import { useEffect, useRef } from 'react';

/**
 * The DEMLX reveal-on-scroll pattern: children fade up in sequence the
 * first time the block reaches the viewport. Pure CSS after the class
 * lands, so it costs nothing afterwards.
 */
export function useReveal<T extends HTMLElement>() {
  const ref = useRef<T>(null);

  useEffect(() => {
    const node = ref.current;
    if (!node) return;

    Array.from(node.children).forEach((child, i) => {
      (child as HTMLElement).style.setProperty('--i', String(i));
    });

    if (!('IntersectionObserver' in window)) {
      node.classList.add('in', 'done');
      return;
    }

    const io = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        node.classList.add('in');
        io.unobserve(node);
        window.setTimeout(() => node.classList.add('done'), node.children.length * 60 + 800);
      });
      /* Fire on first contact rather than on a fraction of the block. A
         ratio threshold is unreachable for anything much taller than the
         viewport - a 1000px section needed 120px on screen before it would
         appear - which left tall blocks blank even while visibly on screen.
         The negative bottom margin still holds the reveal until the block
         has properly entered, so the animation reads the same. */
    }, { threshold: 0, rootMargin: '0px 0px -5% 0px' });

    io.observe(node);
    return () => io.disconnect();
  }, []);

  return ref;
}
