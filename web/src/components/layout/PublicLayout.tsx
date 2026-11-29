import { useEffect } from 'react';
import { SkipLink } from '@/components/layout/SkipLink';
import { Outlet } from 'react-router-dom';
import { HomeNavbar } from '@/components/navigation/HomeNavbar';
import { HomeFooter } from './Footer';

/** The public site: its own bar, no rail, the full footer. */
export function PublicLayout() {
  useEffect(() => {
    document.body.classList.add('public');
    return () => document.body.classList.remove('public');
  }, []);

  return (
    <>
      <SkipLink />
      <HomeNavbar />
      <main className="page public-page" id="content" tabIndex={-1}>
        <Outlet />
      </main>
      <HomeFooter />
    </>
  );
}
