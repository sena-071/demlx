/* course detail: curriculum, progress, continue */
import { content, store, el, ico, $, $$, param } from '../store.js';
import { toast, observeReveals, initTabs } from '../app.js';

const { courses, curricula, quizzes } = await content.all();
const id = param('id') || Object.keys(courses)[0];
const course = courses[id];
const root = $('#course-root');

const svg = (n, cls = 'ic') => `<i class="${n}${cls ? ' ' + cls : ''}" aria-hidden="true"></i>`;
const CHECK = svg('fa-solid fa-check');
const CHEVRON = svg('fa-solid fa-chevron-down');

if (!course) {
  root.innerHTML = '';
  root.append(el('div', { class: 'empty', style: 'margin-top:60px' },
    el('span', { class: 'glyph', html: svg('fa-solid fa-circle-info') }),
    el('h3', { text: 'That course does not exist.' }),
    el('p', { text: 'It may have been renamed. The library has every published course.' }),
    el('a', { class: 'btn btn-quiet btn-sm', href: 'courses.html' }, 'Back to courses'),
  ));
} else {
  document.title = `${course.title} · DELMX`;
  const crumb = $('.crumb .here');
  if (crumb) crumb.textContent = course.title;
  render();
}

function ring(pct) {
  const c = 2 * Math.PI * 34;
  const n = el('div', { class: 'ring', style: `--c:${c.toFixed(1)};--v:${pct / 100}` });
  n.innerHTML = `<svg width="86" height="86" viewBox="0 0 86 86"><circle class="track" cx="43" cy="43" r="34"/><circle class="fill" cx="43" cy="43" r="34"/></svg>
    <span class="val">${pct}%<small>done</small></span>`;
  return n;
}

function render() {
  const curriculum = curricula[id] || [];
  const p = store.courseProgress(id, curriculum);
  const next = store.nextItem(curriculum);

  root.innerHTML = '';

  /* header */
  const head = el('header', { class: 'page-head' },
    el('div', { class: 'course-hero' },
      el('div', {},
        el('p', { class: 'spec' }, el('span', { class: 'idx', text: course.stage === 'Machine Learning' ? 'track 02' : 'track 01' }), ` ${course.stage.toLowerCase()}`),
        el('h1', { class: 'mt-s', text: course.title }),
        el('p', { class: 'lead mt-m', text: course.description }),
        el('div', { class: 'spec-row mt-l' },
          el('span', { class: 'level', 'data-level': course.difficulty }, el('i'), el('i'), el('i'), el('span', { style: 'margin-left:6px', text: course.difficulty })),
          el('span', { class: 'spec-sep' }),
          el('span', { class: 'spec', text: `${course.module_count} modules` }),
          el('span', { class: 'spec-sep' }),
          el('span', { class: 'spec', text: `${p.lessons} lessons` }),
          el('span', { class: 'spec-sep' }),
          el('span', { class: 'spec', text: `${p.quizzes} quizzes` }),
        ),
        el('div', { class: 'row mt-l', style: 'gap:12px;flex-wrap:wrap' },
          next
            ? el('a', { class: 'btn btn-primary', href: next.type === 'quiz' ? `quiz.html?id=${next.id}` : `lesson.html?id=${next.id}` },
                p.done ? 'Continue' : 'Start course', ico(svg('fa-solid fa-arrow-right-long')))
            : el('a', { class: 'btn btn-quiet', href: 'courses.html' }, 'Course complete', ico(CHECK)),
          !store.isEnrolled(id)
            ? el('button', { class: 'btn btn-ghost', type: 'button', onclick: e => { store.enroll(id); toast(`${course.title} added to your path`); e.target.closest('button')?.remove(); } }, 'Save to my path')
            : el('span', { class: 'badge badge-red', text: 'on your path' }),
        ),
      ),
      el('div', { class: 'stack', style: 'align-items:center;gap:12px' },
        ring(p.pct),
        el('span', { class: 'spec', text: `${p.done}/${p.total} items` }),
      ),
    ),
  );
  root.append(head);

  /* layout */
  const layout = el('div', { class: 'course-layout' });

  /* curriculum */
  const main = el('div', {});
  main.append(el('div', { class: 'row-between', style: 'margin-bottom:16px' },
    el('h2', { text: 'Curriculum' }),
    el('span', { class: 'spec', text: `${p.done} of ${p.total} complete` }),
  ));

  curriculum.forEach((module, mi) => {
    const items = module.lessons;
    const doneCount = items.filter(i => i.type === 'quiz' ? store.quizResult(i.id) : store.lessonDone(i.id)).length;
    const openByDefault = next ? module.id === next.module : mi === 0;
    const panelId = `mod-${module.id}`;

    const head = el('button', { class: 'module-head', type: 'button', 'aria-expanded': String(openByDefault), 'aria-controls': panelId },
      el('span', { class: 'n', text: String(mi + 1).padStart(2, '0') }),
      el('h3', { text: module.title }),
      el('span', { class: 'spec', text: `${doneCount}/${items.length}` }),
      el('span', { class: 'caret', html: CHEVRON }),
    );
    const body = el('div', { class: 'module-body', id: panelId });
    if (!openByDefault) body.hidden = true;

    items.forEach(item => {
      const isQuiz = item.type === 'quiz';
      const done = isQuiz ? store.quizResult(item.id) : store.lessonDone(item.id);
      const current = next && next.id === item.id;
      const row = el('a', {
        class: `item${done ? ' done' : ''}${current ? ' current' : ''}`,
        href: isQuiz ? `quiz.html?id=${item.id}` : `lesson.html?id=${item.id}`,
      },
        el('span', { class: 'state', html: done ? CHECK : '' }),
        el('span', { text: item.title }),
        el('span', { class: 'kind', text: isQuiz ? (done ? `quiz · ${done.pct}%` : 'quiz') : 'lesson' }),
      );
      body.append(row);
    });

    head.addEventListener('click', () => {
      const open = head.getAttribute('aria-expanded') === 'true';
      head.setAttribute('aria-expanded', String(!open));
      body.hidden = open;
    });

    main.append(el('div', { class: 'module' }, head, body));
  });

  /* aside */
  const aside = el('div', {});
  aside.append(el('div', { class: 'card card-pad aside-card' },
    el('h3', { text: "What you'll be able to do" }),
    el('ul', { class: 'checklist mt-m' }, ...(course.learn || []).map(t =>
      el('li', {}, el('span', { class: 'ic', html: CHECK }), el('span', { text: t })))),
  ));
  aside.append(el('div', { class: 'card card-pad aside-card' },
    el('h3', { text: 'Skills' }),
    el('div', { class: 'row mt-m', style: 'flex-wrap:wrap;gap:8px' },
      ...(course.skills || []).map(s => el('span', { class: 'chip chip-plain', text: s }))),
    el('h3', { class: 'mt-l', text: 'Tools' }),
    el('div', { class: 'row mt-m', style: 'flex-wrap:wrap;gap:8px' },
      ...(course.tools || []).map(s => el('span', { class: 'chip chip-plain', text: s }))),
  ));

  const courseQuizzes = Object.values(quizzes).filter(q => q.course_id === id);
  if (courseQuizzes.length) {
    aside.append(el('div', { class: 'card card-pad aside-card' },
      el('h3', { text: 'Quizzes in this course' }),
      el('div', { class: 'mt-m' }, ...courseQuizzes.map(q => {
        const r = store.quizResult(q.id);
        return el('a', { class: 'link-row', href: `quiz.html?id=${q.id}`, style: 'padding:11px 0' },
          el('span', {}, el('span', { class: 'ttl', text: q.title }),
            el('span', { class: 'src', style: 'display:block;margin-top:4px', text: `${q.questions.length} questions · ${q.duration_minutes} min` })),
          r ? el('span', { class: 'badge badge-red', text: `${r.pct}%` }) : el('span', { class: 'spec', text: 'start' }),
        );
      })),
    ));
  }

  layout.append(main, aside);
  root.append(layout);
  observeReveals(root);
  initTabs(root);
}

document.addEventListener('delmx:state', () => { if (course) render(); });
