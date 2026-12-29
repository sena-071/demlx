/* ============================================================
   DEMLX — content service
   Reads the course library once and caches it for the session.
   [BACKEND] swap the bodies of these functions for API calls.
   ============================================================ */
import type { Citation, ContentLibrary, Course, Curriculum, Lesson, Quiz, Source } from '@/types';
import { getJson, staticUrl } from './api';

let libraryPromise: Promise<ContentLibrary> | null = null;

/** One whole course in a single file: public/data/mlops.json. */
interface TrackBundle {
  course: Course;
  curriculum: Curriculum;
  lessons: Record<string, Lesson>;
  quizzes: Record<string, Quiz>;
}

/** Load the whole library. Concurrent callers share one request. */
export function loadLibrary(): Promise<ContentLibrary> {
  if (!libraryPromise) {
    libraryPromise = Promise.all([
      getJson<Record<string, Course>>(staticUrl('courses.json')),
      getJson<Record<string, Curriculum>>(staticUrl('curricula.json')),
      getJson<Record<string, Lesson>>(staticUrl('lessons.json')),
      getJson<Record<string, Quiz>>(staticUrl('quizzes.json')),
      /* the registry is additive: content written before it existed has no
         citations, so a missing or empty file must not fail the load */
      getJson<{ sources?: Record<string, Source> }>(staticUrl('sources.json'))
        .then(d => d.sources ?? {})
        .catch(() => ({} as Record<string, Source>)),
      /* the MLOps course ships in its own file until the server registers
         the track; without it the rest of the library still loads */
      getJson<TrackBundle>(staticUrl('mlops.json')).catch(() => null),
    ]).then(([courses, curricula, lessons, quizzes, sources, mlops]) => {
      if (mlops?.course?.id) {
        courses = { ...courses, [mlops.course.id]: mlops.course };
        curricula = { ...curricula, [mlops.course.id]: mlops.curriculum };
        lessons = { ...lessons, ...mlops.lessons };
        quizzes = { ...quizzes, ...mlops.quizzes };
      }
      return { courses, curricula, lessons, quizzes, sources };
    });
    // a failed load must not be cached, otherwise a retry can never succeed
    libraryPromise.catch(() => { libraryPromise = null; });
  }
  return libraryPromise;
}

/* ---------- derived reads, kept next to the data they describe ---------- */

export const listCourses = (lib: ContentLibrary): Course[] => Object.values(lib.courses);

export const coursesInTrack = (lib: ContentLibrary, track: string): Course[] =>
  listCourses(lib).filter(c => c.stage === track);

export const quizzesInCourse = (lib: ContentLibrary, courseId: string): Quiz[] =>
  Object.values(lib.quizzes).filter(q => q.course_id === courseId);

/** Every lesson and quiz of a course, flattened in reading order. */
export function flattenCurriculum(curriculum: Curriculum) {
  return curriculum.flatMap(module =>
    module.lessons.map(item => ({ ...item, module: module.id, moduleTitle: module.title })));
}

/** The library counts shown on the home and about pages. */
export function libraryCounts(lib: ContentLibrary) {
  return {
    courses: Object.keys(lib.courses).length,
    lessons: Object.keys(lib.lessons).length,
    exercises: Object.values(lib.lessons)
      .reduce((n, l) => n + l.blocks.filter(b => b.type === 'exercise').length, 0),
    questions: Object.values(lib.quizzes).reduce((n, q) => n + q.questions.length, 0),
  };
}


/* ---------- provenance ---------- */

/** Resolve a citation against the registry. Unknown ids resolve to null. */
export function resolveCitation(lib: ContentLibrary, cite: Citation): (Source & { locator?: string }) | null {
  const src = lib.sources?.[cite.sourceId];
  return src ? { ...src, locator: cite.locator } : null;
}

/**
 * Every citation in the library that does not resolve to a registry entry.
 *
 * This is the guard behind "never invent a source": content may only point
 * at something that was fetched and recorded, so a citation invented in a
 * lesson shows up here instead of rendering as an authoritative link.
 */
export function danglingCitations(lib: ContentLibrary): Array<{ where: string; sourceId: string }> {
  const bad: Array<{ where: string; sourceId: string }> = [];
  const known = lib.sources ?? {};

  Object.values(lib.lessons).forEach(lesson => {
    (lesson.references ?? []).forEach(ref => {
      if (!known[ref.sourceId]) bad.push({ where: `lesson:${lesson.id}`, sourceId: ref.sourceId });
    });
  });

  Object.values(lib.quizzes).forEach(quiz => {
    quiz.questions.forEach((question, i) => {
      const ref = question.reference;
      if (ref && !known[ref.sourceId]) bad.push({ where: `quiz:${quiz.id}#${i + 1}`, sourceId: ref.sourceId });
    });
  });

  return bad;
}
