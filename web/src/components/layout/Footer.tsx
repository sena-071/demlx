import { Link } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { Icon } from '@/components/ui/Icon';
import { GiantWordmark } from '@/components/ui/GiantWordmark';
import { SOCIALS } from '@/data/socials';
import { useLanding } from '@/hooks/useLanding';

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

/**
 * Home only. The working footer first: who this is, where to go, how to
 * reach us. Then the wordmark, edge to edge, as the last thing on the page.
 */
export function HomeFooter() {
  const { footer: t, nav } = useLanding();
  const instagram = SOCIALS.find(social => social.name === 'Instagram')?.url;

  return (
    <footer className="lp-footer">
      <div className="lp-wrap lp-foot-grid">
        <div className="lp-foot-brand">
          <Brand to="/" />
          <p>{t.desc}</p>
          {instagram ? (
            <ul className="foot-icons">
              <li>
                <a className="ibtn" href={instagram} target="_blank" rel="noopener noreferrer" aria-label={t.follow}>
                  <Icon name="instagram" />
                </a>
              </li>
            </ul>
          ) : null}
        </div>

        <nav className="lp-foot-cols" aria-label={t.label}>
          <div>
            <h2>{t.page}</h2>
            <ul>
              <li><a href="#curriculum">{nav.curriculum}</a></li>
              <li><a href="#try">{nav.try}</a></li>
              <li><a href="#projects">{nav.projects}</a></li>
              <li><a href="#about">{t.about}</a></li>
              <li><a href="#faq">{nav.faq}</a></li>
              <li><a href="#contact">{t.contact}</a></li>
            </ul>
          </div>
          <div>
            <h2>{t.inside}</h2>
            <ul>
              <li><Link to="/path">{t.path}</Link></li>
              <li><Link to="/courses">{t.courses}</Link></li>
              <li><Link to="/quizzes">{t.quizzes}</Link></li>
              <li><Link to="/resources">{t.resources}</Link></li>
              <li><Link to="/write-ups">{t.writeups}</Link></li>
            </ul>
            <p>{t.insideNote}</p>
          </div>
          <div>
            <h2>{t.account}</h2>
            <ul>
              <li><Link to="/register">{t.create}</Link></li>
              <li><Link to="/login">{nav.signIn}</Link></li>
            </ul>
          </div>
        </nav>
      </div>

      <p className="lp-wrap lp-rights">{t.rights}</p>
      <GiantWordmark />
    </footer>
  );
}
