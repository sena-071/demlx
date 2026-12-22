import { useEffect, useRef, useState } from 'react';
import { Reveal } from '@/components/ui/Reveal';
import { useCopy } from '@/hooks/useLocale';
import { useReducedMotion } from '@/hooks/useMediaQuery';

/* the wording lives in data/locale.ts; the number is just the position */
const ordinal = (i: number) => String(i + 1).padStart(2, '0');

/**
 * The descent rail: a line that fills red as the section scrolls past,
 * with each stage settling into place when it reaches the reader.
 */
export function RouteRail() {
  const t = useCopy();
  const railRef = useRef<HTMLDivElement>(null);
  const [seen, setSeen] = useState<Set<number>>(new Set());
  const reduced = useReducedMotion();
  /* the steps are rebuilt when the language changes, so the observer has
     to be pointed at the new nodes; the old ones are detached and silent */
  const steps = t.stages.length;

  useEffect(() => {
    const rail = railRef.current;
    if (!rail) return;

    if (reduced || !('IntersectionObserver' in window)) {
      setSeen(new Set(Array.from({ length: steps }, (_, i) => i)));
      rail.style.setProperty('--fill', '1');
      return;
    }

    const spy = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        const index = Number((entry.target as HTMLElement).dataset.index);
        setSeen(current => (current.has(index) ? current : new Set(current).add(index)));
      });
    }, { rootMargin: '-12% 0px -18% 0px' });

    rail.querySelectorAll('.route-step').forEach(step => spy.observe(step));

    let ticking = false;
    const paint = () => {
      ticking = false;
      const r = rail.getBoundingClientRect();
      const p = (window.innerHeight * 0.62 - r.top) / Math.max(1, r.height);
      rail.style.setProperty('--fill', Math.max(0, Math.min(1, p)).toFixed(3));
    };
    const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(paint); } };

    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', paint, { passive: true });
    paint();

    return () => {
      spy.disconnect();
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('resize', paint);
    };
  }, [reduced, steps]);

  return (
    <section className="section-tight" id="route">
      <div className="wrap">
        <Reveal className="section-head">
          <p className="spec">{t.route.spec}</p>
          <h2>{t.route.head}</h2>
          <p className="lead">{t.route.lead}</p>
        </Reveal>

        <div className="route" id="route-rail" ref={railRef}>
          <span className="route-line" aria-hidden="true"><i /></span>
          <ol className="route-steps">
            {t.stages.map((stage, i) => (
              <li className={`route-step${seen.has(i) ? ' in' : ''}`} key={i} data-index={i}>
                <span className="route-node" aria-hidden="true" />
                <article className="route-card">
                  <span className="ghost" aria-hidden="true">{ordinal(i)}</span>
                  <p className="stage">{stage.tag}</p>
                  <h3>{stage.t}</h3>
                  <p>{stage.p}</p>
                </article>
              </li>
            ))}
          </ol>
          <span className="route-end" aria-hidden="true" />
        </div>
      </div>
    </section>
  );
}
