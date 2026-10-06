import { LinkButton } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { ContactSection } from '@/features/home/ContactSection';
import { FaqSection } from '@/features/home/FaqSection';
import { RouteRail } from '@/features/home/RouteRail';
import { LessonFlow } from '@/features/home/LessonFlow';
import { StatStrip } from '@/features/home/StatStrip';
import { usePageTitle } from '@/hooks/usePageTitle';

/** The public landing page: the headline, the route, the tracks, how a
    lesson works, what DEMLX is, sponsors, the questions people ask and contact. */
export default function Home() {
  usePageTitle('Home');

  return (
    <>
      <section className="hero hero-public">
        <div className="hero-inner">
          <Reveal className="hero-copy">
            <h1 className="display-hero">
              From Zero to <span className="red">Data Engineering</span> and <span className="red">Machine Learning</span>
            </h1>
            <p className="lead">
              One ordered path through Python, SQL, pipelines and machine learning. Plain language,
              the right order, and something to build at every step.
            </p>
            <div className="hero-cta">
              <LinkButton to="/login" size="lg">
                Start learning <Icon name="arrow" className="arr" />
              </LinkButton>
            </div>
          </Reveal>
        </div>
      </section>

      <section className="section">
        <div className="wrap">
          <Reveal className="section-head">
            <h2>Built for people who are starting from nothing.</h2>
            <p className="lead">
              The whole path covers three things: the data work, the models built on top of it, and
              the proof that you can do both.
            </p>
          </Reveal>

          <Reveal className="pillars mt-l">
            <article className="pillar">
              <span className="pillar-glyph"><Icon name="database" /></span>
              <h3>Data engineering</h3>
              <p>Collect it, clean it, move it, schedule it. The unglamorous work that every model quietly depends on.</p>
            </article>
            <article className="pillar">
              <span className="pillar-glyph"><Icon name="brain" /></span>
              <h3>Machine learning</h3>
              <p>Features, models, evaluation. How to build something that predicts, and how to tell whether it is any good.</p>
            </article>
            <article className="pillar">
              <span className="pillar-glyph"><Icon name="target" /></span>
              <h3>Practice and proof</h3>
              <p>Exercises, quizzes, challenges and track assessments, so progress is measured rather than assumed.</p>
            </article>
          </Reveal>
        </div>
      </section>

      <RouteRail />

      <section className="section-tight">
        <div className="wrap"><StatStrip /></div>
      </section>

      <section className="section">
        <div className="wrap">
          <Reveal className="section-head">
            <h2>One descent, two ways down.</h2>
            <p className="lead">
              Begin with the data itself, or with the models built on top of it. Both start from the
              same foundations, and both end with something running.
            </p>
          </Reveal>

          <Reveal className="tracks-split mt-l">
            <div className="track-half">
              <p className="num">track 01</p>
              <h3>Data Engineering</h3>
              <p>Move data from messy sources into clean, tested tables other people can trust, then make it run on a
                schedule without you.</p>
              <ul className="track-points">
                <li><Icon name="check" /><span>Python and SQL from the first line</span></li>
                <li><Icon name="check" /><span>Cleaning, modelling and testing real data</span></li>
                <li><Icon name="check" /><span>Pipelines that run unattended</span></li>
              </ul>
            </div>
            <div className="track-half">
              <p className="num">track 02</p>
              <h3>Machine Learning</h3>
              <p>Turn those tables into models that predict, and learn to judge them honestly before anyone else has
                to rely on them.</p>
              <ul className="track-points">
                <li><Icon name="check" /><span>The statistics you actually use</span></li>
                <li><Icon name="check" /><span>Core algorithms, explained with code</span></li>
                <li><Icon name="check" /><span>Training, evaluating and shipping a model</span></li>
              </ul>
            </div>
          </Reveal>
        </div>
      </section>

      <LessonFlow />

      {/* What DEMLX is: four cards, nothing more. */}
      <section className="section" id="about">
        <div className="wrap">
          <Reveal className="section-head">
            <h2>About DEMLX</h2>
            <p className="lead">
              Mauritania’s first school for data engineering and machine learning.
            </p>
          </Reveal>

          <Reveal className="about-grid mt-l">
              <article className="about-card">
                <span className="about-glyph" aria-hidden="true"><Icon name="path" /></span>
                <div>
                  <b>Two tracks</b>
                  <p>Data engineering and machine learning, in one order.</p>
                </div>
              </article>
              <article className="about-card">
                <span className="about-glyph" aria-hidden="true"><Icon name="pin" /></span>
                <div>
                  <b>First in Mauritania</b>
                  <p>Built in Nouakchott, open to anyone with a connection.</p>
                </div>
              </article>
              <article className="about-card">
                <span className="about-glyph" aria-hidden="true"><Icon name="code" /></span>
                <div>
                  <b>Built, not watched</b>
                  <p>Exercises, quizzes and assessments. No videos to sit through.</p>
                </div>
              </article>
              <article className="about-card">
                <span className="about-glyph" aria-hidden="true"><Icon name="spark" /></span>
                <div>
                  <b>Free to start</b>
                  <p>No prerequisites, and your progress saved as you go.</p>
                </div>
              </article>
          </Reveal>
        </div>
      </section>

      <section className="section" id="sponsors">
        <div className="wrap">
          <Reveal as="article" className="sponsor-one">
            <p className="spec">sponsors</p>
            <h2 className="mt-m">Support the next generation of tech talent</h2>
            <a className="btn btn-primary btn-lg" href="#contact">
              Become a sponsor <Icon name="arrow" className="arr" />
            </a>
          </Reveal>
        </div>
      </section>

      <FaqSection />

      <ContactSection />
    </>
  );
}
