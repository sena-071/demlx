import { OUTCOME_OUTPUT } from '@/data/landingSamples';
import { useLanding } from '@/hooks/useLanding';
import { fill } from './fill';

/** What the path teaches you to do, each line beside the output that backs it. */
export function Outcomes() {
  const t = useLanding().outcomes;
  return (
    <section className="lp-section" id="outcomes">
      <div className="lp-wrap">
        <header className="lp-head">
          <h2>{t.head}</h2>
          <p>{t.lead}</p>
        </header>
        <ul className="lp-ledger">
          {t.items.map((item, i) => (
            <li key={item}>
              <h3>{item}</h3>
              <div className="lp-proof">
                <pre dir="ltr" translate="no" tabIndex={0} role="group" aria-label={OUTCOME_OUTPUT[i].lesson}>{OUTCOME_OUTPUT[i].output}</pre>
                <p className="lp-from">{fill(t.from, { lesson: OUTCOME_OUTPUT[i].lesson })}</p>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
