/* account: who you are, and the details you sign in with */
import { content, store, session, el, $, initials } from '../store.js';
import { toast } from '../app.js';

const { courses, curricula } = await content.all();

function paintAvatar(node, me) {
  if (!node) return;
  node.innerHTML = '';
  if (me.avatar) node.append(el('img', { src: me.avatar, alt: '' }));
  else node.textContent = initials(me.name);
}

function render() {
  const me = store.get();
  const who = session.get();
  const tier = store.tier();
  const started = Object.values(courses).filter(c => store.courseProgress(c.id, curricula[c.id]).started).length;

  paintAvatar($('#set-avatar'), me);
  $('#photo-clear').hidden = !me.avatar;
  $('#set-name').value = me.name;
  $('#set-bio').value = me.bio || '';
  $('#bio-count').textContent = String((me.bio || '').length);

  $('#acc-email').textContent = who?.email || 'not set in this preview';

  /* verification comes from the server; nothing can be verified before it exists */
  const verified = Boolean(who?.verified);
  const badge = $('#acc-verified');
  badge.textContent = verified ? 'Verified' : 'Not verified';
  badge.className = `badge ${verified ? 'badge-done' : 'badge-red'}`;
  $('#acc-verified-note').textContent = verified
    ? 'This address has been confirmed.'
    : 'Confirm your address to secure the account and receive certificates.';
  $('#resend-verify').hidden = verified;

  $('#acc-joined').textContent = new Date(me.joined).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
  $('#acc-tier').textContent = tier.current.name;
  $('#acc-xp').textContent = `${me.xp} XP`;
  $('#acc-courses').textContent = `${started} of ${Object.keys(courses).length}`;
}

/* ---------- profile photo ---------- */
$('#photo-pick').addEventListener('click', () => $('#photo-input').click());
$('#photo-clear').addEventListener('click', () => {
  store.saveProfile({ avatar: '' });
  toast('Photo removed');
});
$('#photo-input').addEventListener('change', e => {
  const file = e.target.files?.[0];
  e.target.value = '';
  if (!file) return;
  if (!/^image\/(png|jpeg|webp)$/.test(file.type)) { toast('Use a PNG, JPG or WebP image', 'info'); return; }
  if (file.size > 5 * 1024 * 1024) { toast('That image is larger than 5 MB', 'info'); return; }
  const reader = new FileReader();
  reader.onload = () => {
    const img = new Image();
    img.onload = () => {
      const side = 256;
      const canvas = document.createElement('canvas');
      canvas.width = side; canvas.height = side;
      const ctx = canvas.getContext('2d');
      const scale = Math.max(side / img.width, side / img.height);
      const w = img.width * scale, h = img.height * scale;
      ctx.drawImage(img, (side - w) / 2, (side - h) / 2, w, h);
      store.saveProfile({ avatar: canvas.toDataURL('image/jpeg', 0.86) });
      toast('Photo updated');
    };
    img.onerror = () => toast('That image could not be read', 'info');
    img.src = reader.result;
  };
  reader.onerror = () => toast('That image could not be read', 'info');
  reader.readAsDataURL(file);
});

/* ---------- username and bio ---------- */
$('#set-bio').addEventListener('input', e => { $('#bio-count').textContent = String(e.target.value.length); });

$('#pf-form').addEventListener('submit', e => {
  e.preventDefault();
  const name = $('#set-name').value.trim();
  const bio = $('#set-bio').value.trim();
  const err = $('#name-err');
  if (name.length < 2) {
    err.hidden = false;
    $('#set-name').setAttribute('aria-invalid', 'true');
    $('#set-name').focus();
    return;
  }
  err.hidden = true;
  $('#set-name').removeAttribute('aria-invalid');
  const btn = e.target.querySelector('button[type="submit"]');
  btn.classList.add('is-loading');
  setTimeout(() => {
    btn.classList.remove('is-loading');
    store.saveProfile({ name, bio });
    toast('Account updated');
  }, 380);
});

/* ---------- the parts that need the server ---------- */
$('#change-email').addEventListener('click', () => toast('Changing the email address arrives with the backend phase', 'info'));
$('#resend-verify').addEventListener('click', () => toast('Verification emails are sent once the backend is connected', 'info'));
$('#reset-password').addEventListener('click', () => toast('Password reset arrives with the backend phase', 'info'));

render();
document.addEventListener('delmx:state', render);
