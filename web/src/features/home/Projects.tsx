import { ALERT, ALERT_HEAD, PROJECT_COURSES, TESTS } from '@/data/landingSamples';
import { useLanding } from '@/hooks/useLanding';
import { highlight } from '@/lib/highlight';
import { fill } from './fill';

/* Two normal curves, 1.5 standard deviations apart: the shape the drift
   project describes, drawn from the formula rather than from anyone's data. */
const SPAN = [-3, 4.6] as const;
const PEAK = 88;
const STEPS = Array.from({ length: 61 }, (_, i) => SPAN[0] + (i / 60) * (SPAN[1] - SPAN[0]));
const across = (x: number) => ((x - SPAN[0]) / (SPAN[1] - SPAN[0])) * 100;
const bell = (mean: number) => STEPS
  .map((x, i) => `${i ? 'L' : 'M'}${across(x).toFixed(1)} ${(100 - PEAK * Math.exp(-((x - mean) ** 2) / 2)).toFixed(1)}`)
  .join('');
const SHIFT = 1.5;
const TRAINING = bell(0);
const LIVE = bell(SHIFT);

function DriftFigure() {
  const t = useLanding().projects;
  return (
    <div className="lp-drift" role="img" aria-label={t.driftAlt}>
      <p className="lp-drift-key">
        <span className="is-train">{t.training}</span>
        <span className="is-live">{t.live}, {t.shift}</span>
      </p>
      <div className="lp-drift-area" dir="ltr">
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true" focusable="false">
          <path className="lp-drift-fill" d={`${LIVE}V100H0Z`} />
          <path className="lp-drift-train" d={TRAINING} />
          <path className="lp-drift-live" d={LIVE} />
          <path className="lp-drift-mark" d={`M${across(0)} ${100 - PEAK}V100M${across(SHIFT)} ${100 - PEAK}V100`} />
        </svg>
      </div>
    </div>
  );
}

/** The work that leaves the browser: three real assignments and what each one produces. */
export function Projects() {
  const t = useLanding().projects;
  const items = [
    {
      id: 'pipeline' as const,
      figure: (
        <div className="lp-alert" dir="ltr" lang="en" translate="no">
          <b>{ALERT_HEAD}</b>
          <dl>{ALERT.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>
        </div>
      ),
    },
    {
      id: 'tests' as const,
      figure: (
        <div className="lp-alert" dir="ltr" lang="en" translate="no">
          <b>test_revenue.py</b>
          <pre tabIndex={0} role="group" aria-label="test_revenue.py"><code dangerouslySetInnerHTML={{ __html: highlight(TESTS, 'python') }} /></pre>
        </div>
      ),
    },
    { id: 'drift' as const, figure: <DriftFigure /> },
  ];

  return (
    <section className="lp-section" id="projects">
      <div className="lp-wrap">
        <header className="lp-head">
          <h2>{t.head}</h2>
          <p>{t.lead}</p>
        </header>
        <ul className="lp-projects">
          {items.map(({ id, figure }) => (
            <li key={id}>
              <div className="lp-figure">{figure}</div>
              <h3>{t[id].t}</h3>
              <p>{t[id].p}</p>
              <p className="lp-from">{fill(t.from, { course: PROJECT_COURSES[id] })}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
