import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { SOCIALS } from '@/data/socials';
import { useCopy } from '@/hooks/useLocale';

/* only accounts that exist get a link; the others in data/socials.ts are
   listed there as pending and are not shown here */
const LIVE = SOCIALS.filter(s => s.url);
const INSTAGRAM = LIVE.find(s => s.name === 'Instagram');

/**
 * Contact, laid out as before: the heading, one panel in the middle, and
 * the strip of ways to reach DEMLX beneath it.
 *
 * There is no contact endpoint yet, so the panel does not hold a form that
 * would only pretend to send. It names the one channel that is open and
 * opens it. When the backend accepts messages, the form returns here. No
 * email address is shown until a mailbox exists behind it.
 */
export function ContactSection() {
  const t = useCopy();
  return (
    <section className="section" id="contact">
      <div className="wrap">
        <Reveal className="section-head">
          <p className="spec">{t.contact.spec}</p>
          <h2>{t.contact.head}</h2>
          <p className="lead">{t.contact.lead}</p>
        </Reveal>

        {INSTAGRAM ? (
          <Reveal className="contact-channel mt-l">
            <span className="glyph contact-channel-glyph" aria-hidden="true"><Icon name="instagram" /></span>
            <div className="contact-channel-copy">
              <h3>{t.contact.channelHead}</h3>
              <p>{t.contact.channelBody}</p>
            </div>
            <a className="btn btn-primary" href={INSTAGRAM.url} target="_blank" rel="noopener noreferrer">
              {t.contact.channelCta} <Icon name="arrow" className="arr" />
            </a>
          </Reveal>
        ) : null}

        <Reveal className="contact-strip contact-strip-2 mt-xl">
          <div className="cstrip">
            <span className="contact-glyph"><Icon name="pin" /></span>
            <h4>{t.contact.locationCard}</h4>
            <p className="contact-value soft">{t.contact.location}</p>
          </div>

          <div className="cstrip">
            <span className="contact-glyph"><Icon name="nodes" /></span>
            <h4>{t.contact.socialCard}</h4>
            <ul className="social-row">
              {LIVE.map(s => (
                <li key={s.name}>
                  <a className="ibtn" href={s.url} target="_blank" rel="noopener noreferrer" aria-label={`DEMLX on ${s.name}`}>
                    <Icon name={s.icon} />
                  </a>
                </li>
              ))}
            </ul>
          </div>
        </Reveal>
      </div>
    </section>
  );
}
