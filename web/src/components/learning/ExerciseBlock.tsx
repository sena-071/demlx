import { useState } from 'react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { CodeBlock } from './CodeBlock';
import { useToast } from '@/app/ToastProvider';
import { progress } from '@/services/progress';
import { useProgress } from '@/hooks/useProgress';
import type { LessonBlock } from '@/types';

/** Loose comparison: whitespace, quotes and comments should not matter. */
function normalise(code: string): string {
  return code.replace(/#[^\n]*/g, '').replace(/\s+/g, ' ').replace(/['"]/g, '"').trim().toLowerCase();
}

/**
 * An answer passes only when it contains every fragment the author listed
 * in `checks`. Without a list the whole solution has to be there — never
 * just its opening, which used to let the first line of a starter file
 * pass for a finished answer.
 */
function passes(code: string, exercise: LessonBlock): boolean {
  const answer = normalise(code);
  if (!answer) return false;

  const checks = exercise.checks ?? [];
  if (checks.length) return checks.every(fragment => answer.includes(normalise(fragment)));

  const solution = normalise(exercise.solution ?? '');
  return solution.length > 0 && answer.includes(solution);
}

interface ExerciseProps {
  exercise: LessonBlock;
  lessonId: string;
}

/**
 * The write step of a lesson: starter code, a check against the expected
 * answer, a hint and the solution. Checking is deliberately forgiving —
 * it teaches, it does not grade.
 */
export function ExerciseBlock({ exercise, lessonId }: ExerciseProps) {
  const key = `${lessonId}:${exercise.id}`;
  const profile = useProgress();
  const toast = useToast();
  const solved = Boolean(profile.exercises[key]);

  const [code, setCode] = useState(exercise.starter_code ?? '');
  const [checking, setChecking] = useState(false);
  const [tries, setTries] = useState(0);
  const [revealed, setRevealed] = useState(false);
  const [result, setResult] = useState<{ ok: boolean; title: string; body: string } | null>(null);
  const hints = exercise.hints?.length ? exercise.hints : exercise.hint ? [exercise.hint] : [];
  const [shownHints, setShownHints] = useState(0);
  const lang = exercise.lang ?? 'python';

  const check = () => {
    setChecking(true);
    window.setTimeout(() => {
      setChecking(false);
      const attempt = tries + 1;
      setTries(attempt);
      if (passes(code, exercise)) {
        setResult({
          ok: true,
          title: revealed ? 'correct, from the solution' : 'correct',
          body: exercise.expected_output ?? 'Looks right.',
        });
        if (progress.completeExercise(key, !revealed)) {
          toast(revealed
            ? 'Recorded — no XP, the solution was open'
            : 'Exercise solved · +15 XP');
        }
      } else {
        setResult({
          ok: false,
          title: attempt > 1 ? 'expected output' : 'not quite',
          body: attempt > 1
            ? `${exercise.expected_output ?? ''}\n\nCompare your code with this, or open the hint below.`
            : 'That does not match yet. Check the instructions again, then try once more.',
        });
      }
    }, 420);
  };

  const reset = () => {
    setCode(exercise.starter_code ?? '');
    setResult(null);
  };

  return (
    <section className="exercise">
      <div className="exercise-head">
        <span className="tag">exercise</span>
        <h4>{exercise.title}</h4>
        {solved ? <Badge tone="done"><Icon name="check" /> solved</Badge> : null}
      </div>

      <div className="exercise-body">
        <p className="body">{exercise.description}</p>
        <p className="body" style={{ color: 'var(--ink)' }}>{exercise.instructions}</p>

        <div className="editor">
          <div className="editor-bar"><span>{lang}</span><span>your answer</span></div>
          <textarea
            spellCheck={false}
            aria-label={`Code editor for ${exercise.title}`}
            value={code}
            onChange={e => setCode(e.target.value)}
          />
        </div>

        <div className="actions">
          <Button size="sm" loading={checking} onClick={check}>Check answer</Button>
          <Button size="sm" variant="quiet" onClick={reset}>Reset</Button>
        </div>

        {result ? (
          <div className={`out${result.ok ? ' ok' : ''}`}>
            <div className="out-bar"><span>{result.title}</span></div>
            <pre>{result.body}</pre>
          </div>
        ) : null}

        {hints.length ? (
          <div className="hint-steps">
            {hints.slice(0, shownHints).map((h, i) => (
              <p key={i} className="small hint-step">
                <b>Hint {i + 1}{hints.length > 1 ? ` of ${hints.length}` : ''}.</b> {h}
              </p>
            ))}
            {shownHints < hints.length ? (
              <Button size="sm" variant="quiet" onClick={() => setShownHints(n => n + 1)}>
                {shownHints === 0 ? 'Show a hint' : 'Show the next hint'}
              </Button>
            ) : null}
          </div>
        ) : null}

        {exercise.solution ? (
          <details
            className="reveal-box"
            onToggle={event => { if ((event.target as HTMLDetailsElement).open) setRevealed(true); }}
          >
            <summary>
              <span className="caret"><Icon name="chevronR" /></span>
              Solution
              {solved ? null : <span className="reveal-cost">costs the XP</span>}
            </summary>
            <div className="rb">
              <CodeBlock code={exercise.solution} lang={lang} result={exercise.expected_output} />
              {exercise.explanation ? <p className="small solution-why">{exercise.explanation}</p> : null}
            </div>
          </details>
        ) : null}
      </div>
    </section>
  );
}
