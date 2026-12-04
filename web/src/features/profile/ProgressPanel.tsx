import { Link } from 'react-router-dom';
import { Badge } from '@/components/ui/Badge';
import { Card, PanelHead } from '@/components/ui/Card';
import { Icon } from '@/components/ui/Icon';
import { LinkButton } from '@/components/ui/Button';
import { ProgressBar, ProgressRing } from '@/components/ui/Progress';
import { Segmented } from '@/components/ui/Segmented';
import { TRACKS } from '@/data/tracks';
import type { IconName } from '@/data/icons';
import { usePreferences } from '@/hooks/usePreferences';
import { useProgress } from '@/hooks/useProgress';
import { preferences } from '@/services/preferences';
import { courseProgress, goalToday, nextItem, tierOf, totals, trackProgress } from '@/services/progress';

/** How many lessons a day the learner can aim for. */
const GOALS = [
  { value: '1', label: '1' },
  { value: '2', label: '2' },
  { value: '3', label: '3' },
];
import { dayMonth } from '@/lib/format';
import type { ContentLibrary } from '@/types';

function Stat({ value, label, icon }: { value: string | number; label: string; icon: IconName }) {
  return (
    <div className="stat">
      <div className="v">{value}</div>
      <div className="k"><Icon name={icon} />{label}</div>
    </div>
  );
}

/** The next unfinished item, so Progress always offers a way back in. */
function ResumeCard({ library }: { library: ContentLibrary }) {
  const profile = useProgress();
  const courses = Object.values(library.courses);
  const started = courses.find(c => {
    const p = courseProgress(profile, c.id, library.curricula[c.id]);
    return p.started && !p.complete;
  });
  const course = started ?? courses.find(c => !courseProgress(profile, c.id, library.curricula[c.id]).complete);

  if (!course) {
    return (
      <Card className="resume">
        <div className="resume-copy">
          <p className="spec">finished</p>
          <h3 className="mt-s">Every course is complete.</h3>
          <p className="small muted mt-s">Sit an assessment to prove the whole track.</p>
        </div>
        <LinkButton to="/assessments" variant="quiet">Open assessments</LinkButton>
      </Card>
    );
  }

  const item = nextItem(profile, library.curricula[course.id]);
  if (!item) return <div />;

  return (
    <Card className="resume">
      <div className="resume-copy">
        <p className="spec">{started ? 'pick up where you stopped' : 'your first step'}</p>
        <h3 className="mt-s">{item.title}</h3>
        <p className="small muted mt-s">{course.title} · {item.type === 'quiz' ? 'quiz' : 'lesson'}</p>
      </div>
      <LinkButton to={item.type === 'quiz' ? `/quizzes/${item.id}` : `/lessons/${item.id}`}>
        {item.type === 'quiz' ? 'Take the quiz' : 'Continue'} <Icon name="arrow" className="arr" />
      </LinkButton>
    </Card>
  );
}

/** The last handful of finished items, straight from the saved progress. */
function RecentActivity({ library }: { library: ContentLibrary }) {
  const profile = useProgress();

  const rows = [
    ...Object.entries(profile.lessons).map(([id, at]) => ({
      at, kind: 'lesson', title: library.lessons[id]?.title ?? 'Lesson',
      to: `/lessons/${id}`, meta: null as string | null,
    })),
    ...Object.entries(profile.quizzes).map(([id, result]) => ({
      at: result.at, kind: 'quiz',
      title: library.quizzes[id]?.title ?? 'Track assessment',
      to: id.startsWith('assessment:') ? '/assessments' : `/quizzes/${id}`,
      meta: `${result.pct}%`,
    })),
  ]
    .filter(r => Boolean(r.at))
    .sort((a, b) => new Date(b.at).valueOf() - new Date(a.at).valueOf())
    .slice(0, 6);

  return (
    <Card padded={false}>
      <PanelHead title="Recent activity" icon={<Icon name="clock" />} />
      {rows.length === 0 ? (
        <p className="panel-empty">Lessons and quizzes you finish are listed here, newest first.</p>
      ) : (
        rows.map(row => (
          <Link className="act" to={row.to} key={`${row.to}-${row.at}`}>
            <span className="act-dot" aria-hidden="true" />
            <span className="act-body">
              <b>{row.title}</b>
              <span className="spec">{row.kind}</span>
            </span>
            {row.meta ? <Badge>{row.meta}</Badge> : null}
            <span className="spec act-when">{dayMonth(row.at)}</span>
          </Link>
        ))
      )}
    </Card>
  );
}

/** Everything the learner has done, in one organised panel. */
export function ProgressPanel({ library }: { library: ContentLibrary }) {
  const profile = useProgress();
  const prefs = usePreferences();
  const total = totals(profile, library);
  const tier = tierOf(profile);
  const today = goalToday(profile, prefs.dailyGoal);
  const underway = Object.values(library.courses)
    .filter(c => courseProgress(profile, c.id, library.curricula[c.id]).done > 0);
  const finished = Object.values(library.courses)
    .filter(c => courseProgress(profile, c.id, library.curricula[c.id]).complete).length;

  // a brand-new learner: show the numbers as "not started yet", not as a score of zero
  const fresh = profile.xp === 0 && Object.keys(profile.lessons).length === 0 && Object.keys(profile.quizzes).length === 0;

  return (
    <>
      {/* one thing to do next, before any numbers */}
      <ResumeCard library={library} />

      <div className={`stat-strip mt-l${fresh ? ' is-fresh' : ''}`}>
        <Stat value={profile.xp} label="xp" icon="star" />
        <Stat value={Object.keys(profile.lessons).length} label="lessons" icon="book" />
        <Stat value={Object.keys(profile.quizzes).length} label="quizzes" icon="quiz" />
        <Stat value={`${profile.streak}d`} label="streak" icon="fire" />
      </div>
      {fresh ? (
        <p className="stat-hint">
          These fill in as you go: your first finished lesson earns XP and starts your streak.
        </p>
      ) : null}

      <Card className="goal mt-l">
        <div className="row-between">
          <div>
            <b><Icon name="target" />Today</b>
            <p className="small muted">
              {today.done >= today.goal
                ? `Goal met — ${today.done} ${today.done === 1 ? 'lesson' : 'lessons'} done today.`
                : `${today.done} of ${today.goal} ${today.goal === 1 ? 'lesson' : 'lessons'}. ` +
                  `${today.goal - today.done} to go.`}
            </p>
          </div>
          <Segmented
            label="Lessons a day"
            value={String(prefs.dailyGoal)}
            options={GOALS}
            onChange={v => preferences.set({ dailyGoal: Number(v) })}
          />
        </div>
        <ProgressBar className="mt-m" value={today.pct / 100} />
      </Card>

      <div className="prog-row mt-l">
        <Card className="prog-hero">
          <ProgressRing pct={total.pct} size={116} />
          <div className="prog-hero-body">
            <h3 className="with-glyph"><Icon name="chart" />Overall progress</h3>
            <p className="small muted mt-s">
              {total.done} of {total.lessons} items across all {Object.keys(library.courses).length} courses.
            </p>

            <dl className="prog-facts mt-m">
              <div>
                <dt>Courses finished</dt>
                <dd>{finished} of {Object.keys(library.courses).length}</dd>
              </div>
              <div>
                <dt>Average quiz score</dt>
                <dd>{total.quizzes ? `${total.avg}%` : '—'}</dd>
              </div>
            </dl>

            <div className="prog-tier mt-l">
              <div className="row-between">
                <Badge tone="red">{tier.current.name}</Badge>
                <span className="spec">
                  {tier.next ? `${tier.toNext} XP to ${tier.next.name}` : 'top tier reached'}
                </span>
              </div>
              <ProgressBar className="mt-s" value={tier.fill} />
            </div>
          </div>
        </Card>

        <Card>
          <h3 className="with-glyph"><Icon name="path" />Tracks</h3>
          <div className="track-bars mt-m">
            {TRACKS.map(track => {
              const t = trackProgress(profile, library, track.name);
              return (
                <Link className="track-bar" to="/path" key={track.id}>
                  <div className="row-between">
                    <b>{track.name}</b>
                    <span className="spec">{t.done}/{t.total}</span>
                  </div>
                  <ProgressBar className="mt-s" value={t.pct / 100} />
                  <p className="spec mt-s">{t.complete} of {t.count} courses complete</p>
                </Link>
              );
            })}
          </div>
        </Card>
      </div>

      <div className="prog-row mt-l">
        <Card padded={false}>
          <PanelHead
            title="Courses in progress"
            icon={<Icon name="courses" />}
            action={<Link className="btn btn-link" to="/courses">Browse all</Link>}
          />
          {underway.length === 0 ? (
            <p className="panel-empty">
              Open any lesson and the course shows up here with its progress.{' '}
              <Link className="btn btn-link" to="/lessons/l1">Start the first lesson</Link>
            </p>
          ) : (
            underway.map(course => {
              const p = courseProgress(profile, course.id, library.curricula[course.id]);
              return (
                <Link className="item course-row" to={`/courses/${course.id}`} key={course.id}>
                  <span className="state">{p.complete ? <Icon name="check" /> : null}</span>
                  <span className="course-row-body">
                    <b>{course.title}</b>
                    <ProgressBar className="mt-s" value={p.pct / 100} />
                  </span>
                  <span className="kind">{p.done}/{p.total}</span>
                </Link>
              );
            })
          )}
        </Card>

        <RecentActivity library={library} />
      </div>
    </>
  );
}
