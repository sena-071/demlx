/* path: the spine, stage by stage */
import { content, store, TRACKS, el, $, $$ } from '../store.js';
import { observeReveals } from '../app.js';

const { courses, curricula } = await content.all();
const body = $('#path-body');
const summary = $('#path-summary');
let filter = 'all';

const arrow = '<i class="fa-solid fa-chevron-right ic" aria-hidden="true"></i>';
const check = '<i class="fa-solid fa-check" aria-hidden="true"></i>';

function courseRow(course, index) {
  const p = store.courseProgress(course.id, curricula[course.id]);
  const state = p.complete ? 'done' : p.started ? 'current' : '';
  const row = el('a', { class: 'specrow reveal-item', href: `course.html?id=${course.id}` },
    el('span', { class: 'n', text: String(index + 1).padStart(2, '0') }),
    el('span', { style: 'min-width:0' },
      el('span', { class: 'row', style: 'gap:10px;flex-wrap:wrap' },
        el('b', { style: 'font:600 16px/1.35 var(--sans);color:var(--ink)', text: course.title }),
        p.complete ? el('span', { class: 'badge badge-done', html: `${check} complete` }) : null,
        p.started && !p.complete ? el('span', { class: 'badge badge-red', text: 'in progress' }) : null,
      ),
      el('span', { class: 'spec mt-s', style: 'display:flex;flex-wrap:wrap;gap:8px',
        text: `${course.module_count} modules · ${p.lessons} lessons · ${p.quizzes} quizzes · ${course.difficulty.toLowerCase()}` }),
      p.done ? el('span', { class: 'bar mt-s', style: `--v:${p.pct / 100};max-width:220px` }, el('i')) : null,
    ),
    el('span', { class: 'row', style: 'gap:14px' },
      el('span', { class: 'spec', text: p.done ? `${p.pct}%` : 'start' }),
      el('span', { class: 'go', html: arrow }),
    ),
  );
  if (state) row.dataset.state = state;
  return row;
}

function render() {
  const tracks = TRACKS.filter(t => filter === 'all' || t.name === filter);
  body.innerHTML = '';

  let totalDone = 0, totalItems = 0;
  Object.keys(courses).forEach(id => {
    const p = store.courseProgress(id, curricula[id]);
    totalDone += p.done; totalItems += p.total;
  });
  summary.textContent = `${totalDone} of ${totalItems} items complete`;

  tracks.forEach((track, ti) => {
    const list = Object.values(courses).filter(c => c.stage === track.name);
    const doneCourses = list.filter(c => store.courseProgress(c.id, curricula[c.id]).complete).length;
    const pct = list.length ? doneCourses / list.length : 0;

    const block = el('section', { class: 'stage-block reveal' },
      el('div', { class: 'stage-head' },
        el('span', { class: 'n', text: `track 0${TRACKS.indexOf(track) + 1}` }),
        el('h2', { text: track.name }),
        el('span', { class: 'spec', style: 'margin-left:auto', text: `${doneCourses}/${list.length} courses` }),
      ),
      el('p', { class: 'lead mt-s', text: track.blurb }),
      el('div', { class: 'spine mt-l' },
        el('div', { class: 'spine-fill', style: `--v:${pct}` }),
        el('div', { class: 'speclist' }, ...list.map((c, i) => courseRow(c, i))),
      ),
      el('div', { class: 'card card-pad mt-l row-between' },
        el('div', {},
          el('b', { style: 'font:600 15px/1.4 var(--sans);color:var(--ink)', text: `${track.name} assessment` }),
          el('p', { class: 'small muted mt-s', text: 'Finish the track, then sit the assessment to confirm what stuck.' }),
        ),
        el('a', { class: 'btn btn-quiet btn-sm', href: 'assessments.html' }, 'View assessment'),
      ),
    );
    body.append(block);

    // nodes on the spine, aligned to each row
    const spine = $('.spine', block);
    requestAnimationFrame(() => {
      $$('.specrow', spine).forEach(row => {
        const node = el('span', { class: `spine-node${row.dataset.state === 'done' ? ' done' : ''}` });
        node.style.top = `${row.offsetTop + row.offsetHeight / 2 - 5}px`;
        spine.append(node);
      });
    });
  });

  observeReveals(body);
}

$$('#track-seg [role="tab"]').forEach(btn => btn.addEventListener('click', () => {
  $$('#track-seg [role="tab"]').forEach(b => b.setAttribute('aria-selected', String(b === btn)));
  filter = btn.dataset.track;
  render();
}));

render();
document.addEventListener('delmx:state', render);
