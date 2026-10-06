/* ============================================================
   DEMLX — content service
   Reads the course library once and caches it for the session.
   [BACKEND] swap the bodies of these functions for API calls.
   ============================================================ */
import type { ContentLibrary, Course, Curriculum, Lesson, Quiz } from '@/types';
import { getJson, staticUrl } from './api';

let libraryPromise: Promise<ContentLibrary> | null = null;

/** Load the whole library. Concurrent callers share one request. */
export function loadLibrary(): Promise<ContentLibrary> {
  if (!libraryPromise) {
    libraryPromise = Promise.all([
      getJson<Record<string, Course>>(staticUrl('courses.json')),
      getJson<Record<string, Curriculum>>(staticUrl('curricula.json')),
      getJson<Record<string, Lesson>>(staticUrl('lessons.json')),
      getJson<Record<string, Quiz>>(staticUrl('quizzes.json')),
    ]).then(([courses, curricula, lessons, quizzes]) => ({ courses, curricula, lessons, quizzes }));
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
