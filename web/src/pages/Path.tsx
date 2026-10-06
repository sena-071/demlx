import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Badge } from '@/components/ui/Badge';
import { Card } from '@/components/ui/Card';
import { CertificateGlyph } from '@/components/ui/CertificateGlyph';
import { ErrorState } from '@/components/ui/ErrorState';
import { Icon } from '@/components/ui/Icon';
import { LinkButton } from '@/components/ui/Button';
import { ProgressBar, ProgressRing } from '@/components/ui/Progress';
import { Reveal } from '@/components/ui/Reveal';
import { Segmented } from '@/components/ui/Segmented';
import { PageLoading } from '@/components/ui/Skeleton';
import { COURSE_ICON } from '@/data/icons';
import { ASSESSMENT_UNLOCK_PCT, TRACKS } from '@/data/tracks';
import { useContent } from '@/hooks/useContent';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useProgress } from '@/hooks/useProgress';
import { courseProgress, nextItem, trackProgress } from '@/services/progress';
import { pad2 } from '@/lib/format';
import type { ContentLibrary, Course, CourseProgress, Profile, QuizResult, Track } from '@/types';

type Filter = 'all' | 'Data Engineering' | 'Machine Learning';

const FILTERS = [
  { value: 'all' as const, label: 'Both tracks' },
  { value: 'Data Engineering' as const, label: 'Data engineering' },
  { value: 'Machine Learning' as const, label: 'Machine learning' },
];

/** Every step reads as one of three states, and the whole page is built on them. */
type StepState = 'done' | 'current' | 'todo';

const stateOf = (p: CourseProgress): StepState =>
  p.complete ? 'done' : p.started ? 'current' : 'todo';

/** One course. Its left edge is its progress, so no bar is needed. */
function CourseStep({ course, index, profile, library }: {
  course: Course; index: number; profile: Profile; library: ContentLibrary;
}) {
  const p = courseProgress(profile, course.id, library.curricula[course.id]);
  const state = stateOf(p);

  return (
    <li className={`step step-${state}`}>
      <Link className="step-card" to={`/courses/${course.id}`}>
        <span className="step-edge" aria-hidden="true">
          <i style={{ ['--v' as string]: String(p.pct / 100) }} />
        </span>

        <span className="step-index" aria-hidden="true">{pad2(index + 1)}</span>
        <span className="step-glyph"><Icon name={COURSE_ICON[course.id] ?? 'courses'} /></span>

        <div className="step-body">
          <div className="step-title">
            <b>{course.title}</b>
            {p.complete ? <Badge tone="done"><Icon name="check" /> complete</Badge> : null}
            {state === 'current' ? <Badge tone="red">in progress</Badge> : null}
          </div>
          <p className="step-desc">{course.description}</p>
          <p className="spec step-meta">
            {course.module_count} modules · {p.lessons} lessons · {p.quizzes} quizzes
            {' · '}{course.difficulty.toLowerCase()}
            {p.done ? <span className="tally">· {p.done}/{p.total} done</span> : null}
          </p>
        </div>

        <span className="step-go">
          <span className="step-verb">{p.complete ? 'Review' : p.started ? 'Continue' : 'Start'}</span>
          <Icon name="chevronR" />
        </span>
      </Link>
    </li>
  );
}

/** The assessment that closes a track: a footer rule under its courses. */
function TrackClose({ track, pct, result }: {
  track: Track; pct: number; result: QuizResult | null;
}) {
  const ready = pct >= ASSESSMENT_UNLOCK_PCT;
  const tone = result ? ' is-sat' : ready ? ' is-open' : '';

  return (
    <footer className={`track-close${tone}`}>
      <span className="track-close-glyph" aria-hidden="true">
        <Icon name={ready ? 'assessment' : 'lock'} />
      </span>

      <div>
        <div className="track-close-title">
          <b>{track.name} assessment</b>
          {result ? <Badge tone="done">best {result.pct}%</Badge> : null}
        </div>
        <p>
          {result
            ? 'Sat and recorded. Take it again whenever you want a better mark — the highest one is kept.'
            : ready
              ? 'Open now. Questions are drawn from every module in the track, not from one course.'
              : `Opens at ${ASSESSMENT_UNLOCK_PCT}% of the track, ${ASSESSMENT_UNLOCK_PCT - pct}% from here.`}
        </p>
      </div>

      {ready ? (
        <LinkButton to={`/assessments/${track.id}`} size="sm" variant={result ? 'quiet' : 'primary'}>
          {result ? 'Retake' : 'Sit it'}
        </LinkButton>
      ) : (
        <span className="step-locked"><Icon name="lock" />locked</span>
      )}
    </footer>
  );
}

/** A track: its own header, then its courses and assessment on one rail. */
function TrackSection({ track, library, profile }: {
  track: Track; library: ContentLibrary; profile: Profile;
}) {
  const t = trackProgress(profile, library, track.name);
  const result = profile.quizzes[`assessment:${track.id}`] ?? null;

  return (
    <Reveal as="section" className="track-sec">
      <header className="track-head">
        <span className="track-mark" aria-hidden="true">{pad2(TRACKS.indexOf(track) + 1)}</span>

        <div className="track-id">
          <h2>{track.name}</h2>
          <p className="track-blurb">{track.blurb}</p>
        </div>

        <div className="track-meter">
          <div className="row-between">
            <span className="spec">track progress</span>
            <b>{t.pct}%</b>
          </div>
          <ProgressBar className="mt-s" value={t.pct / 100} />
          <p className="spec mt-s">{t.complete} of {t.count} courses · {t.done}/{t.total} items</p>
        </div>
      </header>

      <ol className="rail">
        {t.courses.map((course, i) => (
          <CourseStep key={course.id} course={course} index={i} profile={profile} library={library} />
        ))}
      </ol>

      <TrackClose track={track} pct={t.pct} result={result} />
    </Reveal>
  );
}

/** The learning path: two tracks, in the order the work happens. */
export default function Path() {
  usePageTitle('Path');
  const { library, loading, error } = useContent();
  const profile = useProgress();
  const [filter, setFilter] = useState<Filter>('all');

  if (loading) return <PageLoading />;
  if (error || !library) return <ErrorState error={error ?? new Error('No content')} />;

  const courses = Object.values(library.courses);
  let done = 0, items = 0, finished = 0;
  courses.forEach(course => {
    const p = courseProgress(profile, course.id, library.curricula[course.id]);
    done += p.done; items += p.total;
    if (p.complete) finished += 1;
  });
  const pct = items ? Math.round((done / items) * 100) : 0;

  /* the first thing still undone, anywhere on the path */
  const open = courses.find(c => !courseProgress(profile, c.id, library.curricula[c.id]).complete);
  const next = open ? nextItem(profile, library.curricula[open.id]) : null;

  const passed = TRACKS.filter(t => profile.quizzes[`assessment:${t.id}`]).length;
  const tracks = TRACKS.filter(t => filter === 'all' || t.name === filter);
  const shown = tracks.reduce((n, t) => n + trackProgress(profile, library, t.name).count, 0);

  return (
    <div className="wrap">
      <header className="page-head">
        <p className="spec">learning path</p>
        <h1 className="mt-s">The descent, course by course.</h1>
        <p className="lead mt-m">
          {courses.length} courses across two tracks, laid out in the order the work actually
          happens. Follow it top to bottom, or drop into the piece you need — your progress follows
          you either way.
        </p>
      </header>

      {/* somebody arriving with nothing installed needs the guide first */}
      <Link className="prereq" to="/guide">
        <span className="prereq-glyph" aria-hidden="true"><Icon name="terminal" /></span>
        <span className="prereq-body">
          <b>Completely new to this? Set your machine up first.</b>
          <span>
            The courses are hands-on — you write and run the code yourself, on your own machine.
            The setup guide gets everything installed and working in about twenty minutes, and you
            only ever do it once.
          </span>
        </span>
        <span className="prereq-go" aria-hidden="true"><Icon name="arrow" /></span>
      </Link>

      {/* where the learner stands, and the one door back in */}
      <Card className="path-hero mt-l">
        <ProgressRing pct={pct} size={116} />

        <div className="path-hero-body">
          <h2>
            {done === 0
              ? 'Nothing started yet.'
              : pct === 100
                ? 'The whole path is done.'
                : `You are ${pct}% through the path.`}
          </h2>

          <dl className="path-facts mt-m">
            <div>
              <dt>Courses finished</dt>
              <dd>{finished} of {courses.length}</dd>
            </div>
            <div>
              <dt>Lessons and quizzes</dt>
              <dd>{done} of {items}</dd>
            </div>
            <div>
              <dt>Assessments sat</dt>
              <dd>{passed} of {TRACKS.length}</dd>
            </div>
          </dl>
        </div>

        <div className="path-hero-cta">
          {next && open ? (
            <>
              <LinkButton to={next.type === 'quiz' ? `/quizzes/${next.id}` : `/lessons/${next.id}`}>
                {done ? 'Continue' : 'Start the path'} <Icon name="arrow" className="arr" />
              </LinkButton>
              <p className="spec mt-s">{next.title}</p>
              <p className="spec">in {open.title}</p>
            </>
          ) : (
            <>
              <LinkButton to="/assessments" variant="quiet">Sit an assessment</LinkButton>
              <p className="spec mt-s">every course finished</p>
            </>
          )}
        </div>
      </Card>

      <div className="path-tools">
        <Segmented options={FILTERS} value={filter} onChange={setFilter} label="Track filter" />
        <span className="spec">{shown} {shown === 1 ? 'course' : 'courses'} shown</span>
      </div>

      {tracks.map(track => (
        <TrackSection key={track.id} track={track} library={library} profile={profile} />
      ))}

      {/* where the path ends */}
      <Reveal className="path-end">
        <span className="path-end-glyph" aria-hidden="true"><CertificateGlyph /></span>
        <div>
          <b>Finish a track, earn its certificate</b>
          <p className="small muted mt-s">
            Complete every course in a track and its participation certificate opens on your profile,
            ready to carry your name and be printed.
          </p>
        </div>
        <LinkButton to="/profile#certificates" variant="quiet" size="sm">Certificates</LinkButton>
      </Reveal>
    </div>
  );
}
