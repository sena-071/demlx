import { Accordion } from '@/components/ui/Accordion';
import { Reveal } from '@/components/ui/Reveal';
import { FAQ } from '@/data/faq';

/** The questions that come up before anyone signs up, in one centred column. */
export function FaqSection() {
  return (
    <section className="section" id="faq">
      <div className="wrap">
        <Reveal className="section-head faq-head">
          <p className="spec">faq</p>
          <h2>What you're probably wondering</h2>
          <p className="lead">
            Short answers about how DEMLX works, what it costs and what you need
            in front of you before the first lesson.
          </p>
        </Reveal>

        <Reveal className="faq-body mt-l">
          <Accordion items={FAQ} defaultOpen={-1} />
        </Reveal>

        <Reveal className="faq-ask mt-xl">
          <h3>Have a different question? Still confused? Feel free to ask.</h3>
          <p>Every message reaches us, and every message gets an answer.</p>
          <a className="btn btn-primary" href="#contact">Ask us</a>
        </Reveal>

        <hr className="faq-rule" />
      </div>
    </section>
  );
}
