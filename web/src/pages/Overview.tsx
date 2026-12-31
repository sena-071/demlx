import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { Icon } from '@/components/ui/Icon';
import { SOCIALS } from '@/data/socials';
import { Reveal } from '@/components/ui/Reveal';
import { useToast } from '@/app/ToastProvider';
import { usePageTitle } from '@/hooks/usePageTitle';

/** The community: what you can do here and where everyone is. */
export default function Overview() {
  usePageTitle('Overview');
  const toast = useToast();

  return (
    <div className="wrap">
      <header className="page-head section-head">
        <h1>You are not learning this alone.</h1>
        <p className="lead">
          Everyone here is working through the same path. This is where you compare notes, compete, and
          ask the question you are stuck on.
        </p>
      </header>

      <section className="section-tight">
        <Reveal className="pillars">
          <article className="pillar">
            <span className="pillar-glyph"><Icon name="challenge" /></span>
            <h3>Take on challenges</h3>
            <p>Short problems in every subject, each with the tests that judge it. Solve them your own way, then compare with the reference solution.</p>
          </article>
          <article className="pillar">
            <span className="pillar-glyph"><Icon name="leaderboard" /></span>
            <h3>Climb the leaderboard</h3>
            <p>Lessons, exercises and quizzes earn XP. The board shows where you stand this month.</p>
          </article>
          <article className="pillar">
            <span className="pillar-glyph"><Icon name="users" /></span>
            <h3>Ask and answer</h3>
            <p>Stuck on an error, a query or a model that will not converge? Someone here has just been there.</p>
          </article>
        </Reveal>
      </section>

      <section className="section-tight">
        <Reveal className="section-head">
          <h2>Join the DEMLX community and grow together.</h2>
          <p className="lead">
            Talk to the people on the same path as you. Ask freely in the Discord channels, discuss a
            lesson or a challenge in the WhatsApp groups, and say what you are stuck on. Both are free
            and open to every learner on the platform.
          </p>
        </Reveal>

        <Reveal className="grid g-2 mt-l" style={{ alignItems: 'start' }}>
          <Card className="join-card">
            <span className="contact-glyph"><Icon name="discord" /></span>
            <div>
              <h4>Discord</h4>
              <p className="small muted mt-s">
                Ask about the lesson you are on, share what you built, and talk through the parts that
                did not click.
              </p>
              <Button
                className="mt-m"
                size="sm"
                onClick={() => toast('The Discord invite goes live with the next release.', 'info')}
              >
                Join the server <Icon name="arrow" className="arr" />
              </Button>
            </div>
          </Card>

          <Card className="join-card">
            <span className="contact-glyph"><Icon name="whatsapp" /></span>
            <div>
              <h4>WhatsApp</h4>
              <p className="small muted mt-s">A lighter group for announcements, new lessons and quick questions on the phone.</p>
              <Button
                className="mt-m"
                size="sm"
                onClick={() => toast('The WhatsApp group opens with the next release.', 'info')}
              >
                Join the group <Icon name="arrow" className="arr" />
              </Button>
            </div>
          </Card>
        </Reveal>
      </section>

      <section className="section-tight">
        <Reveal className="section-head">
          <h2>Find DEMLX elsewhere.</h2>
          <p className="lead">
            Follow us on the socials for new lessons, challenges and everything we ship next.
          </p>
        </Reveal>

        <Reveal className="socials mt-l">
          {SOCIALS.map(social => {
            const live = Boolean(social.url);
            const inner = (
              <>
                <span className="social-glyph" aria-hidden="true"><Icon name={social.icon} /></span>

                <span className="social-id">
                  <b>{social.name}</b>
                  {social.handle ? <span className="social-handle">{social.handle}</span> : null}
                </span>

                <span className="social-note">{social.note}</span>

                <span className="social-foot">
                  {live
                    ? <span className="social-go">Follow <Icon name="external" /></span>
                    : <span className="social-soon">Not live yet</span>}
                </span>
              </>
            );

            /* an account that exists is a link; one that does not is a card
               that says so, rather than a button that only raises a toast */
            return live ? (
              <a
                className="social is-live"
                key={social.name}
                href={social.url}
                target="_blank"
                rel="noopener noreferrer"
              >
                {inner}
              </a>
            ) : (
              <div className="social" key={social.name}>{inner}</div>
            );
          })}
        </Reveal>
      </section>

      <section className="section-tight">
        <Reveal className="statement">
          <div className="rule" aria-hidden="true" />
          <h2>One rule: show your work.</h2>
          <p className="lead">
            Ask with the error message, answer with the reasoning. That is the whole code of conduct.
          </p>
        </Reveal>
      </section>
    </div>
  );
}
