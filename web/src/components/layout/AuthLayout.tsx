import { useEffect } from 'react';
import { SkipLink } from '@/components/layout/SkipLink';
import { Link, Outlet } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { Icon } from '@/components/ui/Icon';
import { useCopy, useLocale } from '@/hooks/useLocale';
import { isRtl } from '@/services/locale';

/** The route the learner is about to start, drawn as a descent: decorative, translated. */
function AuthAside({ dir }: { dir: 'ltr' | 'rtl' }) {
  const t = useCopy();
  const n = t.stages.length;
  // points along a decaying curve, top-left to bottom-right
  // even vertical rhythm so every label has room; the drift to the right slows down like a loss curve
  const pts = t.stages.map((_, i) => {
    const k = i / (n - 1);
    return { x: 30 + 150 * (1 - Math.exp(-2.2 * k)) / (1 - Math.exp(-2.2)), y: 28 + k * 344 };
  });
  const d = pts.reduce((acc, p, i) => {
    if (!i) return `M${p.x},${p.y}`;
    const q = pts[i - 1];
    const cx = (q.x + p.x) / 2;
    return `${acc} C${cx},${q.y} ${cx},${p.y} ${p.x},${p.y}`;
  }, '');

  return (
    <aside className="auth-aside" dir={dir}>
      <p className="auth-aside-head">
        {t.hero.a} <em>{t.hero.b}</em> {t.hero.and} <em>{t.hero.c}</em>
      </p>
      <div className="auth-route">
      <svg className="auth-descent" viewBox="0 0 380 400" aria-hidden="true">
        <path d={d} className="auth-descent-line" pathLength={1} />
        {pts.map((p, i) => (
          <g key={i} className={i === 0 ? 'is-start' : undefined}>
            <circle cx={p.x} cy={p.y} r={i === 0 ? 7 : 5} />
          </g>
        ))}
      </svg>
      <ol className="auth-stages">
        {t.stages.map((s, i) => (
          <li key={s.tag} style={{ ['--y' as string]: `${(pts[i].y / 400) * 100}%`, ['--x' as string]: `${(pts[i].x / 380) * 100}%` }}>
            <span>{s.tag}</span>
            <b>{s.t}</b>
          </li>
        ))}
      </ol>
      </div>
    </aside>
  );
}

/** Sign in and register: the route on one side, the card on the other. */
export function AuthLayout() {
  const t = useCopy();
  /* .auth is pinned to ltr so the card's own frame never mirrors; the
     copy inside it carries its own direction */
  const dir = isRtl(useLocale()) ? 'rtl' : 'ltr';

  useEffect(() => {
    document.body.classList.add('auth-page');
    return () => document.body.classList.remove('auth-page');
  }, []);

  return (
    <>
      <SkipLink />
      <div className="auth-split">
      <AuthAside dir={dir} />
      <div className="auth">
        <Link className="btn-back" to="/" dir={dir}>
          <Icon name="back" className="arr-back" />
          <span>{t.auth.back}</span>
        </Link>

        <main className="auth-card" id="content" tabIndex={-1}>
          <Brand to="/" className="auth-brand" />
          <Outlet />
        </main>
      </div>
      </div>
    </>
  );
}
