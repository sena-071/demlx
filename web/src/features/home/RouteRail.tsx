import { useEffect, useRef, useState } from 'react';
import { Reveal } from '@/components/ui/Reveal';
import { useReducedMotion } from '@/hooks/useMediaQuery';

interface Stage {
  n: string;
  tag: string;
  title: string;
  copy: string;
}

const STAGES: Stage[] = [
  {
    n: '01', tag: 'foundations', title: 'Learn to write code',
    copy: 'Python from the very first line. Variables, control flow, functions and the data structures the rest of the route is written in.',
  },
  {
    n: '02', tag: 'data', title: 'Make raw data usable',
    copy: 'Query it with SQL other people can rely on, then face the messy reality with pandas: missing values, duplicate rows, types nobody documented.',
  },
  {
    n: '03', tag: 'pipelines', title: 'Make it run without you',
    copy: 'Move data from source to destination the same way twice: extract, transform, load, test, and put the whole thing on a schedule.',
  },
  {
    n: '04', tag: 'models', title: 'Teach a model to predict',
    copy: 'The statistics you genuinely use, then the core algorithms explained with code rather than notation: regression, classification, trees.',
  },
  {
    n: '05', tag: 'proof', title: 'Show what you can do',
    copy: 'Evaluate a model honestly, finish the track assessment, and walk away with work you can put in front of somebody and defend.',
  },
];

/**
 * The descent rail: a line that fills red as the section scrolls past,
 * with each stage settling into place when it reaches the reader.
 */
export function RouteRail() {
  const railRef = useRef<HTMLDivElement>(null);
  const [seen, setSeen] = useState<Set<number>>(new Set());
  const reduced = useReducedMotion();

  useEffect(() => {
    const rail = railRef.current;
    if (!rail) return;

    if (reduced || !('IntersectionObserver' in window)) {
      setSeen(new Set(STAGES.map((_, i) => i)));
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
  }, [reduced]);

  return (
    <section className="section-tight" id="route">
      <div className="wrap">
        <Reveal className="section-head">
          <p className="spec">the route</p>
          <h2>Five stages, one direction.</h2>
          <p className="lead">
            Each stage assumes only what the one before it taught you. No gaps to fill on your own,
            no prerequisites hiding between the lines.
          </p>
        </Reveal>

        <div className="route" id="route-rail" ref={railRef}>
          <span className="route-line" aria-hidden="true"><i /></span>
          <ol className="route-steps">
            {STAGES.map((stage, i) => (
              <li className={`route-step${seen.has(i) ? ' in' : ''}`} key={stage.n} data-index={i}>
                <span className="route-node" aria-hidden="true" />
                <article className="route-card">
                  <span className="ghost" aria-hidden="true">{stage.n}</span>
                  <p className="stage">{stage.tag}</p>
                  <h3>{stage.title}</h3>
                  <p>{stage.copy}</p>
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
