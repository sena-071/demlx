import { useEffect, useRef, useState } from 'react';
import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';

const STEPS = [
  { title: 'Read', copy: 'A short explanation in plain words, with the idea stated before the syntax.' },
  { title: 'See', copy: 'Real code you can follow line by line, with its output right beside it.' },
  { title: 'Write', copy: 'An exercise you solve yourself, checked against the expected result.' },
  { title: 'Check', copy: 'A quiz to close the module, with an explanation behind every answer.' },
];

/** The four moves of every lesson. The nodes light in sequence on arrival. */
export function LessonFlow() {
  const ref = useRef<HTMLDivElement>(null);
  const [lit, setLit] = useState(0);

  useEffect(() => {
    const node = ref.current;
    if (!node || !('IntersectionObserver' in window)) { setLit(STEPS.length); return; }
    const timers: number[] = [];
    const io = new IntersectionObserver(([entry], obs) => {
      if (!entry.isIntersecting) return;
      obs.disconnect();
      STEPS.forEach((_, i) => {
        timers.push(window.setTimeout(() => setLit(n => Math.max(n, i + 1)), i * 160));
      });
    }, { threshold: 0.4 });
    io.observe(node);
    return () => { io.disconnect(); timers.forEach(clearTimeout); };
  }, []);

  return (
    <section className="section-tight">
      <div className="wrap">
        <Reveal className="section-head">
          <h2>Every lesson has the same shape, so you always know where you are.</h2>
        </Reveal>

        <div className="flow" id="flow" ref={ref}>
          {STEPS.map((step, i) => (
            <div className={`flow-step${i < lit ? ' lit' : ''}`} key={step.title}>
              <span className="node" aria-hidden="true" />
              <h4>{step.title}</h4>
              <p>{step.copy}</p>
            </div>
          ))}
        </div>

        <Reveal className="offer">
          <div className="offer-card">
            <Icon name="path" />
            <div><h4>A single path</h4><p>Course order decided for you, with your position saved as you go.</p></div>
          </div>
          <div className="offer-card">
            <Icon name="code" />
            <div><h4>Exercises that check themselves</h4><p>Starter code, a hint when you want one, and the expected output to match.</p></div>
          </div>
          <div className="offer-card">
            <Icon name="assessment" />
            <div><h4>Track assessments</h4><p>Questions pulled from a whole track, so nothing is memorised in order.</p></div>
          </div>
          <div className="offer-card">
            <Icon name="users" />
            <div><h4>A community</h4><p>Challenges, a monthly leaderboard, and people working through the same stage.</p></div>
          </div>
        </Reveal>
      </div>
    </section>
  );
}
