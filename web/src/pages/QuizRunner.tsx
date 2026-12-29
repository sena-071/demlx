import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useParams } from 'react-router-dom';
import { Button, LinkButton } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { EmptyState } from '@/components/ui/EmptyState';
import { ErrorState } from '@/components/ui/ErrorState';
import { Icon } from '@/components/ui/Icon';
import { PageLoading } from '@/components/ui/Skeleton';
import { ProgressBar, ProgressRing } from '@/components/ui/Progress';
import { useToast } from '@/app/ToastProvider';
import { useContent } from '@/hooks/useContent';
import { usePageTitle } from '@/hooks/usePageTitle';
import { progress } from '@/services/progress';
import { highlight } from '@/lib/highlight';
import { ASSESSED_TRACKS } from '@/data/tracks';
import type { ContentLibrary, Quiz, QuizResult } from '@/types';

const LETTERS = ['A', 'B', 'C', 'D', 'E', 'F'];
const PASS_MARK = 60;

/** A track assessment is composed from that track's whole question bank. */
function buildAssessment(library: ContentLibrary, trackKey: string): Quiz | null {
  const track = ASSESSED_TRACKS.find(t => t.id === trackKey);
  if (!track) return null;
  const pool = Object.values(library.quizzes)
    .filter(q => q.stage === track.name)
    .flatMap(q => q.questions);
  if (!pool.length) return null;

  // deterministic spread across the pool, so the set is stable between visits
  const take = Math.min(12, pool.length);
  const stride = Math.max(1, Math.floor(pool.length / take));
  const questions = Array.from({ length: take }, (_, i) => pool[(i * stride) % pool.length]);

  return {
    id: `assessment:${track.id}`,
    title: `${track.name} assessment`,
    course_id: null,
    course_title: track.name,
    stage: track.name,
    difficulty: 'Mixed',
    duration_minutes: Math.round(take * 1.2),
    questions,
    isAssessment: true,
  };
}

/**
 * The quiz runner: one question at a time, the explanation straight after
 * the answer, and a review of everything at the end.
 */
export default function QuizRunner({ mode = 'quiz' }: { mode?: 'quiz' | 'assessment' }) {
  const params = useParams();
  const { library, loading, error } = useContent();
  const toast = useToast();
  const rootRef = useRef<HTMLDivElement>(null);

  const [step, setStep] = useState(0);
  const [answers, setAnswers] = useState<Array<number | null>>([]);
  const [finished, setFinished] = useState(false);
  const [best, setBest] = useState<QuizResult | null>(null);

  const quiz = useMemo<Quiz | null>(() => {
    if (!library) return null;
    if (mode === 'assessment') return buildAssessment(library, params.trackId ?? '');
    return library.quizzes[params.quizId ?? ''] ?? null;
  }, [library, mode, params.quizId, params.trackId]);

  usePageTitle(quiz?.title ?? 'Quiz');

  useEffect(() => {
    if (!quiz) return;
    setAnswers(new Array(quiz.questions.length).fill(null));
    setStep(0);
    setFinished(false);
    setBest(null);
  }, [quiz]);

  const finish = useCallback(() => {
    if (!quiz) return;
    const total = quiz.questions.length;
    const score = answers.reduce<number>((n, a, i) => n + (a === quiz.questions[i].correct ? 1 : 0), 0);
    const pct = Math.round((score / total) * 100);
    setBest(progress.saveQuiz(quiz.id, score, total));
    setFinished(true);
    toast(pct >= PASS_MARK ? `Quiz passed · ${pct}%` : `Scored ${pct}% · try again when ready`);
    rootRef.current?.scrollIntoView({ block: 'start' });
  }, [answers, quiz, toast]);

  const answer = useCallback((choice: number) => {
    setAnswers(current => {
      if (current[step] !== null) return current;
      const next = [...current];
      next[step] = choice;
      return next;
    });
  }, [step]);

  const advance = useCallback(() => {
    if (!quiz) return;
    if (step === quiz.questions.length - 1) finish();
    else setStep(s => s + 1);
  }, [finish, quiz, step]);

  /* keyboard: 1-4 answers, arrows move */
  useEffect(() => {
    if (!quiz || finished) return;
    const onKey = (e: KeyboardEvent) => {
      if ((document.activeElement as HTMLElement | null)?.tagName === 'INPUT') return;
      const question = quiz.questions[step];
      if (!question) return;
      const n = parseInt(e.key, 10);
      if (n >= 1 && n <= question.choices.length && answers[step] === null) answer(n - 1);
      else if (e.key === 'ArrowRight' && answers[step] !== null) advance();
      else if (e.key === 'ArrowLeft' && step > 0) setStep(s => s - 1);
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [advance, answer, answers, finished, quiz, step]);

  if (loading) return <PageLoading />;
  if (error || !library) return <ErrorState error={error ?? new Error('No content')} />;

  if (!quiz) {
    return (
      <div className="wrap" style={{ paddingTop: 34 }}>
        <EmptyState
          icon="info"
          title="Quiz not found."
          action={<LinkButton to="/quizzes" variant="quiet" size="sm">All quizzes</LinkButton>}
        />
      </div>
    );
  }

  const total = quiz.questions.length;
  const course = quiz.course_id ? library.courses[quiz.course_id] : null;

  /* ---------- result ---------- */
  if (finished) {
    const score = answers.reduce<number>((n, a, i) => n + (a === quiz.questions[i].correct ? 1 : 0), 0);
    const pct = Math.round((score / total) * 100);
    const passed = pct >= PASS_MARK;

    return (
      <div className="wrap" style={{ paddingTop: 34, paddingBottom: 64 }}>
        <div className="quiz-shell" ref={rootRef}>
          <div className="card result">
            <ProgressRing pct={pct} size={116} label={`${score}/${total}`} valueStyle={{ fontSize: 22 }} />
            <h1 style={{ fontSize: 'clamp(22px,2.4vw,30px)' }}>{passed ? 'Passed.' : 'Not this time.'}</h1>
            <p className="lead" style={{ textAlign: 'center' }}>
              {passed
                ? 'That is the module understood. Keep the streak going with the next lesson.'
                : 'Read the explanations below, then take it again. Repeats are free.'}
            </p>
            <div className="row" style={{ gap: 12, flexWrap: 'wrap', justifyContent: 'center' }}>
              <Button onClick={() => { setAnswers(new Array(total).fill(null)); setStep(0); setFinished(false); }}>
                {quiz.isAssessment ? 'Retake assessment' : 'Retake quiz'}
              </Button>
              {quiz.isAssessment ? (
                <LinkButton to="/assessments" variant="ghost">Back to assessments</LinkButton>
              ) : (
                <LinkButton to={`/courses/${quiz.course_id}`} variant="ghost">Back to course</LinkButton>
              )}
            </div>
            {best && best.pct !== pct ? <p className="spec">best score kept: {best.pct}%</p> : null}
          </div>

          <Card className="mt-l">
            <h3>Review</h3>
            <p className="small muted mt-s">Every question, with the right answer and why.</p>
            {quiz.questions.map((question, i) => {
              const ok = answers[i] === question.correct;
              return (
                <div className={`review-row ${ok ? 'ok' : 'no'}`} key={i}>
                  <span className="mark"><Icon name={ok ? 'check' : 'close'} /></span>
                  <div>
                    <b style={{ font: '500 15px/1.5 var(--sans)', color: 'var(--ink)', whiteSpace: 'pre-wrap' }}>
                      {question.q.split('\n')[0]}
                    </b>
                    <p className="small mt-s" style={{ color: 'var(--ink-2)' }}>
                      <span style={{ color: 'var(--red-ink)' }}>
                        {LETTERS[question.correct]}. {question.choices[question.correct]}
                      </span>
                      {' — '}{question.explanation}
                    </p>
                  </div>
                </div>
              );
            })}
          </Card>
        </div>
      </div>
    );
  }

  /* ---------- one question ---------- */
  const question = quiz.questions[step];
  const chosen = answers[step] ?? null;
  const [head, ...rest] = question.q.split('\n');
  /* older questions embed their snippet after a newline inside `q`;
     newer ones carry it in `code`, which is the shape the brief asks for */
  const snippet = question.code ?? (rest.length ? rest.join('\n') : '');
  const snippetLang = question.lang ?? 'python';

  return (
    <div className="wrap" style={{ paddingTop: 34, paddingBottom: 64 }}>
      <div className="quiz-shell" ref={rootRef}>
        <div>
          <div className="quiz-top">
            <div>
              <p className="spec">
                <span className="idx">{quiz.isAssessment ? 'assessment' : 'quiz'}</span>
                {` ${course ? course.title : quiz.course_title}`}
              </p>
              <h1 className="mt-s" style={{ fontSize: 'clamp(22px,2.2vw,28px)' }}>{quiz.title}</h1>
            </div>
            <div className="row" style={{ gap: 14 }}>
              <span className="qcount">{step + 1} / {total}</span>
              <LinkButton to="/quizzes" variant="quiet" size="sm">Leave</LinkButton>
            </div>
          </div>
          <ProgressBar value={step / total} large />
        </div>

        <div className="card question mt-l">
          <div className="qtext">{head}</div>
          {snippet ? (
            <pre
              className="code"
              style={{ marginTop: 14, padding: '14px 16px', font: '400 13.2px/1.7 var(--mono)', overflowX: 'auto' }}
              dangerouslySetInnerHTML={{ __html: highlight(snippet, snippetLang) }}
            />
          ) : null}

          <div className="options">
            {question.choices.map((choice, i) => {
              /* once answered: the right one is always revealed, the learner's
                 wrong pick is marked, and the rest simply fade */
              const state = chosen === null
                ? ''
                : i === question.correct ? ' correct'
                : i === chosen ? ' wrong'
                : ' spent';
              return (
                <button
                  key={i}
                  className={`option${state}`}
                  type="button"
                  aria-pressed={chosen === i}
                  disabled={chosen !== null}
                  onClick={() => answer(i)}
                >
                  <span className="key">{LETTERS[i]}</span>
                  <span>{choice}</span>
                  {chosen !== null && i === question.correct ? (
                    <span className="opt-mark" aria-label="correct answer"><Icon name="ok" /></span>
                  ) : null}
                  {chosen !== null && i === chosen && i !== question.correct ? (
                    <span className="opt-mark" aria-label="your answer, incorrect"><Icon name="close" /></span>
                  ) : null}
                </button>
              );
            })}
          </div>

          {chosen !== null ? (
            <div className={`explain${chosen === question.correct ? ' is-correct' : ''}`}>
              <b>
                <Icon name={chosen === question.correct ? 'ok' : 'alert'} />
                {chosen === question.correct ? 'correct' : 'not quite'}
              </b>
              <span>{question.explanation}</span>
            </div>
          ) : null}
        </div>

        <div className="quiz-foot">
          {step > 0 ? (
            <Button variant="quiet" onClick={() => setStep(s => s - 1)}>Back</Button>
          ) : <span />}
          {chosen !== null ? (
            <Button onClick={advance}>
              {step === total - 1 ? 'See result' : 'Next question'} <Icon name="arrow" className="arr" />
            </Button>
          ) : (
            <span className="spec">pick an answer to continue</span>
          )}
        </div>
      </div>
    </div>
  );
}
