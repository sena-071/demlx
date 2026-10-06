/* ============================================================
   DEMLX — domain types
   These describe the shapes the UI works with. The content types match
   the JSON exported from the course library and, later, the API
   responses; the progress types describe what the learner accumulates.
   ============================================================ */

/* ---------- content ---------- */

export type TrackId = 'data-engineering' | 'machine-learning';
export type TrackName = 'Data Engineering' | 'Machine Learning';
export type Difficulty = 'Beginner' | 'Intermediate' | 'Advanced' | 'Mixed';

export interface Track {
  id: TrackId;
  name: TrackName;
  blurb: string;
}

export interface Course {
  id: string;
  title: string;
  description: string;
  stage: TrackName;
  difficulty: Difficulty;
  module_count: number;
  lesson_count: number;
  skills?: string[];
  tools?: string[];
  learn?: string[];
}

/** One entry inside a module: either a lesson or the quiz that closes it. */
export interface CurriculumItem {
  id: string;
  title: string;
  type?: 'lesson' | 'quiz';
}

export interface Module {
  id: string;
  title: string;
  lessons: CurriculumItem[];
}

/** A curriculum is the ordered list of modules for one course. */
export type Curriculum = Module[];

export interface Exercise {
  id: string;
  title: string;
  description: string;
  instructions: string;
  starter_code?: string;
  solution?: string;
  /** every fragment an accepted answer must contain, matched loosely */
  checks?: string[];
  expected_output?: string;
  hint?: string;
}

export type BlockType =
  | 'heading' | 'paragraph' | 'list' | 'code'
  | 'tip' | 'warning' | 'summary' | 'table' | 'exercise'
  /** work done in the learner's own editor, not in the page */
  | 'practice'
  /** a setup step: install something, then verify it */
  | 'setup'
  /** the guide's untracked version of `practice` */
  | 'steps';

export interface LessonBlock extends Partial<Exercise> {
  type: BlockType;
  text?: string;
  items?: string[];
  code?: string;
  lang?: string;
  headers?: string[];
  head?: string[];
  rows?: string[][];
  /** how a `steps` block proves itself */
  result?: string;
}

export interface Lesson {
  id: string;
  title: string;
  course: string;
  blocks: LessonBlock[];
}

export interface Question {
  q: string;
  choices: string[];
  correct: number;
  explanation: string;
}

export interface Quiz {
  id: string;
  title: string;
  course_id: string | null;
  course_title: string;
  stage: TrackName;
  difficulty: Difficulty;
  duration_minutes: number;
  questions: Question[];
  /** true for a track assessment assembled from the whole question bank */
  isAssessment?: boolean;
}

/** Everything the content layer hands to the UI, keyed by id. */
export interface ContentLibrary {
  courses: Record<string, Course>;
  curricula: Record<string, Curriculum>;
  lessons: Record<string, Lesson>;
  quizzes: Record<string, Quiz>;
}

/* ---------- learner ---------- */

export interface QuizResult {
  score: number;
  total: number;
  pct: number;
  at: string;
}

/** The learner profile. Local during this phase, server-owned later. */
export interface Profile {
  name: string;
  handle: string;
  bio: string;
  avatar: string;
  joined: string;
  enrolled: string[];
  /** lessonId -> ISO date completed */
  lessons: Record<string, string>;
  /** exerciseKey -> solved */
  exercises: Record<string, boolean>;
  /** quizId -> best result */
  quizzes: Record<string, QuizResult>;
  xp: number;
  streak: number;
}

export interface CourseProgress {
  total: number;
  done: number;
  lessons: number;
  doneLessons: number;
  quizzes: number;
  doneQuizzes: number;
  pct: number;
  started: boolean;
  complete: boolean;
}

export interface Totals {
  lessons: number;
  done: number;
  pct: number;
  quizzes: number;
  avg: number;
  xp: number;
}

export interface Tier {
  key: string;
  name: string;
  min: number;
}

export interface TierState {
  tiers: Tier[];
  current: Tier;
  next: Tier | null;
  toNext: number;
}

export interface NextItem extends CurriculumItem {
  module: string;
  moduleTitle: string;
}

/* ---------- account ---------- */

export type Role = 'guest' | 'student' | 'admin';

/** The simulated session. Replaced by the real one in the backend phase. */
export interface Session {
  email: string;
  name: string;
  role: Role;
  verified: boolean;
  at: number;
}

export interface Preferences {
  /** lessons a day the learner is aiming for */
  dailyGoal: number;
  /** the learner closed the sidebar; the shell runs full width */
  sidebarHidden: boolean;
  notifyReleases: boolean;
  notifyEvents: boolean;
  notifyDigest: boolean;
  showOnBoard: boolean;
  showBio: boolean;
}

/* ---------- leaderboard ---------- */

export interface BoardEntry {
  id: string;
  username: string;
  level: string;
  xp: number;
  joined: string;
  avatar?: string;
  you?: boolean;
}

/* ---------- ui ---------- */

export type Theme = 'dark' | 'light';
export type ToastKind = 'ok' | 'info';

export interface Toast {
  id: number;
  message: string;
  kind: ToastKind;
  leaving?: boolean;
}

export interface NavItem {
  to: string;
  label: string;
  icon: string;
}

export interface NavSection {
  title: string;
  items: NavItem[];
}

/* ---------- notifications ---------- */

/** The three streams a learner can be told about. `release` and `event`
    follow the matching switches in Preferences; `account` always shows. */
export type NoticeKind = 'account' | 'release' | 'event';

export interface Notice {
  id: string;
  kind: NoticeKind;
  /** copy may contain {name}, filled with the learner's username at render */
  title: string;
  body: string;
  /** ISO timestamp */
  at: string;
  /** where the row leads, when it leads anywhere */
  to?: string;
  read: boolean;
}

export interface FaqItem {
  /** the question, as a learner would ask it */
  q: string;
  /** the answer, one short paragraph */
  a: string;
}
