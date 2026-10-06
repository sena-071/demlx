import { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { Badge, Chip, LevelMeter } from '@/components/ui/Badge';
import { Button, LinkButton } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { EmptyState } from '@/components/ui/EmptyState';
import { ErrorState } from '@/components/ui/ErrorState';
import { Icon } from '@/components/ui/Icon';
import { PageLoading } from '@/components/ui/Skeleton';
import { ProgressBar, ProgressRing } from '@/components/ui/Progress';
import { COURSE_ICON } from '@/data/icons';
import { TRACKS, trackIdOf } from '@/data/tracks';
import { useToast } from '@/app/ToastProvider';
import { useContent } from '@/hooks/useContent';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useProgress } from '@/hooks/useProgress';
import { courseProgress, nextItem, progress } from '@/services/progress';
import { pad2 } from '@/lib/format';
import type { Module, NextItem, Profile } from '@/types';

/** One module: a numbered card that opens to show what is inside it. */
function ModuleBlock({ module, index, profile, openByDefault, currentId }: {
  module: Module;
  index: number;
  profile: Profile;
  openByDefault: boolean;
  currentId?: string;
}) {
  const [open, setOpen] = useState(openByDefault);

  const done = module.lessons.filter(i =>
    i.type === 'quiz' ? Boolean(profile.quizzes[i.id]) : Boolean(profile.lessons[i.id])).length;
  const total = module.lessons.length;
  const complete = done === total;
  const state = complete ? 'done' : done ? 'current' : 'todo';

  return (
    <section className={`module is-${state}`}>
      <button
        className="module-head"
        type="button"
        aria-expanded={open}
        aria-controls={`mod-${module.id}`}
        onClick={() => setOpen(v => !v)}
      >
        <span className="mod-n" aria-hidden="true">
          {complete ? <Icon name="check" /> : pad2(index + 1)}
        </span>

        <span className="mod-id">
          <span className="mod-title">{module.title}</span>
          <span className="spec mod-meta">{total} {total === 1 ? 'item' : 'items'}</span>
        </span>

        <span className="mod-gauge">
          <ProgressBar value={total ? done / total : 0} />
          <span className="spec">{done}/{total}</span>
        </span>

        <span className="caret"><Icon name="chevron" /></span>
      </button>

      <div className="module-body" id={`mod-${module.id}`} hidden={!open}>
        {module.lessons.map(item => {
          const isQuiz = item.type === 'quiz';
          const result = isQuiz ? profile.quizzes[item.id] : null;
          const itemDone = isQuiz ? Boolean(result) : Boolean(profile.lessons[item.id]);
          const classes = `item${itemDone ? ' done' : ''}${currentId === item.id ? ' current' : ''}`;

          return (
            <Link key={item.id} className={classes} to={isQuiz ? `/quizzes/${item.id}` : `/lessons/${item.id}`}>
              <span className="state" aria-hidden="true"><Icon name="check" /></span>
              <span className="item-kind" aria-hidden="true">
                <Icon name={isQuiz ? 'quiz' : 'book'} />
              </span>
              <span className="item-title">{item.title}</span>
              {currentId === item.id ? <Badge tone="red">up next</Badge> : null}
              {result ? <span className="kind">{result.pct}%</span> : null}
            </Link>
          );
        })}
      </div>
    </section>
  );
}

/** A course: what it is, what it takes, and every step inside it. */
export default function CourseDetail() {
  const { courseId = '' } = useParams();
  const { library, loading, error } = useContent();
  const profile = useProgress();
  const toast = useToast();

  const course = library?.courses[courseId];
  usePageTitle(course?.title ?? 'Course');

  if (loading) return <PageLoading />;
  if (error || !library) return <ErrorState error={error ?? new Error('No content')} />;

  if (!course) {
    return (
      <div className="wrap">
        <EmptyState
          icon="info"
          title="That course does not exist."
          style={{ marginTop: 60 }}
          action={<LinkButton to="/courses" variant="quiet" size="sm">Back to courses</LinkButton>}
        >
          It may have been renamed. The library has every published course.
        </EmptyState>
      </div>
    );
  }

  const curriculum = library.curricula[courseId] ?? [];
  const p = courseProgress(profile, courseId, curriculum);
  const next: NextItem | null = nextItem(profile, curriculum);
  const enrolled = profile.enrolled.includes(courseId);

  const trackId = trackIdOf(course.stage);
  const trackNo = TRACKS.findIndex(t => t.id === trackId) + 1;
  const position = Object.values(library.courses).filter(c => c.stage === course.stage).findIndex(c => c.id === courseId) + 1;

  return (
    <div className="wrap" id="course-root">
      <nav className="crumbs" aria-label="Breadcrumb">
        <Link to="/courses">Courses</Link>
        <Icon name="chevronR" />
        <Link to="/path">{course.stage}</Link>
        <Icon name="chevronR" />
        <span aria-current="page">{course.title}</span>
      </nav>

      <header className="course-hero">
        <div className="ch-body">
          <p className="spec">
            <span className="idx">track {pad2(trackNo)}</span>
            {` ${course.stage.toLowerCase()} · course ${pad2(position)}`}
          </p>

          <h1 className="ch-title">
            <span className="ch-glyph" aria-hidden="true">
              <Icon name={COURSE_ICON[courseId] ?? 'courses'} />
            </span>
            {course.title}
          </h1>

          <p className="lead mt-m">{course.description}</p>

          <dl className="ch-facts">
            <div><dt>Level</dt><dd><LevelMeter level={course.difficulty} showLabel /></dd></div>
            <div><dt>Modules</dt><dd>{course.module_count}</dd></div>
            <div><dt>Lessons</dt><dd>{p.lessons}</dd></div>
            <div><dt>Quizzes</dt><dd>{p.quizzes}</dd></div>
          </dl>
        </div>

        <Card className="ch-panel">
          <ProgressRing pct={p.pct} size={104} label="done" />

          <p className="spec ch-panel-count">{p.done} of {p.total} items</p>

          {next ? (
            <>
              <LinkButton
                block
                to={next.type === 'quiz' ? `/quizzes/${next.id}` : `/lessons/${next.id}`}
              >
                {p.done ? 'Continue' : 'Start course'} <Icon name="arrow" className="arr" />
              </LinkButton>
              <p className="spec ch-panel-next">{next.title}</p>
            </>
          ) : (
            <>
              <Badge tone="done"><Icon name="check" /> course complete</Badge>
              <LinkButton block to="/courses" variant="quiet">Back to the library</LinkButton>
            </>
          )}

          {enrolled ? (
            <span className="spec ch-panel-saved"><Icon name="check" />on your path</span>
          ) : (
            <Button
              block
              variant="ghost"
              size="sm"
              onClick={() => { progress.enroll(courseId); toast(`${course.title} added to your path`); }}
            >
              Save to my path
            </Button>
          )}
        </Card>
      </header>

      <div className="course-layout">
        <div>
          <div className="row-between" style={{ marginBottom: 16 }}>
            <h2 className="with-glyph"><Icon name="courses" />Curriculum</h2>
            <span className="spec">{p.done} of {p.total} complete</span>
          </div>

          {curriculum.map((module, i) => (
            <ModuleBlock
              key={module.id}
              module={module}
              index={i}
              profile={profile}
              openByDefault={next ? module.id === next.module : i === 0}
              currentId={next?.id}
            />
          ))}
        </div>

        <aside className="course-aside">
          <Card className="aside-card">
            <h3 className="with-glyph"><Icon name="target" />What you&apos;ll be able to do</h3>
            <ul className="checklist mt-m">
              {(course.learn ?? []).map((line, i) => (
                <li key={i}><span className="ic"><Icon name="check" /></span><span>{line}</span></li>
              ))}
            </ul>
          </Card>

          <Card className="aside-card">
            <h3 className="with-glyph"><Icon name="spark" />Skills you build</h3>
            <div className="chip-set mt-m">
              {(course.skills ?? []).map(s => <Chip key={s}>{s}</Chip>)}
            </div>

            <h4 className="aside-sub">Tools you use</h4>
            <div className="chip-set mt-s">
              {(course.tools ?? []).map(s => <Chip key={s}>{s}</Chip>)}
            </div>
          </Card>
        </aside>
      </div>
    </div>
  );
}
