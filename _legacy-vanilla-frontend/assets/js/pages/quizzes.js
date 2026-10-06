/* quizzes: grouped by course, with best scores */
import { content, store, el, $, $$ } from '../store.js';
import { observeReveals } from '../app.js';

const { courses, quizzes } = await content.all();
const groups = $('#quiz-groups');
const empty = $('#quiz-empty');
const count = $('#quiz-count');
let filter = 'all';

const svg = (n, cls = 'ic') => `<i class="${n}${cls ? ' ' + cls : ''}" aria-hidden="true"></i>`;

function render() {
  const all = Object.values(quizzes);
  const list = all.filter(q => {
    const r = store.quizResult(q.id);
    return filter === 'all' || (filter === 'done' ? Boolean(r) : !r);
  });
  count.textContent = `${list.length} of ${all.length} quizzes`;
  groups.innerHTML = '';
  empty.hidden = list.length > 0;
  groups.hidden = list.length === 0;

  const byCourse = new Map();
  list.forEach(q => {
    if (!byCourse.has(q.course_id)) byCourse.set(q.course_id, []);
    byCourse.get(q.course_id).push(q);
  });

  byCourse.forEach((items, courseId) => {
    const course = courses[courseId];
    const section = el('section', { class: 'reveal', style: 'margin-bottom:38px' },
      el('div', { class: 'row-between', style: 'margin-bottom:14px' },
        el('div', { class: 'row', style: 'gap:12px' },
          el('h2', { style: 'font-size:20px', text: course ? course.title : items[0].course_title }),
          el('span', { class: 'badge', text: items[0].stage }),
        ),
        course ? el('a', { class: 'btn btn-link', href: `course.html?id=${course.id}` }, 'Open course') : null,
      ),
      el('div', { class: 'speclist' }, ...items.map(q => {
        const r = store.quizResult(q.id);
        return el('a', { class: 'specrow', href: `quiz.html?id=${q.id}` },
          el('span', { class: 'n', html: svg('fa-solid fa-circle-question') }),
          el('span', {},
            el('b', { style: 'font:600 15.5px/1.4 var(--sans);color:var(--ink)', text: q.title }),
            el('span', { class: 'spec mt-s', style: 'display:flex', text: `${q.questions.length} questions · ${q.duration_minutes} min · ${q.difficulty.toLowerCase()}` }),
          ),
          el('span', { class: 'row', style: 'gap:14px' },
            r ? el('span', { class: 'badge badge-red', text: `best ${r.pct}%` }) : el('span', { class: 'spec', text: 'not taken' }),
            el('span', { class: 'go', html: svg('fa-solid fa-chevron-right') }),
          ),
        );
      })),
    );
    groups.append(section);
  });

  observeReveals(groups);
}

$$('#quiz-filter [role="tab"]').forEach(btn => btn.addEventListener('click', () => {
  $$('#quiz-filter [role="tab"]').forEach(b => b.setAttribute('aria-selected', String(b === btn)));
  filter = btn.dataset.filter;
  render();
}));

render();
document.addEventListener('delmx:state', render);
