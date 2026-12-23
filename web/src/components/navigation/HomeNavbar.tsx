import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { Icon } from '@/components/ui/Icon';
import { LocaleSwitch } from './LocaleSwitch';
import { ThemeToggle } from './ThemeToggle';
import { useCopy } from '@/hooks/useLocale';

const SECTION_IDS = ['route', 'sponsors', 'pricing', 'faq', 'contact'] as const;

/**
 * The public bar. Links jump to sections of the home page and mark
 * themselves as you scroll past; on phones they collapse into a panel.
 */
export function HomeNavbar() {
  const t = useCopy();
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState('');

  useEffect(() => {
    if (!('IntersectionObserver' in window)) return;
    const targets = SECTION_IDS
      .map(id => document.getElementById(id))
      .filter((n): n is HTMLElement => Boolean(n));
    if (!targets.length) return;

    const spy = new IntersectionObserver(entries => {
      entries.forEach(entry => { if (entry.isIntersecting) setActive(entry.target.id); });
    }, { rootMargin: '-45% 0px -50% 0px' });

    targets.forEach(t => spy.observe(t));
    return () => spy.disconnect();
  }, []);

  const navigate = useNavigate();
  // on the home page, glide to the section; on Privacy or Terms, go home
  // to it (Home scrolls to the hash once it is in the page)
  const jump = (id: string) => {
    setOpen(false);
    const target = document.getElementById(id);
    if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    else navigate({ pathname: '/', hash: `#${id}` });
  };

  return (
    <header className="homebar" id="homebar">
      <Brand to="/" />

      <nav className={`homelinks${open ? ' open' : ''}`} id="homelinks" aria-label="Main">
        {SECTION_IDS.map(id => (
          <a
            key={id}
            href={`#${id}`}
            className={active === id ? 'on' : undefined}
            onClick={e => { e.preventDefault(); jump(id); }}
          >
            {t.nav[id]}
          </a>
        ))}
        {/* on phones the bar has no room for these, so they ride in the
            panel: the language below 860px, the theme below 380px */}
        <div className="menu-prefs">
          <LocaleSwitch className="lang-in-menu" />
          <ThemeToggle id="theme-btn-menu" className="theme-in-menu" />
        </div>
      </nav>

      <div className="homeacts">
        <LocaleSwitch />
        <ThemeToggle />
        {/* Sign in leads to the plans (pricing brief); returning learners
            go on to the sign-in page from the line under them */}
        <a
          className="signin"
          id="home-cta"
          href="#pricing"
          onClick={e => { e.preventDefault(); jump('pricing'); }}
        >
          {t.nav.signIn}
        </a>
        <button
          className="icon-btn homebar-toggle"
          id="homebar-toggle"
          type="button"
          aria-label={open ? 'Close menu' : 'Open menu'}
          aria-expanded={open}
          aria-controls="homelinks"
          onClick={() => setOpen(v => !v)}
        >
          <Icon name="menu" />
        </button>
      </div>

    </header>
  );
}
