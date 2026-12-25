import { useEffect, useRef } from 'react';
import { Link, Outlet, useLocation } from 'react-router-dom';
import { SkipLink } from '@/components/layout/SkipLink';
import { AuthVisual } from '@/components/auth/AuthVisual';
import { LocaleSwitch } from '@/components/navigation/LocaleSwitch';
import { ThemeToggle } from '@/components/navigation/ThemeToggle';
import { Brand } from '@/components/ui/Brand';
import { Icon } from '@/components/ui/Icon';
import { useAuthCopy } from '@/data/auth';
import { useLocale } from '@/hooks/useLocale';
import { isRtl } from '@/services/locale';

/**
 * Sign in, register, the code check and sign-in help: one page, one
 * background. The form sits on the page itself; beside it, with no panel
 * around it, raw data turns into a working model (AuthVisual), fading into
 * the background at every edge. On phones the same drawing becomes a
 * faint field behind the heading. The frame follows the reading
 * direction, so Arabic mirrors as a whole, the drawing included.
 *
 * The first visit brings the heading and form in one after the other;
 * moving between the pages afterwards only cross-fades the form, and the
 * drawing, which belongs to this layout, carries on undisturbed.
 */
export function AuthLayout() {
  const t = useAuthCopy();
  const rtl = isRtl(useLocale());
  const { pathname } = useLocation();
  const first = useRef(pathname);
  const moved = useRef(false);
  if (pathname !== first.current) moved.current = true;

  useEffect(() => {
    document.body.classList.add('auth-page');
    return () => document.body.classList.remove('auth-page');
  }, []);

  return (
    <>
      <SkipLink />
      <div className="auth" dir={rtl ? 'rtl' : 'ltr'}>
        <header className="auth-top">
          <Link className="auth-back" to="/">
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
            <div className="auth-route" key={pathname} data-moved={moved.current || undefined}>
              <Outlet />
            </div>
          </div>
        </main>

        {/* decoration only */}
        <div className="auth-visual" aria-hidden="true">
          <AuthVisual rtl={rtl} />
        </div>
      </div>
    </>
  );
}
