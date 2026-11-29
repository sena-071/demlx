import { Link } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { Icon } from '@/components/ui/Icon';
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
const TAGLINE = 'Building Elite Data Engineers';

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

/** Home only: the full footer with the mission line and the columns. */
export function HomeFooter() {
  const t = useCopy();
  return (
    <footer className="footer home-footer">
      <div className="wrap foot-grid">
        <div className="foot-brand">
          <Brand to="/" />
          <p className="foot-desc">{t.footer.desc}</p>
          <ul className="foot-icons">
            <li><Link className="ibtn" to="/overview" aria-label="DEMLX on Discord"><Icon name="discord" /></Link></li>
            <li><Link className="ibtn" to="/overview" aria-label="DEMLX on WhatsApp"><Icon name="whatsapp" /></Link></li>
            <li><a className="ibtn" href="#contact" aria-label="DEMLX on LinkedIn"><Icon name="linkedin" /></a></li>
            <li><a className="ibtn" href="mailto:contact@demlx.com" aria-label="Email DEMLX"><Icon name="mail" /></a></li>
          </ul>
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
          </div>
        </nav>
      </div>

      <div className="wrap foot-bottom">
        <span>{t.links.rights}</span>
        <span>{t.links.tagline}</span>
      </div>
    </footer>
  );
}
