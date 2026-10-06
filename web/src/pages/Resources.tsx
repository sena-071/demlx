import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { RESOURCE_GROUPS } from '@/data/resources';
import { usePageTitle } from '@/hooks/usePageTitle';
import { pad2 } from '@/lib/format';

/** Reference documentation and datasets linked from the lessons. */
export default function Resources() {
  usePageTitle('Resources');

  return (
    <div className="wrap">
      <header className="page-head">
        <h1>Resources</h1>
        <p className="lead mt-m">
          The official documentation and public datasets we point to in the lessons. Keep them open in a
          second tab.
        </p>
      </header>

      <div className="section-tight" style={{ paddingTop: 10 }}>
        {RESOURCE_GROUPS.map((group, i) => (
          <Reveal as="section" key={group.title} style={{ marginBottom: 44 }}>
            <div className="row-between" style={{ alignItems: 'baseline' }}>
              <div className="row" style={{ gap: 12, alignItems: 'baseline' }}>
                <span className="spec"><span className="idx">{pad2(i + 1)}</span></span>
                <h2 style={{ fontSize: 20 }}>{group.title}</h2>
              </div>
              <span className="spec">{group.note}</span>
            </div>

            <div className="mt-m" style={{ borderTop: '1px solid var(--line)' }}>
              {group.links.map(link => (
                <a
                  className="link-row"
                  key={link.url}
                  href={link.url}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  <span>
                    <span className="ttl">{link.title}</span>
                    <span className="small muted" style={{ display: 'block', marginTop: 4 }}>{link.note}</span>
                  </span>
                  <span className="row" style={{ gap: 10 }}>
                    <span className="src">{link.source}</span>
                    <span className="go"><Icon name="external" /></span>
                  </span>
                </a>
              ))}
            </div>
          </Reveal>
        ))}
      </div>
    </div>
  );
}
