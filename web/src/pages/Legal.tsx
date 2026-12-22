import { LEGAL } from '@/data/legal';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useLocale } from '@/hooks/useLocale';
import { Icon } from '@/components/ui/Icon';

/** Privacy Policy or Terms of Use, as drafts: the page says so first. */
export default function Legal({ doc }: { doc: 'privacy' | 'terms' }) {
  const d = LEGAL[useLocale()][doc];
  usePageTitle(d.title);
  return (
    <section className="section legal">
      <div className="wrap legal-wrap">
        <h1>{d.title}</h1>
        <p className="legal-draft" role="note">
          <Icon name="alert" />
          <span><b>{d.draftHead}</b> {d.draftBody}</span>
        </p>
        {d.sections.map(s => (
          <section key={s.h} className="legal-part">
            <h2>{s.h}</h2>
            <p>{s.p}</p>
            {s.pending ? <p className="legal-pending"><span>{d.pending}</span> {s.pending}</p> : null}
          </section>
        ))}
      </div>
    </section>
  );
}
