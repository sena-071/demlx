/* auth screens: validation, states, and a simulated submit for this phase */
import { store, session, el, $, $$ } from '../store.js';
import { toast } from '../app.js';
/* show or hide a password while typing */
$$('.pw-eye').forEach(eye => {
  const field = $(`#${eye.getAttribute('aria-controls')}`);
  if (!field) return;
  eye.addEventListener('click', () => {
    const shown = field.type === 'text';
    field.type = shown ? 'password' : 'text';
    eye.setAttribute('aria-pressed', String(!shown));
    eye.setAttribute('aria-label', shown ? 'Show password' : 'Hide password');
    field.focus({ preventScroll: true });
    const end = field.value.length;
    try { field.setSelectionRange(end, end); } catch (_) {}
  });
});

/* the password rule shown under the confirmation field */
const PW_RULE = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,32}$/;

const form = $('#login-form') || $('#register-form');
if (form) {
  const isRegister = form.id === 'register-form';
  const submit = $('#submit');
  const alertBox = $('#form-alert');
  const email = $('#email');
  const password = $('#password');
  const confirm = $('#password2');
  const name = $('#name');
  const terms = $('#terms');

  const setErr = (input, errId, bad) => {
    const node = $(`#${errId}`);
    if (node) node.hidden = !bad;
    if (input) {
      if (bad) input.setAttribute('aria-invalid', 'true');
      else input.removeAttribute('aria-invalid');
    }
    return !bad;
  };

  const pwBad = v => (isRegister ? !PW_RULE.test(v) : v.length < 8);

  /* Check a field when the visitor leaves it, but only once they have typed
     something. Passing through an empty field is not a mistake yet, so it is
     never marked red before the form is sent.                              */
  const onLeave = (input, errId, bad) => input?.addEventListener('blur', () => {
    if (!input.value.trim()) { setErr(input, errId, false); return; }
    setErr(input, errId, bad(input.value));
  });
  const onFix = (input, errId, bad) => input?.addEventListener('input', () => {
    if (input.hasAttribute('aria-invalid') && !bad(input.value)) setErr(input, errId, false);
  });

  const emailBad = v => !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v.trim());
  const nameBad = v => v.trim().length < 2;
  const confirmBad = v => v !== password.value;
  onLeave(email, 'email-err', emailBad);      onFix(email, 'email-err', emailBad);
  onLeave(password, 'pw-err', pwBad);         onFix(password, 'pw-err', pwBad);
  onLeave(confirm, 'pw2-err', confirmBad);    onFix(confirm, 'pw2-err', confirmBad);
  onLeave(name, 'name-err', nameBad);         onFix(name, 'name-err', nameBad);

  form.addEventListener('submit', e => {
    e.preventDefault();
    alertBox.hidden = true;

    const okEmail = setErr(email, 'email-err', !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.value.trim()));
    const okPw = setErr(password, 'pw-err', pwBad(password.value));
    const okPw2 = isRegister ? setErr(confirm, 'pw2-err', confirm.value !== password.value) : true;
    const okName = isRegister ? setErr(name, 'name-err', name.value.trim().length < 2) : true;
    const okTerms = isRegister ? setErr(null, 'terms-err', !terms.checked) : true;

    if (!(okEmail && okPw && okPw2 && okName && okTerms)) {
      alertBox.hidden = false;
      $('#alert-text').textContent = 'Check the highlighted fields and try again.';
      form.querySelector('[aria-invalid="true"]')?.focus();
      return;
    }

    submit.classList.add('is-loading');
    submit.disabled = true;
    setTimeout(() => {
      submit.classList.remove('is-loading');
      submit.disabled = false;
      const next = new URLSearchParams(location.search).get('next');
      const safeNext = next && /^[\w.-]+\.html(\?[^#]*)?$/.test(next) && !/^(login|register)\.html/.test(next)
        ? next : 'path.html';
      if (isRegister) {
        const who = name.value.trim();
        store.saveProfile({ name: who, handle: who.toLowerCase().replace(/[^a-z0-9]+/g, '') });
        session.signIn({ email: email.value.trim(), name: who });
        toast('Account created in this preview');
      } else {
        session.signIn({ email: email.value.trim() });
        toast('Signed in for this preview');
      }
      setTimeout(() => { location.href = safeNext; }, 700);
    }, 900);
  });

  $('#google')?.addEventListener('click', () => toast('Google sign-in is wired up in the backend phase', 'info'));
  $('#forgot')?.addEventListener('click', e => { e.preventDefault(); toast('Password reset arrives with the backend phase', 'info'); });
}
