import { useEffect, useState } from 'react';
import { SkipLink } from '@/components/layout/SkipLink';
import { WelcomeTransition } from '@/components/layout/WelcomeTransition';
import { Outlet, useLocation } from 'react-router-dom';
import { Sidebar } from '@/components/navigation/Sidebar';
import { Topbar } from '@/components/navigation/Topbar';
import { MinimalFooter } from './Footer';
import { useMediaQuery } from '@/hooks/useMediaQuery';
import { usePreferences } from '@/hooks/usePreferences';
import { preferences } from '@/services/preferences';

/** The authenticated shell: rail, top bar, page, minimal footer. */
export function AppLayout() {
  const [menuOpen, setMenuOpen] = useState(false);
  const location = useLocation();
  const prefs = usePreferences();
  const phone = useMediaQuery('(max-width: 720px)');

  /* phones always use the drawer, so only wider screens can hide it */
  const hidden = !phone && prefs.sidebarHidden;

  useEffect(() => {
    const root = document.documentElement;
    if (hidden) root.dataset.sidebar = 'off';
    else delete root.dataset.sidebar;
    return () => { delete root.dataset.sidebar; };
  }, [hidden]);

  /* a new page always starts at the top, and closes the drawer */
  useEffect(() => {
    setMenuOpen(false);
    window.scrollTo({ top: 0, behavior: 'instant' as ScrollBehavior });
  }, [location.pathname]);

  return (
    <>
      <SkipLink />
      <Sidebar
        open={menuOpen}
        onClose={() => setMenuOpen(false)}
        hidden={hidden}
        onHide={() => preferences.set({ sidebarHidden: true })}
      />

      <div className="main" id="main">
        <Topbar
          onOpenMenu={() => setMenuOpen(true)}
          sidebarHidden={hidden}
          onShowSidebar={() => preferences.set({ sidebarHidden: false })}
        />
        <main className="page" id="content" tabIndex={-1}>
          <Outlet />
        </main>
        <MinimalFooter />
      </div>
      {/* on entering the student space - sign-in, or any refresh: the logo
          mark, centred, flies home; last, so the sidebar and top bar it
          lands in are already on the page */}
      <WelcomeTransition />
    </>
  );
}
