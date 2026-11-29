import { LinkButton } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { useCopy } from '@/hooks/useLocale';

/** The closing call to action: one clear next step, and the facts behind it. */
export function JoinBand() {
  const t = useCopy();
  return (
    <section className="section" id="join">
      <div className="wrap">
        <Reveal className="join">
          <span className="join-grid" aria-hidden="true" />
          <div className="join-copy">
            <p className="spec">{t.join.spec}</p>
            <h2>{t.join.head}</h2>
            <p className="lead">{t.join.lead}</p>
            <ul className="join-points">
              {t.join.points.map((p) => <li key={p}><Icon name="check" /> {p}</li>)}
            </ul>
          </div>
          <div className="join-actions">
            <LinkButton to="/register" size="lg">{t.join.cta} <Icon name="arrow" className="arr" /></LinkButton>
            <a className="btn btn-ghost btn-lg" href="#route">{t.join.alt}</a>
          </div>
        </Reveal>
      </div>
    </section>
  );
}
