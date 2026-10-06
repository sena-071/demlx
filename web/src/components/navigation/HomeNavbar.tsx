import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { Icon } from '@/components/ui/Icon';
import { ThemeToggle } from './ThemeToggle';
import { useScrollProgress } from '@/hooks/useScrollProgress';

const SECTIONS = [
  { id: 'route', label: 'Route' },
  { id: 'sponsors', label: 'Sponsors' },
  { id: 'faq', label: 'FAQ' },
  { id: 'contact', label: 'Contact' },
];

/**
 * The public bar. Links jump to sections of the home page and mark
 * themselves as you scroll past; on phones they collapse into a panel.
 */
export function HomeNavbar() {
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState('');
  const progressRef = useScrollProgress();

  useEffect(() => {
    if (!('IntersectionObserver' in window)) return;
    const targets = SECTIONS
      .map(s => document.getElementById(s.id))
      .filter((n): n is HTMLElement => Boolean(n));
    if (!targets.length) return;

    const spy = new IntersectionObserver(entries => {
      entries.forEach(entry => { if (entry.isIntersecting) setActive(entry.target.id); });
    }, { rootMargin: '-45% 0px -50% 0px' });

    targets.forEach(t => spy.observe(t));
    return () => spy.disconnect();
  }, []);

  const jump = (id: string) => {
    setOpen(false);
    document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };

  return (
    <header className="homebar" id="homebar">
      <Brand to="/" />

      <nav className={`homelinks${open ? ' open' : ''}`} id="homelinks" aria-label="Main">
        {SECTIONS.map(section => (
          <a
            key={section.id}
            href={`#${section.id}`}
            className={active === section.id ? 'on' : undefined}
            onClick={e => { e.preventDefault(); jump(section.id); }}
          >
            {section.label}
          </a>
        ))}
      </nav>

      <div className="homeacts">
        <ThemeToggle />
        <Link className="signin" id="home-cta" to="/login">Sign in</Link>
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

      <span className="progress-line" aria-hidden="true" ref={progressRef} />
    </header>
  );
}
