/* home: hero canvas, live counts, lesson-flow reveal, contact form */
import { content, el, $, $$ } from '../store.js';
import { mountDescent } from '../descent.js';
import { toast, observeReveals } from '../app.js';

mountDescent($('#descent'), { x: 0.84, spreadK: 0.17 });

/* light the lesson-flow nodes as the section arrives */
const flow = $('#flow');
if (flow) {
  const steps = $$('.flow-step', flow);
  new IntersectionObserver((entries, obs) => {
    entries.forEach(e => {
      if (!e.isIntersecting) return;
      steps.forEach((s, i) => setTimeout(() => s.classList.add('lit'), i * 160));
      obs.disconnect();
    });
  }, { threshold: 0.4 }).observe(flow);
}

/* counts straight from the library, so the numbers are never stale */
const { courses, lessons, quizzes } = await content.all();
const counts = {
  courses: Object.keys(courses).length,
  lessons: Object.keys(lessons).length,
  exercises: Object.values(lessons).reduce((n, l) => n + l.blocks.filter(b => b.type === 'exercise').length, 0),
  questions: Object.values(quizzes).reduce((n, q) => n + q.questions.length, 0),
};
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
$$('[data-stat]').forEach(node => {
  const target = counts[node.dataset.stat];
  if (target == null) return;
  if (reduced) { node.textContent = target; return; }
  node.textContent = '0';
  const run = () => {
    const t0 = performance.now(), dur = 900;
    const tick = now => {
      const p = Math.min(1, (now - t0) / dur);
      node.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  };
  new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { run(); o.disconnect(); } }, { threshold: 0.6 }).observe(node);
});

/* ---------- the route rail: fills as the section scrolls past ---------- */
const rail = $('#route-rail');
if (rail) {
  const steps = $$('.route-step', rail);
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (!('IntersectionObserver' in window) || reduce) {
    steps.forEach(s => s.classList.add('in'));
    rail.style.setProperty('--fill', '1');
  } else {
    const spy = new IntersectionObserver(entries => {
      entries.forEach(en => { if (en.isIntersecting) en.target.classList.add('in'); });
    }, { rootMargin: '-12% 0px -18% 0px' });
    steps.forEach(s => spy.observe(s));

    let ticking = false;
    const paint = () => {
      const r = rail.getBoundingClientRect();
      const p = (window.innerHeight * 0.62 - r.top) / Math.max(1, r.height);
      rail.style.setProperty('--fill', Math.max(0, Math.min(1, p)).toFixed(3));
      ticking = false;
    };
    addEventListener('scroll', () => {
      if (!ticking) { ticking = true; requestAnimationFrame(paint); }
    }, { passive: true });
    addEventListener('resize', paint, { passive: true });
    paint();
  }
}

/* ---------- contact form ---------- */
const form = $('#contact-form');
if (form) {
  const alertBox = $('#contact-alert');
  const fields = [
    { input: $('#c-name'), err: $('#c-name-err'), ok: v => v.trim().length >= 2 },
    { input: $('#c-email'), err: $('#c-email-err'), ok: v => /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v.trim()) },
    { input: $('#c-message'), err: $('#c-message-err'), ok: v => v.trim().length >= 10 },
  ];

  const mark = (f, valid) => {
    f.err.hidden = valid;
    if (valid) f.input.removeAttribute('aria-invalid');
    else f.input.setAttribute('aria-invalid', 'true');
    return valid;
  };

  // validate on leaving a field, and clear the error as soon as it is fixed
  fields.forEach(f => {
    f.input.addEventListener('blur', () => { if (f.input.value.trim()) mark(f, f.ok(f.input.value)); });
    f.input.addEventListener('input', () => { if (f.input.hasAttribute('aria-invalid') && f.ok(f.input.value)) mark(f, true); });
  });

  form.addEventListener('submit', e => {
    e.preventDefault();
    alertBox.hidden = true;
    const valid = fields.map(f => mark(f, f.ok(f.input.value))).every(Boolean);

    if (!valid) {
      alertBox.hidden = false;
      $('#contact-alert-text').textContent = 'Check the highlighted fields and send again.';
      form.querySelector('[aria-invalid="true"]')?.focus();
      return;
    }

    const btn = $('#c-submit');
    btn.classList.add('is-loading');
    btn.disabled = true;
    setTimeout(() => {
      btn.classList.remove('is-loading');
      btn.disabled = false;
      form.reset();
      toast('Thanks. Your message is queued.');
      form.replaceChildren(el('div', { class: 'sent' },
        el('span', { class: 'sent-glyph', html: '<i class="fa-solid fa-check ic" aria-hidden="true"></i>' }),
        el('h3', { text: 'Message sent' }),
        el('p', { class: 'lead', style: 'text-align:center', text: 'We reply within two working days. In this preview the message is not delivered yet, it will be once the backend is connected.' }),
        el('button', { class: 'btn btn-quiet mt-l', type: 'button', onclick: () => location.reload() }, 'Write another'),
      ));
    }, 900);
  });
}

observeReveals();
