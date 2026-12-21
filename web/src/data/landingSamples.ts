/* ============================================================
   DEMLX — the lesson material shown on the home page
   Copied from public/data/lessons.json, never written for effect. Each
   entry names the lesson it came from; if that lesson changes, change
   the copy here too. Nothing in this file is an exercise's checks or
   solution, or a question from a quiz: those stay in the courses.
   ============================================================ */

export interface Source { lesson: string; course: string }

/* ---------- hero: code, pipeline, model ---------- */

/** l2, "Variables and Data Types" */
export const CODE_STAGE = {
  source: { lesson: 'Variables and Data Types', course: 'Python Foundations' } satisfies Source,
  code: 'rows = "1248"   # a string, straight from a file\nrows = int(rows)  # now an integer\nprint(rows + 1)',
  output: '1249',
};

/** dp-l1, "What Is a Data Pipeline?": orders.csv and what validate() says about each row */
export const PIPELINE_STAGE = {
  source: { lesson: 'What Is a Data Pipeline?', course: 'Building Data Pipelines' } satisfies Source,
  file: 'orders.csv',
  rows: [
    { id: '1001', customer: 'Amal', amount: '1250', problem: null },
    { id: '1002', customer: 'Bilal', amount: '980', problem: null },
    { id: '1003', customer: 'Karim', amount: '', problem: 'missing amount' },
    { id: '1004', customer: 'Sara', amount: '450', problem: null },
    { id: '1005', customer: 'Nadia', amount: 'N/A', problem: 'amount not a number' },
    { id: '1002', customer: 'Bilal', amount: '980', problem: null },
  ],
  report: '6 rows in, 4 kept, 2 rejected (33.3%)',
};

/** ca-l1, "What Is Regression?": 400 deliveries from the lesson's own seeded
    generator. These are the first 120, as [actual, predicted] minutes from the
    linear regression the lesson fits. Its printed errors, 11.0 and 4.2, are
    for all 400. */
export const MODEL_STAGE = {
  source: { lesson: 'What Is Regression?', course: 'Core ML Algorithms' } satisfies Source,
  mean: 40,
};

export const MODEL_POINTS: ReadonlyArray<readonly [number, number]> = [
  [17.8, 32.9], [63.4, 64.5], [30.2, 31.5], [58, 64.4], [34.5, 41.5], [39.7, 41.6], [58, 60.1], [39.8, 33.2],
  [36.5, 34.2], [19.7, 27.3], [49.8, 53.5], [41.7, 37.8], [52.1, 42.2], [49.2, 46.8], [43.2, 41.2], [48.4, 38.7],
  [19.4, 19.3], [35.7, 36.9], [14.9, 21.8], [25.6, 27.9], [60.8, 49.4], [33.7, 40.4], [48.3, 47.8], [43.3, 49.8],
  [62.2, 61], [57.4, 52.4], [37.1, 37.9], [28.3, 24.4], [32.1, 28.2], [52.1, 49.4], [58, 48.9], [26.7, 22.6],
  [47.8, 48.8], [55.5, 58.3], [40.7, 44.4], [62.4, 59.4], [22.4, 23.8], [63.5, 49.3], [52.5, 42.9], [15.8, 16.7],
  [40.3, 41.5], [66.1, 57], [34.8, 43.7], [29.8, 31.7], [57.9, 52.6], [36.6, 40.7], [38.8, 40.8], [52.3, 53.4],
  [27.3, 23.7], [49.1, 47.9], [49.5, 47], [54.2, 50.7], [29.7, 29.3], [53.4, 47.3], [29.9, 33.2], [14.4, 21.4],
  [48.8, 57.1], [45.8, 53.4], [55.8, 57.9], [36.9, 31.5], [25.4, 24.3], [15.9, 18.7], [48.8, 53.5], [46.2, 48.3],
  [43, 44.5], [30, 32.5], [19.3, 26.2], [51.5, 53.3], [49, 43.4], [50.8, 61], [18.9, 19.9], [29.5, 39.7],
  [60.1, 58.5], [42.2, 45.5], [25.6, 35.7], [16, 15.3], [48.2, 38.7], [48.6, 47.5], [50.5, 44.2], [50.5, 50.3],
  [35.8, 46.2], [26, 23.3], [56.5, 58], [23, 30], [60.8, 56.3], [26.3, 24.6], [50, 52.1], [24.9, 20.4],
  [27.9, 31.9], [41.3, 37.7], [39.1, 43.3], [31.8, 28.8], [35.5, 40.6], [30.3, 22.6], [41.4, 39.7], [53.1, 45.5],
  [26.3, 30.2], [51.3, 53.1], [44.6, 40], [31.3, 44.5], [37.1, 42], [35.5, 30], [48.5, 45.7], [58.5, 53.1],
  [50.5, 51.5], [29.9, 26.8], [34.7, 38], [26.9, 33.4], [46.4, 54.3], [24.7, 27.2], [29.2, 31.6], [18.1, 21.1],
  [14.2, 31.7], [40.4, 49.9], [41.3, 43.5], [36.7, 34.9], [37.4, 39.9], [25.5, 29.6], [43.3, 54.2], [41.3, 30.9],
];

/* ---------- outcomes: a claim, and the output that backs it ---------- */

export const OUTCOME_OUTPUT: ReadonlyArray<{ lesson: string; output: string }> = [
  { lesson: 'Introduction to Data Processing', output: '4 rows in, 2 kept, 2 dropped (50.0%)' },
  {
    lesson: 'Writing Clean, Readable SQL',
    output: 'title | n | avg_score\nSQL Fundamentals | 3 | 89.3\nPython Foundations | 3 | 74.7',
  },
  {
    lesson: 'What Is a Data Pipeline?',
    output: "replacing twice  : ['a', 'b']\nappending twice  : ['a', 'b', 'a', 'b']",
  },
  {
    lesson: 'What Is Regression?',
    output: 'error on rows it trained on : 0.00 minutes\nerror on rows it never saw  : 5.88 minutes',
  },
];

/* ---------- the sample lesson, all from l2 ---------- */

export const SAMPLE = {
  read: [
    'A variable in Python is not a box that holds a value. It is a name bound to an object. The equals sign performs that binding.',
    'int(), float() and str() convert a value to another type. The conversion is explicit on purpose — Python will not quietly turn text into a number on your behalf.',
  ],
  see: {
    code: 'rows = "1248"   # a string, straight from a file\nrows = int(rows)  # now an integer\nprint(rows + 1)   # 1249',
    output: '1249',
  },
  /** the lesson's own worked example, posed as a task */
  write: {
    task: 'quantity holds the text "12" and price holds the text "4.50". Convert both, then print the total.',
    starter: 'quantity = "12"\nprice = "4.50"\n\n# convert both, multiply them, print the total\n',
    expected: '54.0',
  },
  check: {
    question: 'What does int("12.5") do?',
    options: ['Returns 12', 'Returns 12.5', 'Raises ValueError'],
    answer: 2,
    why: 'int("12.5") raises ValueError. int() parses whole numbers only. To get 12 from the text "12.5" you must go through float() first, and accept that you are discarding the decimal.',
  },
} as const;

/* ---------- projects ---------- */

/** dp-l9, "Handling Failures": what alert() prints */
export const ALERT: ReadonlyArray<readonly [string, string]> = [
  ['run for', '2026-03-02'],
  ['failed at', 'validate'],
  ['reason', '3 rejects, limit is 2 (all amount_numeric)'],
  ['effect', "nothing published; yesterday's table is still current"],
  ['next step', 'check the source export, then re-run this date only'],
];
export const ALERT_HEAD = 'PIPELINE orders_daily — FAILED';

/** pp-l4, "Testing a transformation": the three tests it has you write */
export const TESTS = 'def test_excludes_unpaid_orders():\n    ...\n\ndef test_empty_input_returns_empty():\n    ...\n\ndef test_month_with_only_refunds_is_absent():\n    ...';

export const PROJECT_COURSES = {
  pipeline: 'Building Data Pipelines',
  tests: 'Production Pipelines',
  drift: 'Models That Survive Contact',
} as const;
