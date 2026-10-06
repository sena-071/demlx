import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { Badge, LevelMeter } from '@/components/ui/Badge';
import { EmptyState } from '@/components/ui/EmptyState';
import { ErrorState } from '@/components/ui/ErrorState';
import { Icon } from '@/components/ui/Icon';
import { LinkButton } from '@/components/ui/Button';
import { PageLoading } from '@/components/ui/Skeleton';
import { ProgressBar } from '@/components/ui/Progress';
import { Reveal } from '@/components/ui/Reveal';
import { Segmented } from '@/components/ui/Segmented';
import { useContent } from '@/hooks/useContent';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useProgress } from '@/hooks/useProgress';
import { pad2 } from '@/lib/format';
import type { Quiz } from '@/types';

type Filter = 'all' | 'todo' | 'done';

const FILTERS = [
  { value: 'all' as const, label: 'All' },
  { value: 'todo' as const, label: 'Not taken' },
  { value: 'done' as const, label: 'Completed' },
];

/** Every quiz, grouped by the course it closes. */
export default function Quizzes() {
  usePageTitle('Quizzes');
  const { library, loading, error } = useContent();
  const profile = useProgress();
  const [filter, setFilter] = useState<Filter>('all');

  /* Quizzes keep their position within their course whatever the filter
     does, so a card numbered 02 is the second quiz of that course and not
     the second result. */
  const groups = useMemo<Array<{ courseId: string; all: Quiz[]; shown: Quiz[] }>>(() => {
    if (!library) return [];
    const byCourse = new Map<string, Quiz[]>();
    Object.values(library.quizzes).forEach(q => {
      const key = q.course_id ?? 'other';
      byCourse.set(key, [...(byCourse.get(key) ?? []), q]);
    });
    return Array.from(byCourse.entries())
      .map(([courseId, all]) => ({
        courseId,
        all,
        shown: all.filter(q => {
          const taken = Boolean(profile.quizzes[q.id]);
          return filter === 'all' || (filter === 'done' ? taken : !taken);
        }),
      }))
      .filter(g => g.shown.length > 0);
  }, [library, profile, filter]);

  if (loading) return <PageLoading />;
  if (error || !library) return <ErrorState error={error ?? new Error('No content')} />;

  const every = Object.values(library.quizzes);
  const taken = every.filter(q => profile.quizzes[q.id]);
  const shown = groups.reduce((n, g) => n + g.shown.length, 0);
  const questions = every.reduce((n, q) => n + q.questions.length, 0);
  const average = taken.length
    ? Math.round(taken.reduce((n, q) => n + profile.quizzes[q.id].pct, 0) / taken.length)
    : 0;

  return (
    <div className="wrap">
      <header className="page-head">
        <p className="spec">module checks</p>
        <h1 className="mt-s">Quizzes</h1>
        <p className="lead mt-m">
          Short checks at the end of each module. Every answer comes with an explanation, and your best
          score is the one that sticks.
        </p>
      </header>

      <div className="qz-stats">
        <div className={`qz-stat${taken.length ? ' is-lead' : ''}`}>
          <span className="v">{taken.length}<span className="qz-of">/{every.length}</span></span>
          <span className="k">quizzes taken</span>
        </div>
        <div className="qz-stat">
          <span className="v">{taken.length ? `${average}%` : '—'}</span>
          <span className="k">average best score</span>
        </div>
        <div className="qz-stat">
          <span className="v">{questions}</span>
          <span className="k">questions in the bank</span>
        </div>
      </div>

      <div className="filters">
        <Segmented options={FILTERS} value={filter} onChange={setFilter} label="Filter quizzes" />
        <span className="spec" style={{ marginLeft: 'auto' }}>{shown} of {every.length} quizzes</span>
      </div>

      {shown === 0 ? (
        <div className="section-tight">
          <EmptyState
            icon="quiz"
            title="Nothing here yet."
            action={<LinkButton to="/courses" variant="quiet" size="sm">Find a course</LinkButton>}
          >
            Take a quiz at the end of any module and it will show up in this list.
          </EmptyState>
        </div>
      ) : (
        groups.map((group, g) => {
          const course = library.courses[group.courseId];
          const done = group.all.filter(q => profile.quizzes[q.id]).length;

          return (
            <Reveal as="section" className="qz-sec" key={group.courseId}>
              <header className="qz-head">
                <span className="track-mark" aria-hidden="true">{pad2(g + 1)}</span>
                <div className="qz-id">
                  <h2>{course ? course.title : group.all[0].course_title}</h2>
                  <div className="qz-sub">
                    <Badge>{group.all[0].stage}</Badge>
                    <span className="qz-done">{done} of {group.all.length} taken</span>
                  </div>
                </div>
                {course ? (
                  <Link className="btn btn-link qz-open" to={`/courses/${course.id}`}>Open course</Link>
                ) : null}
              </header>

              <div className="qz-grid">
                {group.shown.map(quiz => {
                  const result = profile.quizzes[quiz.id];
                  return (
                    <Link
                      className={`card card-link qz-card${result ? ' is-done' : ''}`}
                      to={`/quizzes/${quiz.id}`}
                      key={quiz.id}
                    >
                      <span className="qz-top">
                        <span className="qz-n">{pad2(group.all.indexOf(quiz) + 1)}</span>
                        <LevelMeter level={quiz.difficulty} showLabel />
                      </span>

                      <h3>{quiz.title}</h3>

                      <span className="qz-facts">
                        <Icon name="quiz" />
                        {quiz.questions.length} questions
                      </span>

                      <span className="qz-foot">
                        {result ? (
                          <span className="qz-score">
                            <span className="qz-score-row">
                              <b>{result.pct}%</b>
                              <span className="spec">best score</span>
                            </span>
                            <ProgressBar value={result.pct / 100} />
                          </span>
                        ) : (
                          <span className="spec">not taken</span>
                        )}
                        <span className="qz-go">
                          {result ? 'Retake' : 'Start'} <Icon name="chevronR" />
                        </span>
                      </span>
                    </Link>
                  );
                })}
              </div>
            </Reveal>
          );
        })
      )}
    </div>
  );
}
