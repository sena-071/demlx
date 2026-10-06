/* about: live counts from the course library */
import { content, $$ } from '../store.js';
import { observeReveals } from '../app.js';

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
  new IntersectionObserver((entries, obs) => {
    if (!entries[0].isIntersecting) return;
    obs.disconnect();
    const t0 = performance.now(), dur = 900;
    const tick = now => {
      const p = Math.min(1, (now - t0) / dur);
      node.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }, { threshold: 0.6 }).observe(node);
});

observeReveals();
