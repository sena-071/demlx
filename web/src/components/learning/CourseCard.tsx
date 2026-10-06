import { CardLink } from '@/components/ui/Card';
import { Icon } from '@/components/ui/Icon';
import { LevelMeter } from '@/components/ui/Badge';
import { ProgressBar } from '@/components/ui/Progress';
import { COURSE_ICON } from '@/data/icons';
import { pad2 } from '@/lib/format';
import type { Course, CourseProgress } from '@/types';

/**
 * One course in the library grid. Every card carries the same rows in the
 * same order — glyph, title, blurb, facts, progress — so a column of them
 * lines up and can be compared down the page rather than read one by one.
 */
export function CourseCard({ course, progress, index }: {
  course: Course;
  progress: CourseProgress;
  /** position within its track, from 0 */
  index: number;
}) {
  const state = progress.complete ? 'done' : progress.started ? 'current' : 'todo';

  return (
    <CardLink to={`/courses/${course.id}`} className={`course-card is-${state}`}>
      <div className="cc-top">
        <span className="cc-glyph"><Icon name={COURSE_ICON[course.id] ?? 'courses'} /></span>
        <span className="cc-index">{pad2(index + 1)}</span>
        <LevelMeter level={course.difficulty} showLabel />
      </div>

      <h3>{course.title}</h3>
      <p className="cc-desc">{course.description}</p>

      <ul className="cc-facts">
        <li><Icon name="courses" />{course.module_count} modules</li>
        <li><Icon name="book" />{progress.lessons} lessons</li>
        <li><Icon name="quiz" />{progress.quizzes} quizzes</li>
      </ul>

      <div className="cc-foot">
        <ProgressBar value={progress.pct / 100} />
        <div className="cc-foot-row">
          <span className="spec">
            {progress.complete
              ? 'complete'
              : progress.done
                ? `${progress.done} of ${progress.total} done`
                : 'not started'}
          </span>
          <span className="cc-go">
            {progress.complete ? 'Review' : progress.started ? 'Continue' : 'Start'}
            <Icon name="chevronR" />
          </span>
        </div>
      </div>
    </CardLink>
  );
}
