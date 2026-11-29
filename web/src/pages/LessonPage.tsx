import { useEffect, useRef } from 'react';
import { Link, useParams } from 'react-router-dom';
import { Badge } from '@/components/ui/Badge';
import { Button, LinkButton } from '@/components/ui/Button';
import { EmptyState } from '@/components/ui/EmptyState';
import { ErrorState } from '@/components/ui/ErrorState';
import { Icon } from '@/components/ui/Icon';
import { LessonBlocks } from '@/components/learning/LessonBlocks';
import { LessonIntro, LessonSources } from '@/components/learning/LessonFrame';
import { PageLoading } from '@/components/ui/Skeleton';
import { useToast } from '@/app/ToastProvider';
import { useContent } from '@/hooks/useContent';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useProgress } from '@/hooks/useProgress';
import { ProgressBar } from '@/components/ui/Progress';
import { flattenCurriculum } from '@/services/content';
import { courseProgress, progress } from '@/services/progress';
import { pad2 } from '@/lib/format';

/** Thin line under the top bar that tracks reading position. */
function useReadingLine(articleRef: React.RefObject<HTMLElement | null>) {
  const lineRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    let ticking = false;
    const paint = () => {
      ticking = false;
      const article = articleRef.current;
      const line = lineRef.current;
      if (!article || !line) return;
      const top = article.offsetTop;
      const h = article.offsetHeight - window.innerHeight * 0.65;
      const v = h > 0 ? Math.min(1, Math.max(0, (window.scrollY - top) / h)) : 0;
      line.style.setProperty('--p', v.toFixed(4));
    };
    const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(paint); } };
    window.addEventListener('scroll', onScroll, { passive: true });
    paint();
    return () => window.removeEventListener('scroll', onScroll);
  }, [articleRef]);
  return lineRef;
}

/** A lesson: contents on the left, the article and its exercises on the right. */
export default function LessonPage() {
  const { lessonId = '' } = useParams();
  const { library, loading, error } = useContent();
  const profile = useProgress();
  const toast = useToast();
  const articleRef = useRef<HTMLElement>(null);
  const readingLine = useReadingLine(articleRef);

  const lesson = library?.lessons[lessonId];
  usePageTitle(lesson?.title ?? 'Lesson');

  useEffect(() => { window.scrollTo({ top: 0 }); }, [lessonId]);

  if (loading) return <PageLoading />;
  if (error || !library) return <ErrorState error={error ?? new Error('No content')} />;

  if (!lesson) {
    return (
      <div className="wrap">
        <EmptyState
          icon="info"
          title="Lesson not found."
          style={{ marginTop: 40 }}
          action={<LinkButton to="/courses" variant="quiet" size="sm">Browse courses</LinkButton>}
        >
          Pick a course and continue from where you left off.
        </EmptyState>
      </div>
    );
  }

  const course = library.courses[lesson.course];
  const curriculum = library.curricula[lesson.course] ?? [];
  const flat = flattenCurriculum(curriculum);
  const index = flat.findIndex(i => i.id === lessonId);
  const prev = flat[index - 1];
  const next = flat[index + 1];
  const done = Boolean(profile.lessons[lessonId]);
  const exercises = lesson.blocks.filter(b => b.type === 'exercise').length;
  const coursePct = courseProgress(profile, lesson.course, curriculum);

  const href = (item: { id: string; type?: string }) =>
    item.type === 'quiz' ? `/quizzes/${item.id}` : `/lessons/${item.id}`;

  const toggleComplete = () => {
    if (progress.lessonDone(lessonId)) {
      progress.uncompleteLesson(lessonId);
      toast('Marked as not complete');
    } else {
      progress.completeLesson(lessonId, lesson.course);
      toast('Lesson complete · +10 XP');
    }
  };

  return (
    <>
      <div className="read-line" aria-hidden="true" ref={readingLine} />

      <div className="wrap" style={{ paddingTop: 28 }}>
        <div className="lesson-layout">
          <aside className="lesson-toc">
            <Link className="toc-back" to={`/courses/${course.id}`}>
              <Icon name="chevronL" />{course.title}
            </Link>

            <div className="toc-standing">
              <div className="row-between">
                <span className="spec">course progress</span>
                <b>{coursePct.pct}%</b>
              </div>
              <ProgressBar className="mt-s" value={coursePct.pct / 100} />
              <p className="spec mt-s">{coursePct.done} of {coursePct.total} items done</p>
            </div>

            {curriculum.map((module, mi) => {
              const items = module.lessons;
              const doneHere = items.filter(i => (i.type === 'quiz'
                ? Boolean(profile.quizzes[i.id])
                : Boolean(profile.lessons[i.id]))).length;
              const here = items.some(i => i.id === lessonId);

              return (
                <div className={`grp${here ? ' is-here' : ''}`} key={module.id}>
                  <b>
                    <span>{pad2(mi + 1)} · {module.title}</span>
                    <span className="grp-count">{doneHere}/{items.length}</span>
                  </b>

                  {items.map(item => {
                    const itemDone = item.type === 'quiz'
                      ? Boolean(profile.quizzes[item.id])
                      : Boolean(profile.lessons[item.id]);
                    return (
                      <Link
                        key={item.id}
                        className={`toc-link${itemDone ? ' done' : ''}`}
                        to={href(item)}
                        aria-current={item.id === lessonId ? 'page' : undefined}
                      >
                        <span className="toc-tick" aria-hidden="true">
                          <Icon name="check" />
                        </span>
                        <span className="toc-text">{item.title}</span>
                      </Link>
                    );
                  })}
                </div>
              );
            })}
          </aside>

          <article className="lesson-main" ref={articleRef}>
            <header className="lesson-head">
              <p className="spec">
                <span className="idx">{pad2(index + 1)}</span>
                {` ${flat[index]?.moduleTitle ?? ''}`}
              </p>
              <h1 className="mt-s">{lesson.title}</h1>
              <div className="spec-row mt-m">
                <span className="spec"><Icon name="book" />lesson {index + 1} of {flat.length}</span>
                {exercises ? (
                  <>
                    <span className="spec-sep" />
                    <span className="spec">
                      <Icon name="code" />{exercises} {exercises === 1 ? 'exercise' : 'exercises'}
                    </span>
                  </>
                ) : null}
                {done ? <Badge tone="done"><Icon name="check" /> completed</Badge> : null}
              </div>
            </header>

            <LessonIntro lesson={lesson} />

            <div className="lesson-body">
              <LessonBlocks blocks={lesson.blocks} lessonId={lessonId} />
            </div>

            <LessonSources lesson={lesson} library={library} />

            <div className="row mt-xl" style={{ gap: 12, flexWrap: 'wrap' }}>
              <Button variant={done ? 'quiet' : 'primary'} onClick={toggleComplete}>
                {done ? <>Completed <Icon name="check" /></> : 'Mark lesson complete'}
              </Button>
              {next ? (
                <LinkButton to={href(next)} variant="ghost">
                  Next <Icon name="arrow" className="arr" />
                </LinkButton>
              ) : null}
            </div>

            <nav className="lesson-nav" aria-label="Lesson navigation">
              {prev ? (
                <Link to={href(prev)}>
                  <span className="dir">← previous</span>
                  <span className="ttl">{prev.title}</span>
                </Link>
              ) : <span />}
              {next ? (
                <Link className="next" to={href(next)}>
                  <span className="dir">next →</span>
                  <span className="ttl">{next.title}</span>
                </Link>
              ) : null}
            </nav>
          </article>
        </div>
      </div>
    </>
  );
}
