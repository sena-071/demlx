/* settings: appearance, notifications, privacy and data */
import { store, session, prefs, $, $$ } from '../store.js';
import { toast } from '../app.js';

/* every switch maps to one stored preference */
const SWITCHES = [
  ['#set-compact', 'compactText'],
  ['#set-n-releases', 'notifyReleases'],
  ['#set-n-events', 'notifyEvents'],
  ['#set-n-digest', 'notifyDigest'],
  ['#set-p-board', 'showOnBoard'],
  ['#set-p-bio', 'showBio'],
];

function paint() {
  const p = prefs.get();
  SWITCHES.forEach(([sel, key]) => { const node = $(sel); if (node) node.checked = Boolean(p[key]); });
  $('#set-theme').checked = document.documentElement.dataset.theme === 'light';
  $('#set-motion').textContent = matchMedia('(prefers-reduced-motion: reduce)').matches ? 'on' : 'off';
  document.body.classList.toggle('compact-text', Boolean(p.compactText));
}

SWITCHES.forEach(([sel, key]) => {
  const node = $(sel);
  if (!node) return;
  node.addEventListener('change', () => {
    prefs.set({ [key]: node.checked });
    if (key === 'compactText') document.body.classList.toggle('compact-text', node.checked);
    toast('Setting saved');
  });
});

$('#set-theme').addEventListener('change', e => {
  $('#theme-btn').click();
  e.target.checked = document.documentElement.dataset.theme === 'light';
});

/* ---------- data ---------- */
$('#export-data').addEventListener('click', () => {
  const payload = {
    exported: new Date().toISOString(),
    account: session.get(),
    profile: store.get(),
    preferences: prefs.get(),
  };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'delmx-account.json';
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  toast('Export downloaded');
});

const modal = $('#del-modal');
$('#delete-account').addEventListener('click', () => modal.showModal());
$$('[data-close]', modal).forEach(b => b.addEventListener('click', () => modal.close()));
$('#del-confirm').addEventListener('click', () => {
  store.reset();
  prefs.clear();
  session.signOut();
  modal.close();
  toast('Account deleted');
  setTimeout(() => { location.href = 'index.html'; }, 600);
});

paint();
document.addEventListener('delmx:theme', paint);
