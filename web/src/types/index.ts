/* ============================================================
   DEMLX — domain types
   These describe the shapes the UI works with. The content types match
   the JSON exported from the course library and, later, the API
   responses; the progress types describe what the learner accumulates.
   ============================================================ */

/* ---------- content ---------- */

import type { IconName } from '@/data/icons';

export type TrackId = 'data-engineering' | 'machine-learning' | 'mlops';
export type TrackName = 'Data Engineering' | 'Machine Learning' | 'MLOps';
export type Difficulty = 'Beginner' | 'Intermediate' | 'Advanced' | 'Mixed';

export interface Track {
  id: TrackId;
  name: TrackName;
  blurb: string;
  /** the server runs a final assessment for this track */
  assessment: boolean;
  /** the server issues a certificate of participation for this track */
  certificate: boolean;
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
  /** progressive hints, revealed one at a time; `hint` is the first when this is absent */
  hints?: string[];
  /** why the reference solution works, shown with it */
  explanation?: string;
  /** the language the answer is written in; python when absent */
  lang?: string;
}

/* ---------- provenance ----------
   Every educational claim has to be traceable. A lesson or a question
   never carries a URL of its own: it points at an entry in the source
   registry (data/sources.json), which is the only place a source may be
   defined. That makes "never cite what was not verified" checkable —
   an unknown id fails validation instead of shipping a plausible lie. */

export type SourceKind =
  /** official documentation published by the technology's own maintainers */
  | 'documentation'
  /** peer-reviewed or university-published academic material */
  | 'academic'
  /** a recognised technical organisation or standards body */
  | 'organisation';

export interface Source {
  id: string;
  title: string;
  /** the publishing organisation or the authors */
  org: string;
  url: string;
  kind: SourceKind;
  /** ISO date the URL was last fetched and confirmed to exist */
  retrieved: string;
  /** edition or version, where the source states one */
  edition?: string;
}

/** A pointer from a piece of content to a place inside a Source. */
export interface Citation {
  /** must match a Source.id in the registry */
  sourceId: string;
  /** the section, chapter or page the claim comes from */
  locator?: string;
}

export type BlockType =
  | 'heading' | 'paragraph' | 'list' | 'code'
  | 'tip' | 'warning' | 'summary' | 'table' | 'exercise'
  /** work done in the learner's own editor, not in the page */
  | 'practice'
  /** a setup step: install something, then verify it */
  | 'setup'
  /** the guide's untracked version of `practice` */
  | 'steps'
  /** a displayed formula: MathML made from LaTeX when the content is built */
  | 'formula'
  /** a chart or diagram drawn by the lesson's own code when the content is built */
  | 'figure';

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
  /** formula: the LaTeX source and the MathML built from it */
  tex?: string;
  mathml?: string;
  /** formula: each symbol (as MathML) and what it stands for */
  where?: [symbol: string, meaning: string][];
  /** figure: the image file under data/, its text alternative and caption */
  src?: string;
  alt?: string;
  caption?: string;
}

export interface Lesson {
  id: string;
  title: string;
  course: string;
  module?: string;
  /** what the learner can do once the lesson is finished */
  objectives?: string[];
  /** lesson ids, or plain prose, the learner should have behind them */
  prerequisites?: string[];
  blocks: LessonBlock[];
  /** where the material came from; empty means original explanation */
  references?: Citation[];
}

/* The corpus is currently all multiple choice; the others are the
   formats the curriculum brief calls for. `choices` + `correct` carry
   every one of them: a true/false question is two choices, a code or
   output question puts the stem in `code`. */
export type QuestionKind =
  | 'mcq' | 'true-false' | 'code-output' | 'find-the-bug' | 'math' | 'scenario'
  /** several statements, one choice per combination of them */
  | 'multiple-answer';

export interface Question {
  q: string;
  choices: string[];
  correct: number;
  explanation: string;
  /** absent means 'mcq', which is what every existing question is */
  type?: QuestionKind;
  difficulty?: Difficulty;
  /** a snippet the question is about, shown above the choices */
  code?: string;
  lang?: string;
  /** why each wrong choice is wrong, indexed like `choices` */
  distractors?: string[];
  /** where the answer is documented */
  reference?: Citation;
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
  /** set when the quiz belongs to one lesson rather than a whole course */
  lesson_id?: string;
  /** set on a module assessment */
  module_id?: string;
  /** true for a track assessment assembled from the whole question bank */
  isAssessment?: boolean;
}

/** Everything the content layer hands to the UI, keyed by id. */
export interface ContentLibrary {
  /** the source registry: the only place a citation may resolve to */
  sources?: Record<string, Source>;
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
  /** how far from the current tier to the next one, 0 to 1 (1 at the top tier) */
  fill: number;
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
  /** the learner has answered the browser-notification opt-in, either way */
  pushAsked: boolean;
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
  /** a seeded placeholder, not a real learner; the row is marked in the UI */
  demo?: boolean;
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
  /** the verb on the row's action link; only meaningful with `to` */
  action?: string;
  /** a glyph for this notice specifically, where the kind's own is too vague */
  icon?: IconName;
  /** the learner still has to do something about this one */
  todo?: boolean;
  read: boolean;
  /** cleared from the list by the learner */
  dismissed?: boolean;
}

export interface FaqItem {
  /** the question, as a learner would ask it */
  q: string;
  /** the answer, one short paragraph */
  a: string;
}

/* ---------- projects ----------
   Generated into public/data/projects.json by design/content/build.py.
   Durations are estimates and say so wherever they are shown. */

export type ProjectLevel = 'Beginner' | 'Intermediate' | 'Advanced';

export interface ProjectFile { path: string; code: string; note?: string }

export interface ProjectMilestone {
  id: string;
  title: string;
  goal: string;
  steps: string[];
  /** how the learner knows the milestone is finished */
  done_when: string;
}

export interface ProjectCriterion { criterion: string; weight: number; strong: string; developing: string }

export interface Project {
  id: string;
  title: string;
  track: TrackId;
  level: ProjectLevel;
  summary: string;
  /** [low, high] hours: an estimate */
  estimate_hours: [number, number];
  skills: string[];
  technologies: string[];
  /** course ids this project builds on */
  courses: string[];
  prerequisites: string[];
  problem: string[];
  objectives: string[];
  dataset: {
    name: string;
    synthetic: boolean;
    origin: string;
    description: string;
    /** [name, type, meaning] */
    columns: string[][];
    generator?: ProjectFile;
  };
  setup: { requirements: string; steps: string[] };
  milestones: ProjectMilestone[];
  starter: ProjectFile[];
  deliverables: string[];
  validation: string[];
  rubric: ProjectCriterion[];
  mistakes: string[];
  hints: string[];
  solution: { overview: string; files: ProjectFile[]; explanation: string[] };
  reflection: string[];
  portfolio: string[];
  references: Citation[];
  /** the id the server stores submissions under, where it has one */
  server_id: string | null;
}

export interface ProjectLibrary {
  tracks: TrackId[];
  levels: ProjectLevel[];
  projects: Project[];
}

/* ---------- challenges ----------
   Generated into public/data/challenges.json by design/content/build.py.
   Self-checked: the learner runs the tests locally; every reference solution
   passes them and every starter fails them (design/content/test_examples.py). */

export type ChallengeSubject =
  | 'python' | 'sql' | 'data-analysis' | 'statistics'
  | 'machine-learning' | 'deep-learning' | 'data-engineering' | 'mlops';

export interface CodingChallenge {
  id: string;
  title: string;
  subject: ChallengeSubject;
  level: ProjectLevel;
  /** an estimate */
  minutes: number;
  summary: string;
  problem: string[];
  input: string;
  output: string;
  examples: { call: string; result: string }[];
  starter: string;
  tests: string;
  hints: string[];
  edge_cases: string[];
  solution: string;
  explanation: string[];
  references: Citation[];
  /** course ids the challenge draws on */
  courses: string[];
  requires: string[];
}

/* ---------- assessments ----------
   Generated into public/data/assessments.json by design/content/build.py: a
   layer over existing quizzes, challenges and projects that adds no
   curriculum item and changes no progress or certificate rule. */

export interface CourseAssessment {
  course: string;
  title: string;
  stage: string;
  /** 'final': the course's final quiz; 'modules': every module quiz */
  knowledge: { kind: 'final' | 'modules'; quizzes: string[] };
  challenges: string[];
  projects: string[];
}

export interface AssessmentLibrary {
  pass_mark: number;
  untimed: boolean;
  rubric: ProjectCriterion[];
  completion: string[];
  track_completion: string[];
  courses: CourseAssessment[];
  tracks: { track: TrackId; name: string; final: boolean; project: string; courses: string[] }[];
}

export interface ChallengeLibrary {
  subjects: { id: ChallengeSubject; name: string }[];
  levels: ProjectLevel[];
  challenges: CodingChallenge[];
}
