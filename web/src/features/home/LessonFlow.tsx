import { useEffect, useRef, useState } from 'react';
import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { useCopy } from '@/hooks/useLocale';


/** The four moves of every lesson. The nodes light in sequence on arrival. */
export function LessonFlow() {
  const t = useCopy();
  const ref = useRef<HTMLDivElement>(null);
  const [lit, setLit] = useState(0);
  const count = t.flow.steps.length;

  useEffect(() => {
    const node = ref.current;
    if (!node || !('IntersectionObserver' in window)) { setLit(count); return; }
    const timers: number[] = [];
    const io = new IntersectionObserver(([entry], obs) => {
      if (!entry.isIntersecting) return;
      obs.disconnect();
      Array.from({ length: count }).forEach((_, i) => {
        timers.push(window.setTimeout(() => setLit(n => Math.max(n, i + 1)), i * 160));
      });
    }, { threshold: 0.4 });
    io.observe(node);
    return () => { io.disconnect(); timers.forEach(clearTimeout); };
  }, [count]);

  return (
    <section className="section-tight">
      <div className="wrap">
        <Reveal className="section-head">
          <p className="spec">{t.eyebrows.flow}</p>
          <h2>{t.flow.head}</h2>
        </Reveal>

        <div className="flow" id="flow" ref={ref}>
          {t.flow.steps.map((step, i) => (
            <div className={`flow-step${i < lit ? ' lit' : ''}`} key={step.t}>
              <div className="flow-top">
                <span className="flow-n" aria-hidden="true">{String(i + 1).padStart(2, '0')}</span>
                <h4>{step.t}</h4>
              </div>
              <p>{step.p}</p>
            </div>
          ))}
        </div>

        <Reveal className="offer">
          {t.flow.offer.map((card, i) => (
            <div className="offer-card" key={card.t}>
              <span className="offer-tile" aria-hidden="true"><Icon name={(['path', 'code', 'assessment', 'users'] as const)[i]} /></span>
              <div><h4>{card.t}</h4><p>{card.p}</p></div>
            </div>
          ))}
        </Reveal>
      </div>
    </section>
  );
}
