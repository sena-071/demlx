/* lesson: contents, blocks, exercises, completion */
import { content, store, el, ico, $, $$, param } from '../store.js';
import { renderBlocks, codeBlock } from '../blocks.js';
import { toast } from '../app.js';

const { courses, curricula, lessons } = await content.all();
const id = param('id') || 'l1';
const lesson = lessons[id];
const root = $('#lesson-root');

const svg = (n, cls = 'ic') => `<i class="${n}${cls ? ' ' + cls : ''}" aria-hidden="true"></i>`;
const CHECK = svg('fa-solid fa-check');

if (!lesson) {
  root.innerHTML = '';
  root.append(el('div', { class: 'empty', style: 'grid-column:1/-1;margin-top:40px' },
    el('span', { class: 'glyph', html: svg('fa-solid fa-circle-info') }),
    el('h3', { text: 'Lesson not found.' }),
    el('p', { text: 'Pick a course and continue from where you left off.' }),
    el('a', { class: 'btn btn-quiet btn-sm', href: 'courses.html' }, 'Browse courses'),
  ));
} else {
  build();
}

function flatten(curriculum) {
  return curriculum.flatMap(m => m.lessons.map(i => ({ ...i, module: m.id, moduleTitle: m.title })));
}

function build() {
  const course = courses[lesson.course];
  const curriculum = curricula[lesson.course] || [];
  const flat = flatten(curriculum);
  const index = flat.findIndex(i => i.id === id);
  const prev = flat[index - 1];
  const next = flat[index + 1];

  document.title = `${lesson.title} · DELMX`;
  const crumbHere = $('.crumb .here');
  if (crumbHere) {
    crumbHere.textContent = lesson.title;
    crumbHere.insertAdjacentHTML('beforebegin',
      `<a href="course.html?id=${course.id}">${course.title}</a><span aria-hidden="true">/</span>`);
  }

  root.innerHTML = '';

  /* ---------- table of contents ---------- */
  const toc = el('aside', { class: 'lesson-toc' });
  toc.append(el('a', { class: 'spec', href: `course.html?id=${course.id}`, style: 'display:flex;margin-bottom:16px' },
    ico(svg('fa-solid fa-chevron-left')), ` ${course.title}`));
  curriculum.forEach((module, mi) => {
    const grp = el('div', { class: 'grp' }, el('b', { text: `${String(mi + 1).padStart(2, '0')} · ${module.title}` }));
    module.lessons.forEach(item => {
      const isQuiz = item.type === 'quiz';
      const done = isQuiz ? store.quizResult(item.id) : store.lessonDone(item.id);
      grp.append(el('a', {
        class: `toc-link${done ? ' done' : ''}`,
        href: isQuiz ? `quiz.html?id=${item.id}` : `lesson.html?id=${item.id}`,
        'aria-current': item.id === id ? 'page' : null,
      }, el('span', { class: 'dot' }), el('span', { text: item.title })));
    });
    toc.append(grp);
  });

  /* ---------- article ---------- */
  const main = el('article', { class: 'lesson-main' });
  const moduleTitle = flat[index]?.moduleTitle || '';
  const done = store.lessonDone(id);

  main.append(el('header', { class: 'lesson-head' },
    el('p', { class: 'spec' }, el('span', { class: 'idx', text: String(index + 1).padStart(2, '0') }), ` ${moduleTitle}`),
    el('h1', { class: 'mt-s', text: lesson.title }),
    el('div', { class: 'spec-row mt-m' },
      el('span', { class: 'spec', text: `${lesson.blocks.length} blocks` }),
      el('span', { class: 'spec-sep' }),
      el('span', { class: 'spec', text: `${lesson.blocks.filter(b => b.type === 'exercise').length} exercises` }),
      done ? el('span', { class: 'badge badge-done', html: `${CHECK} completed` }) : null,
    ),
  ));

  const body = el('div', { class: 'lesson-body' });
  body.append(renderBlocks(lesson.blocks, { onExercise: exerciseBlock }));
  main.append(body);

  /* completion + navigation */
  const markBtn = el('button', { class: `btn ${done ? 'btn-quiet' : 'btn-primary'}`, type: 'button', 'data-complete': true },
    done ? 'Completed' : 'Mark lesson complete', done ? ico(CHECK) : '');
  markBtn.addEventListener('click', () => {
    if (store.lessonDone(id)) {
      store.uncompleteLesson(id);
      toast('Marked as not complete');
    } else {
      store.completeLesson(id, lesson.course);
      toast(`Lesson complete · +10 XP`);
    }
    build();
    window.scrollTo({ top: main.offsetTop + main.offsetHeight - 400, behavior: 'smooth' });
  });

  main.append(el('div', { class: 'row mt-xl', style: 'gap:12px;flex-wrap:wrap' },
    markBtn,
    next ? el('a', { class: 'btn btn-ghost', href: next.type === 'quiz' ? `quiz.html?id=${next.id}` : `lesson.html?id=${next.id}` },
      'Next', ico(svg('fa-solid fa-arrow-right-long'))) : null,
  ));

  main.append(el('nav', { class: 'lesson-nav', 'aria-label': 'Lesson navigation' },
    prev ? el('a', { href: prev.type === 'quiz' ? `quiz.html?id=${prev.id}` : `lesson.html?id=${prev.id}` },
      el('span', { class: 'dir', text: '← previous' }), el('span', { class: 'ttl', text: prev.title })) : el('span'),
    next ? el('a', { class: 'next', href: next.type === 'quiz' ? `quiz.html?id=${next.id}` : `lesson.html?id=${next.id}` },
      el('span', { class: 'dir', text: 'next →' }), el('span', { class: 'ttl', text: next.title })) : null,
  ));

  root.append(toc, main);
}

/* ---------- exercise ---------- */
function normalise(code) {
  return code.replace(/#[^\n]*/g, '').replace(/\s+/g, ' ').replace(/['"]/g, '"').trim().toLowerCase();
}

function exerciseBlock(ex) {
  const key = `${id}:${ex.id}`;
  const solved = store.exerciseDone(key);
  const wrap = el('section', { class: 'exercise' });

  const head = el('div', { class: 'exercise-head' },
    el('span', { class: 'tag', text: 'exercise' }),
    el('h4', { text: ex.title }),
    solved ? el('span', { class: 'badge badge-done', html: `${CHECK} solved` }) : null,
  );

  const editor = el('div', { class: 'editor' });
  editor.append(el('div', { class: 'editor-bar' }, el('span', { text: 'python' }), el('span', { text: 'your answer' })));
  const ta = el('textarea', { spellcheck: 'false', 'aria-label': `Code editor for ${ex.title}` });
  ta.value = ex.starter_code || '';
  editor.append(ta);

  const output = el('div', { class: 'out', hidden: true },
    el('div', { class: 'out-bar' }, el('span', { text: 'output' })),
    el('pre', {}));

  const actions = el('div', { class: 'actions' });
  const checkBtn = el('button', { class: 'btn btn-primary btn-sm', type: 'button' }, 'Check answer');
  const resetBtn = el('button', { class: 'btn btn-quiet btn-sm', type: 'button' }, 'Reset');
  let tries = 0;

  checkBtn.addEventListener('click', () => {
    checkBtn.classList.add('is-loading');
    setTimeout(() => {
      checkBtn.classList.remove('is-loading');
      tries++;
      const answer = ta.value.trim();
      const looksRight = answer && normalise(answer).includes(normalise(ex.solution || '').slice(0, 24));
      output.hidden = false;
      const pre = $('pre', output);
      if (looksRight) {
        output.classList.add('ok');
        $('.out-bar span', output).textContent = 'matched the expected output';
        pre.textContent = ex.expected_output || 'Looks right.';
        if (store.completeExercise(key)) toast('Exercise solved · +15 XP');
        head.querySelector('.badge') || head.append(el('span', { class: 'badge badge-done', html: `${CHECK} solved` }));
      } else {
        output.classList.remove('ok');
        $('.out-bar span', output).textContent = tries > 1 ? 'expected output' : 'not quite';
        pre.textContent = tries > 1
          ? `${ex.expected_output || ''}\n\nCompare your code with this, or open the hint below.`
          : 'That does not match yet. Check the instructions again, then try once more.';
      }
    }, 420);
  });

  resetBtn.addEventListener('click', () => { ta.value = ex.starter_code || ''; output.hidden = true; ta.focus(); });
  actions.append(checkBtn, resetBtn);

  const body = el('div', { class: 'exercise-body' },
    el('p', { class: 'body', text: ex.description }),
    el('p', { class: 'body', style: 'color:var(--ink)', text: ex.instructions }),
    editor,
    actions,
    output,
  );

  if (ex.hint) {
    body.append(el('details', { class: 'reveal-box' },
      el('summary', {}, el('span', { class: 'caret', html: svg('fa-solid fa-chevron-right') }), 'Hint'),
      el('div', { class: 'rb' }, el('p', { class: 'small', text: ex.hint }))));
  }
  if (ex.solution) {
    const sol = el('details', { class: 'reveal-box' },
      el('summary', {}, el('span', { class: 'caret', html: svg('fa-solid fa-chevron-right') }), 'Solution'));
    const rb = el('div', { class: 'rb' });
    rb.append(codeBlock(ex.solution, 'python'));
    if (ex.expected_output) rb.append(el('p', { class: 'spec', style: 'margin-top:10px', text: `expected output: ${ex.expected_output}` }));
    sol.append(rb);
    body.append(sol);
  }

  wrap.append(head, body);
  return wrap;
}

document.addEventListener('delmx:state', () => {});
