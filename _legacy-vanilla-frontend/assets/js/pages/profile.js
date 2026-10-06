/* my space: progress, achievements and certificates */
import { content, store, TRACKS, trackId, el, $, initials } from '../store.js';
import { toast, observeReveals } from '../app.js';
/* the Account and Settings panels live on this page; their behaviour stays in its own module */
import './account.js';
import './settings.js';

const { courses, curricula, lessons: allLessons, quizzes: allQuizzes } = await content.all();
const svg = (n, cls = 'ic') => `<i class="${n}${cls ? ' ' + cls : ''}" aria-hidden="true"></i>`;
const CHECK = svg('fa-solid fa-check');
const LOCK = svg('fa-solid fa-lock');
const ARROW = svg('fa-solid fa-arrow-right-long');

function ring(pct, size = 128, label = 'complete') {
  const r = size / 2 - 10;
  const c = 2 * Math.PI * r;
  const n = el('div', { class: 'ring', style: `--c:${c.toFixed(1)};--v:${pct / 100}` });
  n.innerHTML = `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">
    <circle class="track" cx="${size / 2}" cy="${size / 2}" r="${r}"/>
    <circle class="fill" cx="${size / 2}" cy="${size / 2}" r="${r}"/></svg>
    <span class="val">${pct}%<small>${label}</small></span>`;
  return n;
}

function stat(value, label) {
  return el('div', { class: 'mini-stat' },
    el('span', { class: 'v', text: String(value) }),
    el('span', { class: 'k', text: label }),
  );
}

/* the next unfinished item, so Progress always offers a way back in */
function resumeCard() {
  const list = Object.values(courses);
  const started = list.find(c => {
    const p = store.courseProgress(c.id, curricula[c.id]);
    return p.started && !p.complete;
  });
  const course = started || list.find(c => !store.courseProgress(c.id, curricula[c.id]).complete);
  if (!course) {
    return el('div', { class: 'card card-pad resume' },
      el('div', { class: 'resume-copy' },
        el('p', { class: 'spec', text: 'finished' }),
        el('h3', { class: 'mt-s', text: 'Every course is complete.' }),
        el('p', { class: 'small muted mt-s', text: 'Sit an assessment to prove the whole track.' }),
      ),
      el('a', { class: 'btn btn-quiet', href: 'assessments.html' }, 'Open assessments'),
    );
  }
  const item = store.nextItem(curricula[course.id]);
  if (!item) return el('div');
  const href = item.type === 'quiz' ? `quiz.html?id=${item.id}` : `lesson.html?id=${item.id}`;
  return el('div', { class: 'card card-pad resume' },
    el('div', { class: 'resume-copy' },
      el('p', { class: 'spec', text: started ? 'pick up where you stopped' : 'your first step' }),
      el('h3', { class: 'mt-s', text: item.title }),
      el('p', { class: 'small muted mt-s', text: `${course.title} · ${item.type === 'quiz' ? 'quiz' : 'lesson'}` }),
    ),
    el('a', { class: 'btn btn-primary', href }, item.type === 'quiz' ? 'Take the quiz' : 'Continue', el('span', { html: ARROW })),
  );
}

/* the last handful of finished items, straight from the saved progress */
function recentActivity() {
  const me = store.get();
  const rows = [
    ...Object.entries(me.lessons).map(([id, at]) => ({
      at, kind: 'lesson', title: allLessons[id]?.title || 'Lesson', href: `lesson.html?id=${id}`,
    })),
    ...Object.entries(me.quizzes).map(([id, q]) => ({
      at: q.at, kind: 'quiz', title: allQuizzes[id]?.title || 'Track assessment',
      meta: `${q.pct}%`, href: id.startsWith('assessment:') ? 'assessments.html' : `quiz.html?id=${id}`,
    })),
  ].filter(r => r.at).sort((a, b) => new Date(b.at) - new Date(a.at)).slice(0, 6);

  const card = el('div', { class: 'card' },
    el('div', { class: 'panel-head' }, el('h3', { text: 'Recent activity' })),
  );
  if (!rows.length) {
    card.append(el('p', { class: 'panel-empty', text: 'Lessons and quizzes you finish are listed here, newest first.' }));
    return card;
  }
  rows.forEach(r => card.append(el('a', { class: 'act', href: r.href },
    el('span', { class: 'act-dot', 'aria-hidden': 'true' }),
    el('span', { class: 'act-body' },
      el('b', { text: r.title }),
      el('span', { class: 'spec', text: r.kind }),
    ),
    r.meta ? el('span', { class: 'badge', text: r.meta }) : null,
    el('span', { class: 'spec act-when', text: new Date(r.at).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }) }),
  )));
  return card;
}

/* the avatar is either an uploaded photo or the initials */
function paintAvatar(node, me) {
  if (!node) return;
  node.innerHTML = '';
  if (me.avatar) node.append(el('img', { src: me.avatar, alt: '' }));
  else node.textContent = initials(me.name);
}

function render() {
  const me = store.get();
  const totals = store.totals(courses, curricula);
  const tier = store.tier();

  /* ---------------- header ---------------- */
  $('#pf-name').textContent = me.name;
  paintAvatar($('#pf-avatar'), me);
  $('#pf-tier').textContent = tier.current.name;
  $('#pf-joined').textContent = `joined ${new Date(me.joined).toLocaleDateString('en-GB', { month: 'long', year: 'numeric' })}`;
  const bioLine = $('#pf-bio');
  bioLine.textContent = me.bio || '';
  bioLine.hidden = !me.bio;

  /* ---------------- progress ---------------- */
  const progress = $('#panel-progress');
  progress.innerHTML = '';

  const byTrack = TRACKS.map(t => {
    const list = Object.values(courses).filter(c => trackId(c.stage) === t.id);
    let total = 0, done = 0, complete = 0;
    list.forEach(c => {
      const p = store.courseProgress(c.id, curricula[c.id]);
      total += p.total; done += p.done; if (p.complete) complete++;
    });
    return { ...t, total, done, complete, courses: list.length, pct: total ? Math.round((done / total) * 100) : 0 };
  });

  progress.append(el('div', { class: 'card card-pad prog-hero' },
    ring(totals.pct),
    el('div', { class: 'prog-hero-body' },
      el('h3', { text: 'Overall progress' }),
      el('p', { class: 'small muted mt-s', text: `${totals.done} of ${totals.lessons} items across all ${Object.keys(courses).length} courses.` }),
      el('div', { class: 'mini-stats mt-l' },
        stat(me.xp, 'xp'),
        stat(Object.keys(me.lessons).length, 'lessons'),
        stat(Object.keys(me.quizzes).length, 'quizzes'),
        stat(`${me.streak}d`, 'streak'),
      ),
      el('div', { class: 'prog-tier mt-l' },
        el('div', { class: 'row-between' },
          el('span', { class: 'badge badge-red', text: tier.current.name }),
          el('span', { class: 'spec', text: tier.next ? `${tier.toNext} XP to ${tier.next.name}` : 'top tier reached' }),
        ),
        el('div', { class: 'bar mt-s', style: `--v:${tier.next ? Math.min(1, (me.xp - tier.current.min) / (tier.next.min - tier.current.min)) : 1}` }, el('i')),
      ),
    ),
  ));

  const tracksCard = el('div', { class: 'card card-pad' },
    el('h3', { text: 'Tracks' }),
    el('div', { class: 'track-bars mt-m' }, ...byTrack.map(t => el('a', { class: 'track-bar', href: 'path.html' },
      el('div', { class: 'row-between' },
        el('b', { text: t.name }),
        el('span', { class: 'spec', text: `${t.done}/${t.total}` }),
      ),
      el('div', { class: 'bar mt-s', style: `--v:${t.pct / 100}` }, el('i')),
      el('p', { class: 'spec mt-s', text: `${t.complete} of ${t.courses} courses complete` }),
    ))),
  );
  progress.append(el('div', { class: 'prog-row mt-l' }, resumeCard(), tracksCard));

  const courseList = el('div', { class: 'card mt-l' },
    el('div', { class: 'panel-head' },
      el('h3', { text: 'Courses in progress' }),
      el('a', { class: 'btn btn-link', href: 'courses.html' }, 'Browse all'),
    ),
  );
  const underway = Object.values(courses).filter(c => store.courseProgress(c.id, curricula[c.id]).done > 0);
  if (!underway.length) {
    courseList.append(el('p', { class: 'panel-empty' },
      'Open any lesson and the course shows up here with its progress. ',
      el('a', { class: 'btn btn-link', href: 'lesson.html?id=l1' }, 'Start the first lesson'),
    ));
  } else {
    underway.forEach(c => {
      const p = store.courseProgress(c.id, curricula[c.id]);
      courseList.append(el('a', { class: 'item', href: `course.html?id=${c.id}`, style: 'padding:16px 20px' },
        el('span', { class: 'state', html: p.complete ? CHECK : '' }),
        el('span', { style: 'flex:1' },
          el('b', { style: 'font:500 15px/1.4 var(--sans);color:var(--ink)', text: c.title }),
          el('span', { class: 'bar mt-s', style: `--v:${p.pct / 100};max-width:260px;display:block` }, el('i')),
        ),
        el('span', { class: 'kind', text: `${p.done}/${p.total}` }),
      ));
    });
  }
  progress.append(el('div', { class: 'prog-row mt-l' }, courseList, recentActivity()));

  /* ---------------- achievements ---------------- */
  const ach = $('#panel-achievements');
  ach.innerHTML = '';
  ach.append(el('div', { class: 'grid g-3' }, ...tier.tiers.map(t => {
    const unlocked = me.xp >= t.min;
    return el('div', { class: `achv ${unlocked ? 'unlocked' : 'locked'}` },
      el('span', { class: 'glyph', html: unlocked ? CHECK : LOCK }),
      el('div', {},
        el('b', { style: 'font:600 15px/1.3 var(--sans);color:var(--ink)', text: t.name }),
        el('p', { class: 'spec mt-s', text: `${t.min} XP` }),
      ),
    );
  })));

  /* ---------------- certificates ---------------- */
  const cert = $('#panel-certificates');
  cert.innerHTML = '';
  const completed = Object.values(courses).filter(c => store.courseProgress(c.id, curricula[c.id]).complete);
  if (!completed.length) {
    cert.append(el('div', { class: 'empty' },
      el('span', { class: 'glyph', html: svg('fa-solid fa-award') }),
      el('h3', { text: 'No certificates yet.' }),
      el('p', { text: 'Finish every lesson and quiz in a course and its certificate appears here.' }),
      el('a', { class: 'btn btn-primary', href: 'path.html' }, 'See the path', el('span', { html: ARROW })),
    ));
  } else {
    cert.append(el('div', { class: 'grid g-2' }, ...completed.map(c => el('div', { class: 'cert' },
      el('p', { class: 'spec' }, el('span', { class: 'idx', text: 'certificate' })),
      el('h3', { class: 'mt-s', text: c.title }),
      el('p', { class: 'small muted mt-s', text: `${me.name} · ${new Date().toLocaleDateString('en-GB')}` }),
      el('button', { class: 'btn btn-quiet btn-sm mt-l', type: 'button', onclick: () => toast('Certificate export arrives with the backend phase', 'info') }, 'Download'),
    ))));
  }

  observeReveals(progress);
}

render();
document.addEventListener('delmx:state', render);
