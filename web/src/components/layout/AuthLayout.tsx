import { useEffect } from 'react';
import { Link, Outlet } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { Icon } from '@/components/ui/Icon';

/** Sign in and register: one centred card, a way back home, nothing else. */
export function AuthLayout() {
  useEffect(() => {
    document.body.classList.add('auth-page');
    return () => document.body.classList.remove('auth-page');
  }, []);

  return (
    <>
      <a className="skip" href="#content">Skip to content</a>
      <div className="auth">
        <Link className="btn-back" to="/">
          <Icon name="back" className="arr-back" />
          <span>Back to home</span>
        </Link>

        <main className="auth-card" id="content" tabIndex={-1}>
          <Brand to="/" className="auth-brand" />
          <Outlet />
        </main>
      </div>
    </>
  );
}
