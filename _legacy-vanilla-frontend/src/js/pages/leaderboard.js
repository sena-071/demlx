/* ============================================================
   Leaderboard — top three on the podium, the rest in the table.

   The standings are server data. When the backend lands, replace the
   body of loadBoard() with the call and nothing else has to change:

     GET /api/leaderboard
     -> [{ id, username, level, xp, joined, avatar }]   // joined: ISO date

   Until then the only genuine record is the signed-in learner's own
   profile, so that is all this page shows. Nothing here is invented.
   ============================================================ */
import { store, el, $, initials } from '../store.js';

const podium = $('#lb-podium');
const body = $('#lb-table tbody');
const table = $('#lb-table');
const note = $('#lb-note');

async function loadBoard() {
  // const res = await fetch('/api/leaderboard');
  // return res.ok ? await res.json() : [];
  const me = store.get();
  return [{
    id: 'me',
    username: me.name,
    level: store.tier().current.name,
    xp: me.xp,
    joined: me.joined,
    avatar: me.avatar,
    you: true,
  }];
}

const joinedLabel = iso => {
  if (!iso) return '—';
  const d = new Date(iso);
  return Number.isNaN(d.valueOf()) ? '—' : d.toLocaleDateString('en-GB', { month: 'short', year: 'numeric' });
};

function face(entry, cls = 'avatar') {
  const node = el('span', { class: cls, 'aria-hidden': 'true' });
  if (entry.avatar) node.append(el('img', { src: entry.avatar, alt: '' }));
  else node.textContent = initials(entry.username || '?');
  return node;
}

function podiumCard(entry, place) {
  return el('article', { class: `pod pod-${place}${entry.you ? ' you' : ''}` },
    el('span', { class: 'place', text: `0${place}` }),
    face(entry, 'avatar pod-face'),
    el('b', { class: 'pod-name', text: entry.you ? `${entry.username} (you)` : entry.username }),
    el('span', { class: 'badge pod-level', text: entry.level || '—' }),
    el('span', { class: 'pod-xp', text: String(entry.xp ?? 0) }),
    el('span', { class: 'spec', text: 'xp' }),
    el('span', { class: 'pod-joined', text: `joined ${joinedLabel(entry.joined)}` }),
  );
}

function emptySlot(place) {
  return el('article', { class: `pod pod-${place} pod-open` },
    el('span', { class: 'place', text: `0${place}` }),
    el('span', { class: 'avatar pod-face pod-ghost', 'aria-hidden': 'true' }),
    el('b', { class: 'pod-name', text: 'Open' }),
    el('span', { class: 'spec', text: 'waiting for a learner' }),
  );
}

function row(entry, rank) {
  return el('tr', { class: entry.you ? 'you' : '' },
    el('td', { class: 'rank', text: String(rank).padStart(2, '0') }),
    el('td', {}, el('span', { class: 'person' },
      face(entry),
      el('b', { style: 'font:600 14.5px/1.3 var(--sans);color:var(--ink)', text: entry.you ? `${entry.username} (you)` : entry.username }),
    )),
    el('td', {}, el('span', { class: 'badge', text: entry.level || '—' })),
    el('td', { class: 'num', text: String(entry.xp ?? 0) }),
    el('td', { class: 'spec', text: joinedLabel(entry.joined) }),
  );
}

function paint(rows) {
  const ranked = [...rows].sort((a, b) => (b.xp ?? 0) - (a.xp ?? 0));

  podium.innerHTML = '';
  for (let i = 0; i < 3; i++) {
    podium.append(ranked[i] ? podiumCard(ranked[i], i + 1) : emptySlot(i + 1));
  }

  const rest = ranked.slice(3);
  body.innerHTML = '';
  rest.forEach((entry, i) => body.append(row(entry, i + 4)));
  table.hidden = rest.length === 0;
  note.hidden = rest.length !== 0;
  note.textContent = ranked.length
    ? 'The rest of the board fills in as more learners earn experience.'
    : 'No learners on the board yet.';
}

async function render() {
  paint(await loadBoard());
}

render();
document.addEventListener('delmx:state', render);
