import { Accordion } from '@/components/ui/Accordion';
import { FAQ } from '@/data/faq';
import { useLanding } from '@/hooks/useLanding';
import { useLocale } from '@/hooks/useLocale';

/** The questions that come up before anyone signs up. */
export function FaqSection() {
  const t = useLanding().faq;
  const locale = useLocale();
  return (
    <section className="lp-section" id="faq">
      <div className="lp-wrap lp-faq">
        <header className="lp-head">
          <h2>{t.head}</h2>
          <p>{t.lead}</p>
        </header>
        <Accordion items={FAQ[locale]} defaultOpen={-1} />
      </div>
    </section>
  );
}
