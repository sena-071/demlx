/* ============================================================
   DEMLX — what the homepage phone shows
   A verbatim excerpt of a real lesson, so the screen in the hero is a
   genuine DEMLX page and not an invented one: "What Is a Data Pipeline?"
   (lessons.json -> dp-l1, course data-pipelines, module m1), and its first
   exercise, ex1, solved with the lesson's own solution. The result text
   and the toast are the exact strings ExerciseBlock shows on a pass.

   Kept as a small static excerpt rather than read from lessons.json at
   runtime: the hero renders on first paint, before the 1.2 MB content
   files arrive. If dp-l1 is rewritten, refresh this excerpt from it.
   ============================================================ */

export const HERO_LESSON = {
  course: 'Building Data Pipelines',
  module: { index: '01', title: 'Pipeline Foundations' },
  title: 'What Is a Data Pipeline?',
  position: { lesson: 1, of: 12 },
  exercises: 2,
  /* the real page links within the course only, and this is its first
     lesson, so it shows "next" alone: dp-l2 in curricula.json */
  nav: { next: 'The ETL Pattern' },
  /* the first two of the lesson's five objectives */
  objectives: [
    'Define a data pipeline and say what distinguishes it from a one-off script',
    'Name the properties a pipeline needs that a script does not',
  ],
  intro:
    'You have already written a pipeline. The last lesson of the Python course read a CSV, validated the rows, summarised them and reported what it dropped — that is the whole shape.',
  exercise: {
    title: 'Count what you keep and drop',
    instructions:
      "Read orders.csv with csv.DictReader and print how many rows have a non-blank amount and how many do not, as 'kept N dropped M'.",
    /* the lesson's solution, line by line, as the learner types it */
    solution: [
      'import csv',
      "with open('orders.csv', newline='', encoding='utf-8') as f:",
      '    rows = list(csv.DictReader(f))',
      "kept = [r for r in rows if (r['amount'] or '').strip()]",
      "print(f'kept {len(kept)} dropped {len(rows) - len(kept)}')",
    ],
    expected: 'kept 5 dropped 1',
    resultTitle: 'correct',
    toast: 'Exercise solved · +15 XP',
  },
} as const;
