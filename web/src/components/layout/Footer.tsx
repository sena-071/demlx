import { lazy, Suspense, useEffect, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { GiantWordmark } from '@/components/ui/GiantWordmark';
import { Icon } from '@/components/ui/Icon';
import { useSiteCopy } from '@/data/siteCopy';
import { SOCIALS } from '@/data/socials';
import { useCopy } from '@/hooks/useLocale';
import { onOpenCookieSettings, openCookieSettings } from '@/services/consent';

const CookieSettings = lazy(() => import('./CookieSettings'));

/**
 * Every internal page: two lines, nothing else.
 *
 * Deliberately English in all three languages. The signed-in app has not
 * been translated yet, so a footer in Arabic under a page of English
 * would be the only translated thing on it. It follows the rest of the
 * shell, and starts reading the dictionary when the shell does.
 */
const RIGHTS = '© 2026 DEMLX All Rights Reserved';
const TAGLINE = 'Your way into the world of AI';

export function MinimalFooter() {
  return (
    <footer className="footer footer-min" lang="en" dir="ltr">
      <div className="wrap foot-bottom">
        <span>{RIGHTS}</span>
        <span>{TAGLINE}</span>
      </div>
    </footer>
  );
}

/* only accounts that exist are linked; no address is shown until a
   mailbox exists behind it */
const LIVE_SOCIALS = SOCIALS.filter(s => s.url);

/**
 * The public pages' full footer (the home, Privacy, Terms). A thin rule
 * along its top, the mission line and three columns (Learn; Explore, the
 * home's sections; Legal & Privacy, with Cookie Settings), the copyright,
 * and last the name, set large and faded into the page.
 */
export function HomeFooter() {
  const t = useCopy();
  const legal = useSiteCopy().legal;
  const onHome = useLocation().pathname === '/';
  // a section of the home page: a plain anchor there, a route to it elsewhere
  const section = (id: string, label: string) => (onHome
    ? <a href={`#${id}`}>{label}</a>
    : <Link to={{ pathname: '/', hash: `#${id}` }}>{label}</Link>);
  const [cookies, setCookies] = useState(false);
  useEffect(() => onOpenCookieSettings(() => setCookies(true)), []);
  return (
    <footer className="footer home-footer">
      <span className="foot-glow" aria-hidden="true" />
      <div className="wrap foot-grid">
        <div className="foot-brand">
          <Brand to="/" />
          <p className="foot-desc">{t.footer.desc}</p>
          {LIVE_SOCIALS.length ? (
            <ul className="foot-icons">
              {LIVE_SOCIALS.map(s => (
                <li key={s.name}>
                  <a className="ibtn" href={s.url} target="_blank" rel="noopener noreferrer" aria-label={`DEMLX on ${s.name}`}>
                    <Icon name={s.icon} />
                  </a>
                </li>
              ))}
            </ul>
          ) : null}
        </div>

        <nav className="foot-cols" aria-label="Footer">
          <div>
            <h3>{t.footer.learn}</h3>
            <Link to="/courses">{t.links.courses}</Link>
            <Link to="/quizzes">{t.links.quizzes}</Link>
            <Link to="/assessments">{t.links.assessments}</Link>
            <Link to="/challenges">{t.links.challenges}</Link>
            <Link to="/resources">{t.links.resources}</Link>
            <Link to="/write-ups">{t.links.writeups}</Link>
          </div>
          <div>
            <h3>{t.footer.explore}</h3>
            <Link to="/path">{t.links.path}</Link>
            {section('sponsors', t.nav.sponsors)}
            {section('faq', t.nav.faq)}
            {section('contact', t.nav.contact)}
          </div>
          <div>
            <h3>{legal.column}</h3>
            <Link to="/terms">{legal.terms}</Link>
            <Link to="/privacy">{legal.privacy}</Link>
            {/* opens the same Cookie Settings panel as anywhere else on the site */}
            <button type="button" className="foot-link" onClick={openCookieSettings}>{legal.cookies}</button>
          </div>
        </nav>
      </div>

      <div className="wrap foot-bottom">
        <span>{t.links.rights}</span>
        <span className="foot-tag">{t.links.tagline}</span>
      </div>
      {cookies ? (
        <Suspense fallback={null}><CookieSettings onClose={() => setCookies(false)} /></Suspense>
      ) : null}

      <div className="foot-signature" translate="no">
        <GiantWordmark className="foot-signature-mark" />
      </div>
    </footer>
  );
}
