import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { Icon } from '@/components/ui/Icon';
import { LocaleSwitch } from './LocaleSwitch';
import { ThemeToggle } from './ThemeToggle';
import { useLanding } from '@/hooks/useLanding';

const SECTIONS = ['curriculum', 'try', 'projects', 'faq'] as const;

/**
 * The public bar. Its links are plain anchors, so each section has an
 * address that can be shared and Back returns to where the reader was.
 * They mark themselves as you scroll past; on small screens they collapse
 * into a panel. Contact and sponsors live in the footer.
 */
export function HomeNavbar() {
  const t = useLanding().nav;
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState('');
  const bar = useRef<HTMLElement>(null);
  const toggle = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!('IntersectionObserver' in window)) return;
    const spy = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        const { id } = entry.target;
        setActive(now => (entry.isIntersecting ? id : now === id ? '' : now));
      });
    }, { rootMargin: '-45% 0px -50% 0px' });

    SECTIONS.forEach(id => {
      const section = document.getElementById(id);
      if (section) spy.observe(section);
    });
    return () => spy.disconnect();
  }, []);

  /* the open menu closes on Escape, handing focus back, or on a press elsewhere */
  useEffect(() => {
    if (!open) return;
    const onKey = (event: KeyboardEvent) => {
      if (event.key !== 'Escape' || event.defaultPrevented) return;
      setOpen(false);
      toggle.current?.focus();
    };
    const onPress = (event: PointerEvent) => {
      if (!bar.current?.contains(event.target as Node)) setOpen(false);
    };
    document.addEventListener('keydown', onKey);
    document.addEventListener('pointerdown', onPress);
    return () => {
      document.removeEventListener('keydown', onKey);
      document.removeEventListener('pointerdown', onPress);
    };
  }, [open]);

  return (
    <header className="homebar" id="homebar" ref={bar}>
      <Brand to="/" />

      <nav className={`homelinks${open ? ' open' : ''}`} id="homelinks" aria-label={t.label}>
        {SECTIONS.map(id => (
          <a
            key={id}
            href={`#${id}`}
            className={active === id ? 'on' : undefined}
            aria-current={active === id ? 'location' : undefined}
            onClick={() => setOpen(false)}
          >
            {t[id]}
          </a>
        ))}
        {/* what the bar has no room for on phones rides in the panel: the
            language, and on the narrowest ones the theme as well */}
        <div className="menu-prefs">
          <LocaleSwitch className="lang-in-menu" />
          <ThemeToggle id="theme-btn-menu" className="theme-in-menu" />
        </div>
      </nav>

      <div className="homeacts">
        <LocaleSwitch />
        <ThemeToggle />
        <Link className="signin" id="home-cta" to="/login">
          {t.signIn}
          <span className="signin-go" aria-hidden="true"><Icon name="arrow" /></span>
        </Link>
        <button
          className="icon-btn homebar-toggle"
          id="homebar-toggle"
          type="button"
          ref={toggle}
          aria-label={open ? t.close : t.open}
          aria-expanded={open}
          aria-controls="homelinks"
          onClick={() => setOpen(v => !v)}
        >
          <Icon name={open ? 'close' : 'menu'} />
        </button>
      </div>
    </header>
  );
}
