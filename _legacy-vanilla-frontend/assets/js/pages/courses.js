/* courses: filterable library */
import { content, store, el, $, $$ } from '../store.js';
import { observeReveals } from '../app.js';

const { courses, curricula } = await content.all();
const grid = $('#course-grid');
const empty = $('#course-empty');
const count = $('#course-count');
const search = $('#course-search');
const level = $('#course-level');
let track = 'all';

const GLYPH = {
  'python-foundations': 'fa-brands fa-python',
  'sql-fundamentals': 'fa-solid fa-database',
  'data-cleaning-pandas': 'fa-solid fa-broom',
  'data-pipelines': 'fa-solid fa-diagram-project',
  'statistics-for-ml': 'fa-solid fa-chart-column',
  'core-ml-algorithms': 'fa-solid fa-share-nodes',
  'training-first-model': 'fa-solid fa-brain',
};
const arrow = '<i class="fa-solid fa-chevron-right ic" aria-hidden="true"></i>';

function card(c) {
  const p = store.courseProgress(c.id, curricula[c.id]);
  return el('a', { class: 'card card-link course-card', href: `course.html?id=${c.id}` },
    el('div', { class: 'top' },
      el('span', { class: 'glyph', html: `<i class="${GLYPH[c.id] || 'fa-solid fa-layer-group'} ic" aria-hidden="true"></i>` }),
      el('span', { class: 'level', 'data-level': c.difficulty }, el('i'), el('i'), el('i')),
    ),
    el('h3', { text: c.title }),
    el('p', { text: c.description }),
    p.done
      ? el('div', {}, el('div', { class: 'spec', style: 'margin-bottom:8px' }, `${p.done}/${p.total} done`),
          el('div', { class: 'bar', style: `--v:${p.pct / 100}` }, el('i')))
      : null,
    el('div', { class: 'foot' },
      el('span', { class: 'spec', text: `${c.stage === 'Machine Learning' ? 'ML' : 'data eng.'} · ${c.lesson_count} lessons` }),
      el('span', { class: 'go', html: arrow }),
    ),
  );
}

function render() {
  const q = (search.value || '').trim().toLowerCase();
  const lvl = level.value;
  const list = Object.values(courses).filter(c => {
    if (track !== 'all' && c.stage !== track) return false;
    if (lvl !== 'all' && c.difficulty !== lvl) return false;
    if (!q) return true;
    const hay = [c.title, c.description, ...(c.skills || []), ...(c.tools || [])].join(' ').toLowerCase();
    return hay.includes(q);
  });

  grid.innerHTML = '';
  list.forEach(c => grid.append(card(c)));
  grid.classList.add('reveal');
  empty.hidden = list.length > 0;
  grid.hidden = list.length === 0;
  count.textContent = `${list.length} of ${Object.keys(courses).length} courses`;
  observeReveals(grid.parentElement);
  grid.classList.add('in');
}

$$('#course-track [role="tab"]').forEach(btn => btn.addEventListener('click', () => {
  $$('#course-track [role="tab"]').forEach(b => b.setAttribute('aria-selected', String(b === btn)));
  track = btn.dataset.track;
  render();
}));
search.addEventListener('input', render);
level.addEventListener('change', render);
$('#clear-filters').addEventListener('click', () => {
  search.value = ''; level.value = 'all'; track = 'all';
  $$('#course-track [role="tab"]').forEach((b, i) => b.setAttribute('aria-selected', String(i === 0)));
  render();
});

render();
document.addEventListener('delmx:state', render);
