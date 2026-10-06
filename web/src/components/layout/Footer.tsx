import { Link } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { Icon } from '@/components/ui/Icon';

const BOTTOM_LEFT = '© 2026 DEMLX All Rights Reserved';
const BOTTOM_RIGHT = 'Building Elite Data Engineers';

/** Every internal page: two lines, nothing else. */
export function MinimalFooter() {
  return (
    <footer className="footer footer-min">
      <div className="wrap foot-bottom">
        <span>{BOTTOM_LEFT}</span>
        <span>{BOTTOM_RIGHT}</span>
      </div>
    </footer>
  );
}

/** Home only: the full footer with the mission line and the columns. */
export function HomeFooter() {
  return (
    <footer className="footer home-footer">
      <div className="wrap foot-grid">
        <div className="foot-brand">
          <Brand to="/" />
          <p className="foot-desc">
            We build data enthusiasts. Curious beginners in, confident builders out.
            No experience needed.
          </p>
          <ul className="foot-icons">
            <li><Link className="ibtn" to="/overview" aria-label="DEMLX on Discord"><Icon name="discord" /></Link></li>
            <li><Link className="ibtn" to="/overview" aria-label="DEMLX on WhatsApp"><Icon name="whatsapp" /></Link></li>
            <li><a className="ibtn" href="#contact" aria-label="DEMLX on LinkedIn"><Icon name="linkedin" /></a></li>
            <li><a className="ibtn" href="mailto:contact@demlx.com" aria-label="Email DEMLX"><Icon name="mail" /></a></li>
          </ul>
        </div>

        <nav className="foot-cols" aria-label="Footer">
          <div>
            <h4>Learn</h4>
            <Link to="/courses">Courses</Link>
            <Link to="/quizzes">Quizzes</Link>
            <Link to="/assessments">Assessments</Link>
          </div>
          <div>
            <h4>Materials</h4>
            <Link to="/resources">Resources</Link>
            <Link to="/write-ups">Write-ups</Link>
          </div>
          <div>
            <h4>Explore</h4>
            <Link to="/path">Path</Link>
          </div>
        </nav>
      </div>

      <div className="wrap foot-bottom">
        <span>{BOTTOM_LEFT}</span>
        <span>{BOTTOM_RIGHT}</span>
      </div>
    </footer>
  );
}
