import { useEffect } from 'react';
import { SkipLink } from '@/components/layout/SkipLink';
import { Link, Outlet } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { Icon } from '@/components/ui/Icon';
import { useCopy, useLocale } from '@/hooks/useLocale';
import { isRtl } from '@/services/locale';

/** Sign in and register: one centred card, a way back home, nothing else. */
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
    </>
  );
}
