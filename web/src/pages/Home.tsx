import { useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import { LinkButton } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { ContactSection } from '@/features/home/ContactSection';
import { FaqSection } from '@/features/home/FaqSection';
import { HeroStage } from '@/features/home/HeroStage';
import { RouteRail } from '@/features/home/RouteRail';
import { LessonFlow } from '@/features/home/LessonFlow';
import { StatStrip } from '@/features/home/StatStrip';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useCopy } from '@/hooks/useLocale';

/* The headline, word by word, so it can rise one word at a time (a CSS
   animation that starts on first paint; hero-stage.css). The words keep
   the ordinary spaces between them, so wrapping and screen readers are
   unaffected; each carries its place in the line as --w. */
function headline(a: string, b: string, and: string, c: string) {
  let n = 0;
  const words = (text: string) => text.split(/\s+/).filter(Boolean).map((word, i, all) => (
    <span key={`${n}-${word}`}>
      <span className="hw" style={{ ['--w' as string]: n++ }}>{word}</span>
      {i < all.length - 1 ? ' ' : null}
    </span>
  ));
  return (
    <>
      {words(a)} <span className="red">{words(b)}</span> {words(and)}{' '}
      <span className="red">{words(c)}</span>
    </>
  );
}

/** The public landing page: the headline, the route, how a lesson works,
    what DEMLX is, sponsors, the questions people ask and contact. */
export default function Home() {
  usePageTitle('Home');
  const t = useCopy();
  const { hash } = useLocation();
  // arriving from another page on a link such as /#contact: go straight to
  // that section once it is in the page (a jump, not the smooth scroll the
  // page uses within itself, which would run through the whole page first)
  useEffect(() => {
    if (!hash) return;
    const id = decodeURIComponent(hash.slice(1));
    const frame = requestAnimationFrame(() => document.getElementById(id)?.scrollIntoView({ block: 'start', behavior: 'instant' }));
    return () => cancelAnimationFrame(frame);
  }, [hash]);

  return (
    <div className="home">
      <section className="hero hero-public">
        <div className="hero-inner">
          {/* not a Reveal: the headline, lead and button are on screen and
              usable from the first paint; only the title's words rise */}
          <div className="hero-copy">
            <h1 className="display-hero">
              {headline(t.hero.a, t.hero.b, t.hero.and, t.hero.c)}
            </h1>
            <p className="lead">{t.hero.lead}</p>
            <div className="hero-cta">
              <LinkButton to="/login" size="lg">
                {t.hero.cta} <Icon name="arrow" className="arr" />
              </LinkButton>
            </div>
          </div>
          <HeroStage />
        </div>
      </section>

      <section className="section">
        <div className="wrap">
          <Reveal className="section-head">
            <p className="spec">{t.eyebrows.pillars}</p>
            <h2>{t.pillars.head}</h2>
            <p className="lead">{t.pillars.lead}</p>
          </Reveal>

          <Reveal className="pillars mt-l">
            {t.pillars.items.map((item, i) => (
              <article className="pillar" key={item.t}>
                <span className="pillar-glyph" aria-hidden="true">
                  <Icon name={(['database', 'brain', 'target'] as const)[i]} />
                </span>
                <h3>{item.t}</h3>
                <p>{item.p}</p>
              </article>
            ))}
          </Reveal>
        </div>
      </section>

      <RouteRail />

      <section className="section-tight">
        <div className="wrap"><StatStrip /></div>
      </section>

      <LessonFlow />

      {/* About: a statement and four facts. Everything here is something the
          tracks, lesson-shape and pillars sections do NOT already say - no
          restating the path, the format or the subjects. */}
      <section className="section" id="about">
        <div className="wrap">
          <Reveal className="section-head">
            <p className="spec">{t.eyebrows.about}</p>
            <h2>{t.about.head}</h2>
          </Reveal>

          <Reveal className="about-split mt-l">
            <ul className="about-facts">
              {t.about.facts.map(fact => (
                <li key={fact.t}>
                  <b>{fact.t}</b>
                  <span>{fact.p}</span>
                </li>
              ))}
            </ul>

            <div className="about-text">
              <span className="about-tile" aria-hidden="true"><Icon name="school" className="about-mark" /></span>
              <p>{t.about.body}</p>
            </div>
          </Reveal>
        </div>
      </section>

      <section className="section" id="sponsors">
        <div className="wrap">
          <Reveal as="article" className="sponsor-one">
            {/* a rocket - launching the next generation - lit from behind; it
                lifts a little now and then */}
            <span className="sponsor-glyph glyph" aria-hidden="true"><Icon name="launch" /></span>
            <p className="spec">{t.sponsors.spec}</p>
            <h2 className="mt-m">{t.sponsors.head}</h2>
            <a className="btn btn-primary" href="#contact">
              {t.sponsors.cta} <Icon name="arrow" className="arr" />
            </a>
          </Reveal>
        </div>
      </section>

      <FaqSection />

      <ContactSection />
    </div>
  );
}
