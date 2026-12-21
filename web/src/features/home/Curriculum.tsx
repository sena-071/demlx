import { useId, useState } from 'react';
import { outline } from 'virtual:demlx-catalogue';
import type { OutlineCourse } from 'virtual:demlx-catalogue';
import { LinkButton } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { TRACKS } from '@/data/tracks';
import { useLanding } from '@/hooks/useLanding';

const BY_TRACK = TRACKS.map(track => {
  const courses = outline.filter(course => course.track === track.name);
  return { id: track.id, courses, lessons: courses.reduce((n, c) => n + lessonCount(c), 0) };
});

function lessonCount(course: OutlineCourse) {
  return course.modules.reduce((n, module) => n + module.lessons.length, 0);
}

/** One course: its level and size at a glance, every lesson title on opening.
    Built on the product's accordion classes, so it moves the way the FAQ does. */
function CourseRow({ course, startOpen }: { course: OutlineCourse; startOpen: boolean }) {
  const t = useLanding().curriculum;
  const id = useId();
  const [open, setOpen] = useState(startOpen);

  return (
    <li className={`acc-item lp-course${open ? ' open' : ''}`}>
      <h4 className="acc-head">
        <button
          className="acc-btn"
          type="button"
          id={`${id}-h`}
          aria-expanded={open}
          aria-controls={`${id}-p`}
          onClick={() => setOpen(v => !v)}
        >
          <span className="lp-course-name">
            <bdi className="acc-q" lang="en" translate="no">{course.title}</bdi>
            <span className="lp-course-meta">
              <span>{t.levels[course.level]}</span>
              <span>{t.modules(course.modules.length)}</span>
              <span>{t.lessons(lessonCount(course))}</span>
            </span>
          </span>
          <span className="acc-sign" aria-hidden="true"><Icon name="chevron" /></span>
        </button>
      </h4>
      <div className="acc-panel" id={`${id}-p`} role="region" aria-labelledby={`${id}-h`} inert={!open}>
        <div className="acc-clip">
          <div className="lp-course-body">
            {t.courses[course.id] ? <p>{t.courses[course.id]}</p> : null}
            <ul className="lp-modules">
              {course.modules.map(module => (
                <li key={module.title}>
                  <h5><bdi lang="en" translate="no">{module.title}</bdi></h5>
                  <ul>
                    {module.lessons.map(title => <li key={title}><bdi lang="en" translate="no">{title}</bdi></li>)}
                    {module.quiz ? <li className="lp-module-quiz">{t.quiz}</li> : null}
                  </ul>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </li>
  );
}

/** Both tracks in full, open to anyone, from the catalogue the product itself reads. */
export function Curriculum() {
  const t = useLanding().curriculum;
  return (
    <section className="lp-section" id="curriculum">
      {/* the address this section had before; links to it still land here */}
      <span id="route" className="lp-old-anchor" />
      <div className="lp-wrap">
        <header className="lp-head">
          <h2>{t.head}</h2>
          <p>{t.lead} {t.titlesNote}</p>
        </header>

        {BY_TRACK.map((track, i) => (
          <div className="lp-track" key={track.id}>
            <div className="lp-track-head">
              <h3>{t.tracks[track.id].name}</h3>
              <p>{t.tracks[track.id].blurb}</p>
              <p className="lp-track-size"><span>{t.coursesN(track.courses.length)}</span><span>{t.lessons(track.lessons)}</span></p>
            </div>
            <ol className="accordion lp-courses">
              {track.courses.map((course, n) => (
                <CourseRow key={course.id} course={course} startOpen={i === 0 && n === 0} />
              ))}
            </ol>
          </div>
        ))}

        <div className="lp-next">
          <p>{t.open}</p>
          <LinkButton to="/register" size="lg">{t.start} <Icon name="arrow" className="arr" /></LinkButton>
        </div>
      </div>
    </section>
  );
}
