import { useEffect } from 'react';
import { SkipLink } from '@/components/layout/SkipLink';
import { Outlet } from 'react-router-dom';
import { HomeNavbar } from '@/components/navigation/HomeNavbar';
import { useLocale } from '@/hooks/useLocale';
import { usePublicScroll } from '@/hooks/usePublicScroll';
import { HomeFooter } from './Footer';

/* Plus Jakarta Sans and IBM Plex Sans have no Arabic letters. Plex's own
   Arabic companion is fetched only when the page is read in Arabic. */
const ARABIC_FONT = 'https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap';

/** The public site: its own bar, no rail, the full footer. */
export function PublicLayout() {
  const locale = useLocale();
  usePublicScroll();

  useEffect(() => {
    document.body.classList.add('public');
    return () => document.body.classList.remove('public');
  }, []);

  return (
    <>
      {locale === 'ar' ? <link rel="stylesheet" href={ARABIC_FONT} /> : null}
      <SkipLink />
      <HomeNavbar />
      <main className="page public-page" id="content" tabIndex={-1}>
        <Outlet />
      </main>
      <HomeFooter />
    </>
  );
}
