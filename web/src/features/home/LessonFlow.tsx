import { useEffect, useRef, useState } from 'react';
import { Reveal } from '@/components/ui/Reveal';
import { useCopy } from '@/hooks/useLocale';
import { useReducedMotion } from '@/hooks/useMediaQuery';

/**
 * The four moves of every lesson, read as one sequence: four stages in a
 * row joined by a thin line on larger screens, one column down the same
 * line on phones. Each stage settles in as it reaches the reader (once;
 * on larger screens the four arrive together, a beat apart), and at once
 * under reduced motion or without IntersectionObserver.
 */
export function LessonFlow() {
  const t = useCopy();
  const ref = useRef<HTMLOListElement>(null);
  const [lit, setLit] = useState<ReadonlySet<number>>(() => new Set());
  const reduced = useReducedMotion();
  const count = t.flow.steps.length;

  useEffect(() => {
    const list = ref.current;
    if (!list) return;
    if (reduced || !('IntersectionObserver' in window)) {
      setLit(new Set(Array.from({ length: count }, (_, i) => i)));
      return;
    }
    const io = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        io.unobserve(entry.target);
        const index = Number((entry.target as HTMLElement).dataset.index);
        setLit(current => (current.has(index) ? current : new Set(current).add(index)));
      });
    }, { rootMargin: '0px 0px -12% 0px' });
    list.querySelectorAll('.flow-step').forEach(step => io.observe(step));
    return () => io.disconnect();
  }, [reduced, count]);

  return (
    <section className="section-tight flow-section">
      <div className="wrap">
        <Reveal className="section-head">
          <p className="spec">{t.eyebrows.flow}</p>
          <h2>{t.flow.head}</h2>
        </Reveal>

        <ol className="flow" id="flow" ref={ref}>
          {t.flow.steps.map((step, i) => (
            <li
              className={`flow-step${lit.has(i) ? ' lit' : ''}`}
              key={i}
              data-index={i}
              style={{ ['--i' as string]: i }}
            >
              <span className="flow-n" aria-hidden="true">{String(i + 1).padStart(2, '0')}</span>
              <span className="flow-node" aria-hidden="true" />
              <h3>{step.t}</h3>
              <p>{step.p}</p>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}
