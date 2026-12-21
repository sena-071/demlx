import { LinkButton } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { SOCIALS } from '@/data/socials';
import { useLanding } from '@/hooks/useLanding';

const INSTAGRAM = SOCIALS.find(social => social.name === 'Instagram')?.url;

/**
 * The one channel that works today, stated as such.
 *
 * [BACKEND] There is no contact endpoint in api/docs/contract.md, and the
 * demlx.com domain does not resolve, so this offers neither a form nor an
 * address. Add them here once a message can really be delivered.
 */
export function ContactSection() {
  const t = useLanding().contact;
  return (
    <section className="lp-section lp-contact-section" id="contact">
      <div className="lp-wrap lp-contact">
        <div>
          <h2>{t.head}</h2>
          <p>{t.body}</p>
          {INSTAGRAM ? (
            <LinkButton to={INSTAGRAM} external variant="ghost" size="lg">
              <Icon name="instagram" /> {t.cta}
            </LinkButton>
          ) : null}
        </div>
        <div id="sponsors">
          <h3>{t.sponsorsHead}</h3>
          <p>{t.sponsorsBody}</p>
        </div>
      </div>
    </section>
  );
}
