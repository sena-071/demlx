import { useEffect, useRef } from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { Icon } from '@/components/ui/Icon';
import { SIDEBAR } from '@/data/navigation';
import type { IconName } from '@/data/icons';
import { useMediaQuery } from '@/hooks/useMediaQuery';

interface SidebarProps {
  open: boolean;
  onClose: () => void;
  /** true while the sidebar is closed on a wide screen */
  hidden: boolean;
  onHide: () => void;
}

/**
 * The authenticated sidebar. It can be hidden outright, and on phones it
 * becomes a drawer: the page behind it goes inert, focus moves inside,
 * Escape and the overlay close it.
 */
export function Sidebar({ open, onClose, hidden, onHide }: SidebarProps) {
  const asideRef = useRef<HTMLElement>(null);
  const dotRef = useRef<HTMLSpanElement>(null);
  const isDrawer = useMediaQuery('(max-width: 720px)');
  const location = useLocation();

  /* the red marker follows the active row */
  useEffect(() => {
    const aside = asideRef.current;
    const dot = dotRef.current;
    if (!aside || !dot) return;
    const place = () => {
      const active = aside.querySelector<HTMLElement>('.nav-link[aria-current="page"]');
      if (!active) { dot.style.setProperty('--o', '0'); return; }
      dot.style.setProperty('--y', `${active.offsetTop + (active.offsetHeight - 18) / 2}px`);
      dot.style.setProperty('--o', '1');
    };
    place();
    window.addEventListener('resize', place);
    document.fonts?.ready.then(place).catch(() => undefined);
    return () => window.removeEventListener('resize', place);
  }, [location.pathname]);

  /* drawer: focus in, page inert, Escape out, Tab kept inside */
  useEffect(() => {
    const main = document.getElementById('main');
    if (!isDrawer) { main?.removeAttribute('inert'); return; }

    if (open) {
      main?.setAttribute('inert', '');
      asideRef.current?.querySelector<HTMLElement>('.nav-link')?.focus({ preventScroll: true });
    } else {
      main?.removeAttribute('inert');
    }

    const onKey = (e: KeyboardEvent) => {
      if (!open) return;
      if (e.key === 'Escape') { onClose(); return; }
      if (e.key !== 'Tab' || !asideRef.current) return;
      const focusable = Array.from(
        asideRef.current.querySelectorAll<HTMLElement>('a,button'),
      ).filter(n => n.offsetParent !== null);
      if (!focusable.length) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    };

    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('keydown', onKey);
      main?.removeAttribute('inert');
    };
  }, [open, isDrawer, onClose]);

  return (
    <>
      <aside
        className={`sidebar${open ? ' open' : ''}`}
        id="sidebar"
        aria-label="Main"
        ref={asideRef}
        inert={hidden || (isDrawer && !open)}
      >
        <div className="sb-top">
          <Brand to="/path" />

          <button
            className="icon-btn sb-toggle"
            type="button"
            aria-label="Hide sidebar"
            aria-controls="sidebar"
            onClick={onHide}
          >
            <Icon name="chevronL" />
          </button>

          <button className="icon-btn sb-close" type="button" aria-label="Close menu" onClick={onClose}>
            <Icon name="close" />
          </button>
        </div>

        <nav className="sb-nav" aria-label="Sections">
          <span className="nav-dot" aria-hidden="true" ref={dotRef} />

          {SIDEBAR.map(section => (
            <section className="nav-sec" key={section.title}>
              <h2 className="nav-title">{section.title}</h2>
              {section.items.map(item => (
                <NavLink
                  key={item.to}
                  className="nav-link"
                  to={item.to}
                  data-label={item.label}
                  onClick={onClose}
                >
                  <Icon name={item.icon as IconName} />
                  <span className="label">{item.label}</span>
                </NavLink>
              ))}
            </section>
          ))}
        </nav>
      </aside>

      <div
        className={`sb-overlay${open ? ' open' : ''}`}
        aria-hidden="true"
        onClick={onClose}
      />
    </>
  );
}
