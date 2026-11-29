import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { useContent } from '@/hooks/useContent';
import { useCopy } from '@/hooks/useLocale';
import { listCourses } from '@/services/content';
import type { Course, TrackName } from '@/types';

const TRACKS: TrackName[] = ['Data Engineering', 'Machine Learning'];
const LEVEL: Record<Course['difficulty'], number> = { Beginner: 1, Intermediate: 2, Advanced: 3, Mixed: 2 };
const TRACK_ICON = { 'Data Engineering': 'database', 'Machine Learning': 'brain' } as const;

/**
 * The real course catalogue, read from the same library as the app, in
 * route order, with a filter by track. Every number shown is the course's
 * own: nothing here is a placeholder.
 */
export function CatalogSection() {
  const t = useCopy();
  const { library } = useContent();
  const [track, setTrack] = useState<TrackName | 'all'>('all');

  const courses = useMemo(() => (library ? listCourses(library) : []), [library]);
  const shown = track === 'all' ? courses : courses.filter((c) => c.stage === track);
  const count = (k: TrackName | 'all') => (k === 'all' ? courses.length : courses.filter((c) => c.stage === k).length);

  return (
    <section className="section band" id="catalog">
      <div className="wrap">
        <Reveal className="section-head">
          <p className="spec">{t.catalog.spec}</p>
          <h2>{t.catalog.head}</h2>
          <p className="lead">{t.catalog.lead}</p>
        </Reveal>

        <div className="cat-filter" role="group" aria-label={t.catalog.spec}>
          {(['all', ...TRACKS] as const).map((k) => (
            <button key={k} type="button" className="cat-chip" aria-pressed={track === k} onClick={() => setTrack(k)}>
              {k === 'all' ? t.catalog.all : t.catalog.tracks[k]}
              <span className="cat-count">{count(k)}</span>
            </button>
          ))}
        </div>

        {!library ? (
          <p className="cat-loading" role="status">{t.catalog.loading}</p>
        ) : (
          <ul className="cat-grid" aria-live="polite">
            {shown.map((c, i) => (
              <li key={c.id} className="cat-card" style={{ ['--i' as string]: i }}>
                <div className="cat-top">
                  <span className={`cat-track${c.stage === 'Machine Learning' ? ' is-ml' : ''}`}>
                    <Icon name={TRACK_ICON[c.stage]} /> {t.catalog.tracks[c.stage]}
                  </span>
                  <span className="cat-level" aria-label={t.catalog.levels[c.difficulty]}>
                    <span className="cat-bars" aria-hidden="true">
                      {[1, 2, 3].map((n) => <i key={n} className={n <= LEVEL[c.difficulty] ? 'on' : ''} />)}
                    </span>
                    {t.catalog.levels[c.difficulty]}
                  </span>
                </div>
                <h3>{c.title}</h3>
                <p>{c.description}</p>
                {c.skills?.length ? (
                  <ul className="cat-skills">
                    {c.skills.slice(0, 3).map((s) => <li key={s}>{s}</li>)}
                  </ul>
                ) : null}
                <div className="cat-foot">
                  <span className="cat-meta">
                    <Icon name="book" /> {c.module_count} {t.catalog.modules}
                    <span className="cat-dot" aria-hidden="true" />
                    {c.lesson_count} {t.catalog.lessons}
                  </span>
                  <Link className="cat-go" to="/register" aria-label={`${t.catalog.open}: ${c.title}`}>
                    <Icon name="arrow" />
                  </Link>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  );
}
