import { NavLink } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { Icon } from '@/components/ui/Icon';
import { GlobalSearch } from './GlobalSearch';
import { NotificationBell } from './NotificationBell';
import { ThemeToggle } from './ThemeToggle';

interface TopbarProps {
  onOpenMenu: () => void;
  /** the sidebar is closed, so the bar shows the brand and the way back */
  sidebarHidden: boolean;
  onShowSidebar: () => void;
}

/** The internal bar: search, Write-ups, Mentor, notifications, theme. */
export function Topbar({ onOpenMenu, sidebarHidden, onShowSidebar }: TopbarProps) {

  return (
    <header className="topbar">
      <button
        className="icon-btn menu-btn"
        id="menu-btn"
        type="button"
        aria-label="Open menu"
        aria-controls="sidebar"
        onClick={onOpenMenu}
      >
        <Icon name="menu" />
      </button>

      {sidebarHidden ? (
        <>
          <button
            className="icon-btn show-sb"
            id="show-sb"
            type="button"
            aria-label="Show sidebar"
            aria-controls="sidebar"
            onClick={onShowSidebar}
          >
            <Icon name="menu" />
          </button>
          <Brand to="/path" className="topbrand" />
        </>
      ) : null}

      <GlobalSearch />

      <nav className="topnav" aria-label="Secondary">
        <NavLink to="/write-ups"><Icon name="fileLines" /><span>Write-ups</span></NavLink>
        <NavLink to="/mentor"><Icon name="mentor" /><span>Mentor</span></NavLink>
      </nav>

      <NotificationBell />
      <ThemeToggle />
    </header>
  );
}
