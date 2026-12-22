import { Link } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { GiantWordmark } from '@/components/ui/GiantWordmark';
import { Icon } from '@/components/ui/Icon';
import { SOCIALS } from '@/data/socials';
import { useCopy } from '@/hooks/useLocale';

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
 * Home only: the full footer. A lit rule along its top, the mission line
 * and the columns, the page's own sections under Explore, the copyright,
 * and last the name, set across the whole width and faded into the page.
 */
export function HomeFooter() {
  const t = useCopy();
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
            <h4>{t.footer.learn}</h4>
            <Link to="/courses">{t.links.courses}</Link>
            <Link to="/quizzes">{t.links.quizzes}</Link>
            <Link to="/assessments">{t.links.assessments}</Link>
          </div>
          <div>
            <h4>{t.footer.materials}</h4>
            <Link to="/resources">{t.links.resources}</Link>
            <Link to="/write-ups">{t.links.writeups}</Link>
          </div>
          <div>
            <h4>{t.footer.explore}</h4>
            <Link to="/path">{t.links.path}</Link>
            <a href="#sponsors">{t.nav.sponsors}</a>
            <a href="#faq">{t.nav.faq}</a>
            <a href="#contact">{t.nav.contact}</a>
          </div>
        </nav>
      </div>

      <div className="wrap foot-bottom">
        <span>{t.links.rights}</span>
        <span className="foot-tag">{t.links.tagline}</span>
      </div>

      <div className="foot-signature" translate="no">
        <GiantWordmark className="foot-signature-mark" />
      </div>
    </footer>
  );
}
