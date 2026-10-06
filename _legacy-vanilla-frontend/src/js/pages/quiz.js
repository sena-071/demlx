/* quiz runner: one question at a time, explanation after each answer */
import { content, store, TRACKS, el, ico, $, param } from '../store.js';
import { toast } from '../app.js';
import { highlight } from '../blocks.js';

const { courses, quizzes } = await content.all();
const root = $('#quiz-root');

/* a track assessment is composed from that track's question bank */
function buildAssessment(trackKey) {
  const track = TRACKS.find(t => t.id === trackKey);
  if (!track) return null;
  const pool = Object.values(quizzes)
    .filter(q => q.stage === track.name)
    .flatMap(q => q.questions);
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

const assessmentKey = param('assessment');
const id = assessmentKey ? `assessment:${assessmentKey}` : (param('id') || Object.keys(quizzes)[0]);
const quiz = assessmentKey ? buildAssessment(assessmentKey) : quizzes[id];

const svg = (n, cls = 'ic') => `<i class="${n}${cls ? ' ' + cls : ''}" aria-hidden="true"></i>`;
const CHECK = svg('fa-solid fa-check');
const CROSS = svg('fa-solid fa-xmark');
const LETTERS = ['A', 'B', 'C', 'D', 'E', 'F'];

let step = 0;
const answers = new Array(quiz ? quiz.questions.length : 0).fill(null);

if (!quiz) {
  root.append(el('div', { class: 'empty' },
    el('span', { class: 'glyph', html: svg('fa-solid fa-circle-info') }),
    el('h3', { text: 'Quiz not found.' }),
    el('a', { class: 'btn btn-quiet btn-sm', href: 'quizzes.html' }, 'All quizzes'),
  ));
} else {
  document.title = `${quiz.title} · DELMX`;
  const here = $('.crumb .here');
  if (here) here.textContent = quiz.title;
  renderQuestion();
}

function header() {
  const course = quiz.course_id ? courses[quiz.course_id] : null;
  const pct = Math.round((step / quiz.questions.length) * 100);
  return el('div', {},
    el('div', { class: 'quiz-top' },
      el('div', {},
        el('p', { class: 'spec' }, el('span', { class: 'idx', text: quiz.isAssessment ? 'assessment' : 'quiz' }), ` ${course ? course.title : quiz.course_title}`),
        el('h1', { class: 'mt-s', style: 'font-size:clamp(22px,2.2vw,28px)', text: quiz.title }),
      ),
      el('div', { class: 'row', style: 'gap:14px' },
        el('span', { class: 'qcount', text: `${step + 1} / ${quiz.questions.length}` }),
        el('a', { class: 'btn btn-quiet btn-sm', href: 'quizzes.html' }, 'Leave'),
      ),
    ),
    el('div', { class: 'bar bar-lg', style: `--v:${pct / 100}` }, el('i')),
  );
}

function renderQuestion() {
  const q = quiz.questions[step];
  const chosen = answers[step];
  root.innerHTML = '';
  root.append(header());

  const card = el('div', { class: 'card question mt-l' });
  const text = el('div', { class: 'qtext' });
  // questions may embed a short code sample after a newline
  const [head, ...rest] = q.q.split('\n');
  text.textContent = head;
  card.append(text);
  if (rest.length) {
    const pre = el('pre', { class: 'code', style: 'margin-top:14px;padding:14px 16px;font:400 13.2px/1.7 var(--mono);overflow-x:auto' });
    pre.innerHTML = highlight(rest.join('\n'), 'python');
    card.append(pre);
  }

  const options = el('div', { class: 'options' });
  q.choices.forEach((choice, i) => {
    const btn = el('button', {
      class: 'option', type: 'button',
      'aria-pressed': String(chosen === i),
    }, el('span', { class: 'key', text: LETTERS[i] }), el('span', { text: choice }));

    if (chosen !== null) {
      btn.disabled = true;
      if (i === q.correct) btn.classList.add('correct');
      else if (i === chosen) btn.classList.add('wrong');
    } else {
      btn.addEventListener('click', () => { answers[step] = i; renderQuestion(); });
    }
    options.append(btn);
  });
  card.append(options);

  if (chosen !== null) {
    const right = chosen === q.correct;
    card.append(el('div', { class: 'explain' },
      el('b', { text: right ? 'correct' : 'not quite' }),
      el('span', { text: q.explanation }),
    ));
  }

  root.append(card);

  const foot = el('div', { class: 'quiz-foot' },
    step > 0
      ? el('button', { class: 'btn btn-quiet', type: 'button', onclick: () => { step--; renderQuestion(); } }, 'Back')
      : el('span'),
    chosen !== null
      ? el('button', { class: 'btn btn-primary', type: 'button', onclick: next },
          step === quiz.questions.length - 1 ? 'See result' : 'Next question',
          ico(svg('fa-solid fa-arrow-right-long')))
      : el('span', { class: 'spec', text: 'pick an answer to continue' }),
  );
  root.append(foot);
  // keep the card in view without yanking the page while the visitor reads
  if (root.getBoundingClientRect().top < -40) root.scrollIntoView({ block: 'start' });
}

function next() {
  if (step === quiz.questions.length - 1) renderResult();
  else { step++; renderQuestion(); }
}

function renderResult() {
  const total = quiz.questions.length;
  const score = answers.reduce((n, a, i) => n + (a === quiz.questions[i].correct ? 1 : 0), 0);
  const pct = Math.round((score / total) * 100);
  const passed = pct >= 60;
  const best = store.saveQuiz(quiz.id, score, total);
  toast(passed ? `Quiz passed · ${pct}%` : `Scored ${pct}% · try again when ready`);

  const c = 2 * Math.PI * 46;
  const ring = el('div', { class: 'ring', style: `--c:${c.toFixed(1)};--v:${pct / 100}` });
  ring.innerHTML = `<svg width="116" height="116" viewBox="0 0 116 116"><circle class="track" cx="58" cy="58" r="46"/><circle class="fill" cx="58" cy="58" r="46"/></svg>
    <span class="val" style="font-size:22px">${pct}%<small>${score}/${total}</small></span>`;

  root.innerHTML = '';
  root.append(el('div', { class: 'card result' },
    ring,
    el('h1', { style: 'font-size:clamp(22px,2.4vw,30px)', text: passed ? 'Passed.' : 'Not this time.' }),
    el('p', { class: 'lead', style: 'text-align:center', text: passed
      ? 'That is the module understood. Keep the streak going with the next lesson.'
      : 'Read the explanations below, then take it again. Repeats are free.' }),
    el('div', { class: 'row', style: 'gap:12px;flex-wrap:wrap;justify-content:center' },
      el('button', { class: 'btn btn-primary', type: 'button', onclick: () => { step = 0; answers.fill(null); renderQuestion(); } },
        quiz.isAssessment ? 'Retake assessment' : 'Retake quiz'),
      quiz.isAssessment
        ? el('a', { class: 'btn btn-ghost', href: 'assessments.html' }, 'Back to assessments')
        : el('a', { class: 'btn btn-ghost', href: `course.html?id=${quiz.course_id}` }, 'Back to course'),
    ),
    best.pct !== pct ? el('p', { class: 'spec', text: `best score kept: ${best.pct}%` }) : null,
  ));

  const review = el('section', { class: 'card card-pad mt-l' },
    el('h3', { text: 'Review' }),
    el('p', { class: 'small muted mt-s', text: 'Every question, with the right answer and why.' }),
  );
  quiz.questions.forEach((q, i) => {
    const ok = answers[i] === q.correct;
    review.append(el('div', { class: `review-row ${ok ? 'ok' : 'no'}` },
      el('span', { class: 'mark', html: ok ? CHECK : CROSS }),
      el('div', {},
        el('b', { style: 'font:500 15px/1.5 var(--sans);color:var(--ink);white-space:pre-wrap', text: q.q.split('\n')[0] }),
        el('p', { class: 'small mt-s', style: 'color:var(--ink-2)' },
          el('span', { style: 'color:var(--red-ink)', text: `${LETTERS[q.correct]}. ${q.choices[q.correct]}` }),
          ' — ', q.explanation),
      ),
    ));
  });
  root.append(review);
  root.scrollIntoView({ block: 'start' });
}

/* keyboard: 1-4 to answer, arrows to move */
document.addEventListener('keydown', e => {
  if (!quiz || document.activeElement?.tagName === 'INPUT') return;
  const q = quiz.questions[step];
  if (!q) return;
  const n = parseInt(e.key, 10);
  if (n >= 1 && n <= q.choices.length && answers[step] === null) {
    answers[step] = n - 1; renderQuestion();
  } else if (e.key === 'ArrowRight' && answers[step] !== null) next();
  else if (e.key === 'ArrowLeft' && step > 0) { step--; renderQuestion(); }
});
