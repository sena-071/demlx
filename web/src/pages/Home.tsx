import { useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { LinkButton } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { ContactSection } from '@/features/home/ContactSection';
import { FaqSection } from '@/features/home/FaqSection';
import { HeroBackdrop } from '@/features/home/HeroBackdrop';
import { HeroStage } from '@/features/home/HeroStage';
import { RouteRail } from '@/features/home/RouteRail';
import { LessonFlow } from '@/features/home/LessonFlow';
import { StatStrip } from '@/features/home/StatStrip';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useCopy } from '@/hooks/useLocale';

/* The headline, word by word, so it can appear one word at a time
   (hero-stage.css). The words keep the ordinary spaces between them, so
   wrapping, Arabic shaping and screen readers are unaffected; each carries
   its place in the line as --w. Each word takes RISE_MS to come into focus;
   the gap between words (--ws) is set from their number, so the words set
   off within about a second in every language (80-115ms apart). A red word
   starts its glow GLOW_DELAY after it starts to rise, as it comes into
   focus; `ends` is when the last one has settled. */
const RISE_MS = 950;
const GLOW_DELAY = 300;
const GLOW_MS = 1900;
function headline(a: string, b: string, and: string, c: string) {
  let n = 0;
  const words = (text: string) => text.split(/\s+/).filter(Boolean).map((word, i, all) => (
    <span key={`${n}-${word}`}>
      <span className="hw" style={{ ['--w' as string]: n++ }}>{word}</span>
      {i < all.length - 1 ? ' ' : null}
    </span>
  ));
  const nodes = (
    <>
      {words(a)} <span className="red">{words(b)}</span> {words(and)}{' '}
      <span className="red">{words(c)}</span>
    </>
  );
  const gap = Math.round(Math.min(115, Math.max(80, 1000 / Math.max(1, n - 1))));
  return { nodes, gap, ends: (n - 1) * gap + Math.max(RISE_MS, GLOW_DELAY + GLOW_MS) };
}

/* The title's entrance plays once per page load, and only when that load
   opens on the home page (a first visit or a reload): returning to the
   page within the app, or arriving from another page, shows it at once. */
const homePath = (p: string) => p.replace(/\/+$/, '');
let entrance = typeof window !== 'undefined'
  && homePath(window.location.pathname) === homePath(import.meta.env.BASE_URL);

/** The public landing page: the headline, the route, how a lesson works,
    what DEMLX is, sponsors, pricing, the questions people ask and contact. */
export default function Home() {
  usePageTitle('Home');
  const t = useCopy();
  const { hash } = useLocation();
  const title = headline(t.hero.a, t.hero.b, t.hero.and, t.hero.c);
  // the class marks the entrance while it plays and is dropped once every
  // word is in and the red words' glow has settled (each animation's last
  // frame is the words' natural state, so nothing moves): whatever happens
  // later, the page never shows it again
  const [enter, setEnter] = useState(entrance);
  const ends = title.ends;
  useEffect(() => {
    entrance = false;
    if (!enter) return;
    const done = window.setTimeout(() => setEnter(false), ends + 150);
    return () => window.clearTimeout(done);
  }, [enter, ends]);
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
      <section className={`hero hero-public${enter ? ' hero-enter' : ''}`}>
        {/* the aurora behind the copy: strong on phones, faint behind the 3D scene elsewhere */}
        <HeroBackdrop />
        <div className="hero-inner">
          {/* not a Reveal: the headline, lead and button are on screen and
              usable from the first paint; only the title's words appear */}
          <div className="hero-copy">
            <h1
              className="display-hero"
              style={{
                ['--ws' as string]: `${title.gap}ms`, ['--rise' as string]: `${RISE_MS}ms`,
                ['--glow' as string]: `${GLOW_MS}ms`, ['--glow-at' as string]: `${GLOW_DELAY}ms`,
              }}
            >
              {title.nodes}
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

      {/* About: one statement, set on the page itself, and four facts.
          Everything here is something the tracks, lesson-shape and pillars
          sections do NOT already say. */}
      <section className="section" id="about">
        <div className="wrap">
          <Reveal className="section-head">
            <p className="spec">{t.eyebrows.about}</p>
            <h2>{t.about.head}</h2>
          </Reveal>

          <Reveal className="about-split mt-l">
            <p className="about-lede">{t.about.body}</p>
            <ul className="about-facts">
              {t.about.facts.map(fact => (
                <li key={fact.t}>
                  <b>{fact.t}</b>
                  <span>{fact.p}</span>
                </li>
              ))}
            </ul>
          </Reveal>
        </div>
      </section>

      <section className="section-tight" id="sponsors">
        <div className="wrap">
          {/* on the page itself: no panel, no badge, the line and the action */}
          <Reveal className="sponsor-one">
            <p className="spec">{t.sponsors.spec}</p>
            <h2 className="mt-m">{t.sponsors.head}</h2>
            <a className="btn btn-primary" href="#contact">
              {t.sponsors.cta} <Icon name="arrow" className="arr" />
            </a>
          </Reveal>
        </div>
      </section>

      {/* Pricing: a promise only. No prices, plans or checkout until the owner
          decides them; the three points are a proposal awaiting the owner's
          approval (data/locale.ts, pricing) */}
      <section className="section-tight pricing" id="pricing" aria-labelledby="pricing-head">
        <div className="wrap">
          <Reveal className="section-head pricing-head">
            <p className="spec">{t.pricing.spec}</p>
            <h2 id="pricing-head">{t.pricing.head}</h2>
            <p className="lead">{t.pricing.body}</p>
          </Reveal>
          <Reveal as="ul" className="pricing-points mt-l">
            {t.pricing.points.map(point => (
              <li key={point.t}>
                <b>{point.t}</b>
                <span>{point.p}</span>
              </li>
            ))}
          </Reveal>
        </div>
      </section>

      <FaqSection />

      <ContactSection />
    </div>
  );
}
