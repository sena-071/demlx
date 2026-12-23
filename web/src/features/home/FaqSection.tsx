import { Accordion } from '@/components/ui/Accordion';
import { Reveal } from '@/components/ui/Reveal';
import { useCopy, useLocale } from '@/hooks/useLocale';
import { FAQ } from '@/data/faq';

/** The questions that come up before anyone signs up, in one centred column.
    Anything else goes through the contact section just below. */
export function FaqSection() {
  const t = useCopy();
  const locale = useLocale();
  return (
    <section className="section" id="faq">
      <div className="wrap">
        <Reveal className="section-head faq-head">
          <p className="spec">{t.faq.spec}</p>
          <h2>{t.faq.head}</h2>
          <p className="lead">{t.faq.lead}</p>
        </Reveal>

        <Reveal className="faq-body mt-l">
          <Accordion items={FAQ[locale]} defaultOpen={-1} />
        </Reveal>

        <hr className="faq-rule" />
      </div>
    </section>
  );
}
