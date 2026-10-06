/* assessments: one per track, unlocked by progress */
import { content, store, TRACKS, el, ico, $ } from '../store.js';
import { observeReveals } from '../app.js';

const { courses, curricula, quizzes } = await content.all();
const list = $('#assessment-list');
const svg = (n, cls = 'ic') => `<i class="${n}${cls ? ' ' + cls : ''}" aria-hidden="true"></i>`;
const LOCK = svg('fa-solid fa-lock');
const ARROW = svg('fa-solid fa-arrow-right-long');

function meta(value, label) {
  return el('div', { class: 'assess-cell' },
    el('span', { class: 'v', text: String(value) }),
    el('span', { class: 'k', text: label }),
  );
}

function render() {
  list.innerHTML = '';

  TRACKS.forEach(track => {
    const trackCourses = Object.values(courses).filter(c => c.stage === track.name);
    const pool = Object.values(quizzes)
      .filter(q => q.stage === track.name)
      .reduce((n, q) => n + q.questions.length, 0);

    let done = 0, total = 0;
    trackCourses.forEach(c => {
      const p = store.courseProgress(c.id, curricula[c.id]);
      done += p.done; total += p.total;
    });

    const pct = total ? Math.round((done / total) * 100) : 0;
    const ready = pct >= 25;
    const result = store.quizResult(`assessment:${track.id}`);
    const questions = Math.min(12, pool);
    const minutes = Math.round(questions * 1.2);

    const status = result
      ? el('span', { class: 'badge badge-red', text: `best ${result.pct}%` })
      : ready
        ? el('span', { class: 'badge', text: 'ready' })
        : el('span', { class: 'badge', html: `${LOCK} locked` });

    list.append(el('article', { class: `assess-card reveal${ready ? ' is-ready' : ''}` },
      el('div', { class: 'assess-top' },
        el('div', { style: 'min-width:0' },
          el('p', { class: 'spec', text: 'track assessment' }),
          el('h2', { class: 'mt-s', text: track.name }),
        ),
        status,
      ),

      el('p', { class: 'assess-blurb', text: track.blurb }),

      el('div', { class: 'assess-meta' },
        meta(questions, 'questions'),
        meta(`${minutes}m`, 'to finish'),
        meta(trackCourses.length, 'courses covered'),
      ),

      el('div', { class: 'assess-progress' },
        el('div', { class: 'row-between' },
          el('span', { class: 'spec', text: ready ? 'track progress' : 'unlocks at 25%' }),
          el('span', { class: 'spec', text: `${pct}%` }),
        ),
        el('div', { class: 'bar mt-s', style: `--v:${pct / 100}` }, el('i')),
      ),

      el('div', { class: 'assess-actions' },
        ready
          ? el('a', { class: 'btn btn-primary', href: `quiz.html?assessment=${track.id}` },
              result ? 'Retake assessment' : 'Start assessment', ico(ARROW))
          : el('button', { class: 'btn btn-quiet', type: 'button', disabled: true }, ico(LOCK), 'Locked'),
        el('a', { class: 'btn btn-ghost', href: 'path.html' }, 'Review the track'),
      ),
    ));
  });

  observeReveals(list.parentElement);
}

render();
document.addEventListener('delmx:state', render);
