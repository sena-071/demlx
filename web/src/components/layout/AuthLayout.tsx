import { useEffect } from 'react';
import { Link, Outlet } from 'react-router-dom';
import { SkipLink } from '@/components/layout/SkipLink';
import { AuthVisual } from '@/components/auth/AuthVisual';
import { LocaleSwitch } from '@/components/navigation/LocaleSwitch';
import { ThemeToggle } from '@/components/navigation/ThemeToggle';
import { Brand } from '@/components/ui/Brand';
import { Icon } from '@/components/ui/Icon';
import { useAuthCopy } from '@/data/auth';
import { useCopy, useLocale } from '@/hooks/useLocale';
import { isRtl } from '@/services/locale';

/**
 * Sign in, register, the code check and sign-in help. Wide screens split
 * in two: the form on the page itself (no card), and beside it an inset
 * plot of a model learning (lib/fit.ts) over the hero's line. On phones
 * the form comes first and the plot becomes a faint field behind the
 * heading. The whole frame follows the reading direction, so Arabic
 * mirrors it rather than only the text.
 */
export function AuthLayout() {
  const t = useAuthCopy();
  const hero = useCopy().hero;
  const dir = isRtl(useLocale()) ? 'rtl' : 'ltr';

  useEffect(() => {
    document.body.classList.add('auth-page');
    return () => document.body.classList.remove('auth-page');
  }, []);

  return (
    <>
      <SkipLink />
      <div className="auth" dir={dir}>
        <div className="auth-side">
          <header className="auth-top">
            <Link className="btn-back" to="/" aria-label={t.back}>
              <Icon name="back" className="arr-back" />
              <span>{t.back}</span>
            </Link>
            <div className="auth-tools">
              <LocaleSwitch />
              <ThemeToggle id="auth-theme" />
            </div>
          </header>

          <main className="auth-main" id="content" tabIndex={-1}>
            <div className="auth-form">
              <Brand to="/" className="auth-brand" />
              <Outlet />
            </div>
          </main>
        </div>

        {/* decoration: the plot and a line the home page already says */}
        <div className="auth-visual" aria-hidden="true">
          <AuthVisual />
          <p className="auth-visual-line">
            {hero.a} <span>{hero.b}</span> {hero.and} <span>{hero.c}</span>
          </p>
        </div>
      </div>
    </>
  );
}
