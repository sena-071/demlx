import { useMemo, useState } from 'react';
import { Button } from '@/components/ui/Button';
import { CourseCard } from '@/components/learning/CourseCard';
import { EmptyState } from '@/components/ui/EmptyState';
import { ErrorState } from '@/components/ui/ErrorState';
import { Icon } from '@/components/ui/Icon';
import { PageLoading } from '@/components/ui/Skeleton';
import { Reveal } from '@/components/ui/Reveal';
import { Segmented } from '@/components/ui/Segmented';
import { Select } from '@/components/ui/Select';
import { TRACKS } from '@/data/tracks';
import { useContent } from '@/hooks/useContent';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useProgress } from '@/hooks/useProgress';
import { courseProgress } from '@/services/progress';
import { pad2 } from '@/lib/format';
import type { Course } from '@/types';

type Track = 'all' | 'Data Engineering' | 'Machine Learning' | 'MLOps';
type Level = 'all' | 'Beginner' | 'Intermediate' | 'Advanced';

const LEVEL_OPTIONS = [
  { value: 'all' as const, label: 'Any level' },
  { value: 'Beginner' as const, label: 'Beginner', note: 'no experience needed' },
  { value: 'Intermediate' as const, label: 'Intermediate', note: 'builds on the basics' },
  { value: 'Advanced' as const, label: 'Advanced', note: 'production-grade work' },
];

const TRACK_OPTIONS = [
  { value: 'all' as const, label: 'All' },
  { value: 'Data Engineering' as const, label: 'Data eng.' },
  { value: 'Machine Learning' as const, label: 'ML' },
  { value: 'MLOps' as const, label: 'MLOps' },
];

/** The filterable course library, grouped by the track each course belongs to. */
export default function Courses() {
  usePageTitle('Courses');
  const { library, loading, error } = useContent();
  const profile = useProgress();

  const [track, setTrack] = useState<Track>('all');
  const [level, setLevel] = useState<Level>('all');
  const [query, setQuery] = useState('');

  /* Courses keep their track position whatever the filters do, so a card
     numbered 03 is the third course of its track and not the third result. */
  const groups = useMemo(() => {
    if (!library) return [];
    const q = query.trim().toLowerCase();

    return TRACKS.map(t => {
      const all: Course[] = Object.values(library.courses).filter(c => c.stage === t.name);
      const shown = all.filter(c => {
        if (track !== 'all' && c.stage !== track) return false;
        if (level !== 'all' && c.difficulty !== level) return false;
        if (!q) return true;
        const hay = [c.title, c.description, ...(c.skills ?? []), ...(c.tools ?? [])].join(' ').toLowerCase();
        return hay.includes(q);
      });
      return { track: t, all, shown };
    }).filter(g => g.shown.length > 0);
  }, [library, track, level, query]);

  if (loading) return <PageLoading />;
  if (error || !library) return <ErrorState error={error ?? new Error('No content')} />;

  const total = Object.keys(library.courses).length;
  const found = groups.reduce((n, g) => n + g.shown.length, 0);
  const filtered = Boolean(query.trim()) || track !== 'all' || level !== 'all';
  const clear = () => { setQuery(''); setLevel('all'); setTrack('all'); };

  return (
    <div className="wrap">
      <header className="page-head">
        <p className="spec">course library</p>
        <h1 className="mt-s">Courses</h1>
        <p className="lead mt-m">
          Every course across the three tracks, written to be read in order or picked apart when you
          need one specific thing.
        </p>
      </header>

      <div className="filters">
        <label className="search">
          <span className="sr">Search courses</span>
          <Icon name="search" />
          <input
            className="input"
            type="search"
            id="course-search"
            placeholder="Search courses, skills, tools"
            autoComplete="off"
            value={query}
            onChange={e => setQuery(e.target.value)}
          />
        </label>

        <Segmented options={TRACK_OPTIONS} value={track} onChange={setTrack} label="Track" />

        <Select
          id="course-level"
          label="Level"
          options={LEVEL_OPTIONS}
          value={level}
          onChange={setLevel}
        />

        <span className="spec" style={{ marginLeft: 'auto' }}>
          {filtered ? `${found} of ${total} courses` : `${total} courses`}
        </span>
      </div>

      {groups.length ? (
        groups.map(group => (
          <Reveal as="section" className="ct-sec" key={group.track.id}>
            <header className="ct-head">
              <span className="track-mark" aria-hidden="true">
                {pad2(TRACKS.indexOf(group.track) + 1)}
              </span>
              <div className="ct-id">
                <h2>{group.track.name}</h2>
                <p className="ct-blurb">{group.track.blurb}</p>
              </div>
              <span className="spec ct-count">
                {group.all.length} {group.all.length === 1 ? 'course' : 'courses'}
              </span>
            </header>

            <div className="ct-grid">
              {group.shown.map(course => (
                <CourseCard
                  key={course.id}
                  course={course}
                  index={group.all.indexOf(course)}
                  progress={courseProgress(profile, course.id, library.curricula[course.id])}
                  curriculum={library.curricula[course.id]}
                  profile={profile}
                />
              ))}
            </div>
          </Reveal>
        ))
      ) : (
        <div className="section-tight">
          <EmptyState
            icon="search"
            title="No course matches that."
            action={<Button variant="quiet" size="sm" onClick={clear}>Clear filters</Button>}
          >
            Try a shorter search, or clear the filters to see the whole library.
          </EmptyState>
        </div>
      )}
    </div>
  );
}
