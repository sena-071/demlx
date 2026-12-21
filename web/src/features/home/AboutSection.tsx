import { counts } from 'virtual:demlx-catalogue';
import { useLanding } from '@/hooks/useLanding';

const ORDER = ['courses', 'modules', 'lessons', 'exercises', 'questions'] as const;

/** Who DEMLX is for and where it is from, beside what the library holds. */
export function AboutSection() {
  const t = useLanding().about;
  return (
    <section className="lp-section" id="about">
      <div className="lp-wrap lp-about">
        <div>
          <h2>{t.head}</h2>
          <p>{t.body}</p>
          <p>{t.more}</p>
        </div>
        <div>
          <h3>{t.library}</h3>
          <dl className="lp-counts">
            {ORDER.map(key => (
              <div key={key}>
                <dt>{t[key]}</dt>
                <dd>{counts[key]}</dd>
              </div>
            ))}
          </dl>
          <p className="lp-from">{t.counted}</p>
        </div>
      </div>
    </section>
  );
}
