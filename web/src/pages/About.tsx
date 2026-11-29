import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { StatStrip } from '@/features/home/StatStrip';
import { usePageTitle } from '@/hooks/usePageTitle';

/** What DEMLX is, who it is for, and how it teaches. */
export default function About() {
  usePageTitle('About');

  return (
    <div className="wrap">
      <header className="page-head section-head">
        <h1>We teach the work, not the buzzwords.</h1>
        <p className="lead">
          DEMLX is a learning platform for data engineering and machine learning, built on one rule:
          you learn this by building it, one step at a time.
        </p>
      </header>

      <Reveal as="section" className="first-panel">
        <h2>Nobody had built this here before.</h2>
        <p className="lead mt-m">
          Learning data work locally meant piecing together foreign courses, scattered videos and forum
          threads, most of it written for someone else&apos;s context. DEMLX is the first Mauritanian
          platform dedicated to data engineering and machine learning: one structured path, written from
          scratch, open to anyone with a connection.
        </p>
        <div className="first-facts mt-l">
          <div><span className="spec">based in</span><b>Nouakchott, Mauritania</b></div>
          <div><span className="spec">languages</span><b>English, French and Arabic</b></div>
          <div><span className="spec">price</span><b>Free trial, then paid</b></div>
        </div>
      </Reveal>

      <section className="section">
        <Reveal className="section-head">
          <h2>Two subjects, one continuous path.</h2>
          <p className="lead">
            Data engineering makes data trustworthy. Machine learning makes it useful. DEMLX covers both,
            in the order the work actually happens.
          </p>
        </Reveal>

        <Reveal className="tracks-split mt-l">
          <div className="track-half">
            <p className="num">track 01</p>
            <h3>Data Engineering</h3>
            <p>Reading messy files and APIs, cleaning and modelling the data, writing SQL that other people
              can rely on, and scheduling the whole thing so it runs without you.</p>
          </div>
          <div className="track-half">
            <p className="num">track 02</p>
            <h3>Machine Learning</h3>
            <p>The statistics you genuinely use, the core algorithms explained with code, and how to train,
              evaluate and ship a model without fooling yourself about its results.</p>
          </div>
        </Reveal>
      </section>

      <section className="section-tight">
        <Reveal className="section-head">
          <h2>Read it, see it, write it, check it.</h2>
          <p className="lead">
            Every lesson follows the same four moves, so the format never gets in the way of the subject.
          </p>
        </Reveal>

        <Reveal className="grid g-2 mt-l" style={{ alignItems: 'start' }}>
          <div className="card card-pad">
            <h3>Practical exercises</h3>
            <p className="body mt-s">
              Each lesson ends with an exercise: instructions, starter code, a hint when you want one, and
              the expected output to check yourself against. You write the code yourself, on your own
              machine or in the editor on the page.
            </p>
            <p className="body mt-m">
              The tools are the ordinary ones a data team uses, so the work you do here is the work you
              would do in a job.
            </p>
          </div>
          <div className="card card-pad">
            <h3>Checks that mean something</h3>
            <ul className="track-points" style={{ marginTop: 14 }}>
              <li><Icon name="check" /><span><b>Quizzes</b> close each module, with an explanation behind every answer.</span></li>
              <li><Icon name="check" /><span><b>Track assessments</b> pull questions from the whole track, so nothing is memorised in order.</span></li>
              <li><Icon name="check" /><span><b>Challenges</b> give you a messy problem and let you decide how to solve it.</span></li>
              <li><Icon name="check" /><span><b>Progress</b> is recorded as you go, course by course.</span></li>
            </ul>
          </div>
        </Reveal>
      </section>

      <section className="section-tight">
        <StatStrip />
      </section>

      <section className="section">
        <Reveal className="section-head">
          <h2>Anyone willing to build something.</h2>
        </Reveal>
        <Reveal className="pillars mt-l">
          <article className="pillar">
            <span className="pillar-glyph"><Icon name="spark" /></span>
            <h3>Complete beginners</h3>
            <p>The first course starts at the first line of Python. No prior programming, no computer science degree.</p>
          </article>
          <article className="pillar">
            <span className="pillar-glyph"><Icon name="path" /></span>
            <h3>Career switchers</h3>
            <p>People coming from another field who need a clear order to follow, not a pile of bookmarked tutorials.</p>
          </article>
          <article className="pillar">
            <span className="pillar-glyph"><Icon name="code" /></span>
            <h3>Developers and students</h3>
            <p>Those who can already code and want the data side: pipelines, warehouses, models and evaluation.</p>
          </article>
        </Reveal>
      </section>

      <section className="section">
        <Reveal className="statement">
          <div className="rule" aria-hidden="true" />
          <h2>Nothing here is watched. All of it is built.</h2>
          <p className="lead">
            The point is not a certificate. It is understanding you can show, in work you did yourself.
          </p>
        </Reveal>
      </section>
    </div>
  );
}
