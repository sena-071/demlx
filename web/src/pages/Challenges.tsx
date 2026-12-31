import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { Button, LinkButton } from '@/components/ui/Button';
import { EmptyState } from '@/components/ui/EmptyState';
import { ErrorState } from '@/components/ui/ErrorState';
import { Icon } from '@/components/ui/Icon';
import { LevelMeter } from '@/components/ui/Badge';
import { Select } from '@/components/ui/Select';
import { PageLoading } from '@/components/ui/Skeleton';
import { useChallenges } from '@/hooks/useChallenges';
import { usePageTitle } from '@/hooks/usePageTitle';
import { pad2 } from '@/lib/format';
import type { ChallengeSubject, CodingChallenge, ProjectLevel } from '@/types';

type SubjectFilter = 'all' | ChallengeSubject;
type LevelFilter = 'all' | ProjectLevel;

const LEVEL_OPTIONS = [
  { value: 'all' as const, label: 'Any level' },
  { value: 'Beginner' as const, label: 'Beginner' },
  { value: 'Intermediate' as const, label: 'Intermediate' },
  { value: 'Advanced' as const, label: 'Advanced' },
];

export const minutesLabel = (minutes: number) => `About ${minutes} minutes`;

/** Coding challenges in every subject, three levels each, checked by tests the learner runs. */
export default function Challenges() {
  usePageTitle('Challenges');
  const { challenges, loading, error } = useChallenges();
  const [subject, setSubject] = useState<SubjectFilter>('all');
  const [level, setLevel] = useState<LevelFilter>('all');

  const subjectOptions = useMemo(() => [
    { value: 'all' as SubjectFilter, label: 'Any subject' },
    ...(challenges?.subjects ?? []).map(s => ({ value: s.id as SubjectFilter, label: s.name })),
  ], [challenges]);

  const groups = useMemo(() => {
    if (!challenges) return [];
    return challenges.subjects.map(s => {
      const all = challenges.challenges.filter(c => c.subject === s.id);
      const shown = all.filter(c => (subject === 'all' || c.subject === subject) && (level === 'all' || c.level === level));
      return { subject: s, all, shown };
    }).filter(g => g.shown.length > 0);
  }, [challenges, subject, level]);

  if (loading) return <PageLoading />;
  if (error || !challenges) return <ErrorState error={error ?? new Error('No challenges')} />;

  const total = challenges.challenges.length;
  const found = groups.reduce((n, g) => n + g.shown.length, 0);
  const filtered = subject !== 'all' || level !== 'all';
  const clear = () => { setSubject('all'); setLevel('all'); };

  return (
    <div className="wrap">
      <header className="page-head">
        <p className="spec">practice problems</p>
        <h1 className="mt-s">Challenges</h1>
        <p className="lead mt-m">
          Short problems in every subject of the curriculum, from a first function to a model promotion
          gate. Each one comes with starter code, the tests that decide whether your answer is right, hints
          that open one at a time, and a reference solution for when you have tried.
        </p>
      </header>

      <div className="filters pj-filters">
        <Select id="ch-subject" label="Subject" options={subjectOptions} value={subject} onChange={setSubject} />
        <Select id="ch-level" label="Level" options={LEVEL_OPTIONS} value={level} onChange={setLevel} />
        <span className="spec pj-count">{filtered ? `${found} of ${total} challenges` : `${total} challenges`}</span>
      </div>

      {groups.length ? groups.map((group, i) => (
        <section className="ct-sec" key={group.subject.id} aria-labelledby={`ch-${group.subject.id}`}>
          <header className="ct-head">
            <span className="track-mark" aria-hidden="true">{pad2(i + 1)}</span>
            <div className="ct-id">
              <h2 id={`ch-${group.subject.id}`}>{group.subject.name}</h2>
            </div>
            <span className="spec ct-count">
              {group.all.length} {group.all.length === 1 ? 'challenge' : 'challenges'}
            </span>
          </header>
          <div className="pj-grid">
            {group.shown.map(c => <ChallengeCard key={c.id} challenge={c} />)}
          </div>
        </section>
      )) : (
        <div className="section-tight">
          <EmptyState
            icon="search"
            title="No challenge matches those filters."
            action={<Button variant="quiet" size="sm" onClick={clear}>Clear filters</Button>}
          >
            Clear a filter to see more of the list.
          </EmptyState>
        </div>
      )}

      <p className="pj-note">
        You run the tests on your own computer; nothing here is submitted, scored or ranked. Times are
        estimates for a learner who has finished the linked course.
      </p>
    </div>
  );
}

function ChallengeCard({ challenge }: { challenge: CodingChallenge }) {
  return (
    <article className="pj-card">
      <div className="pj-meta">
        <LevelMeter level={challenge.level} showLabel />
        <span className="pj-hours"><Icon name="clock" />{minutesLabel(challenge.minutes)}<span className="sr-only"> (estimate)</span></span>
      </div>
      <h3 className="pj-title"><Link to={`/challenges/${challenge.id}`}>{challenge.title}</Link></h3>
      <p className="pj-summary">{challenge.summary}</p>
      <dl className="pj-facts">
        <div><dt>Needs</dt><dd>{challenge.requires.join(', ')}</dd></div>
      </dl>
      <div className="pj-foot">
        <span className="pj-progress-text">{challenge.hints.length} hints</span>
        <LinkButton to={`/challenges/${challenge.id}`} size="sm" variant="quiet" aria-label={`Open: ${challenge.title}`}>
          Open
        </LinkButton>
      </div>
    </article>
  );
}
