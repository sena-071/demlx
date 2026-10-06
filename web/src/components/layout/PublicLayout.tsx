import { useEffect } from 'react';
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
      <a className="skip" href="#content">Skip to content</a>
      <HomeNavbar />
      <main className="page public-page" id="content" tabIndex={-1}>
        <Outlet />
      </main>
      <HomeFooter />
    </>
  );
}
