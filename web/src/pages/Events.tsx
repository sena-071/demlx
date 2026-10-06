import { EmptyState } from '@/components/ui/EmptyState';
import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { usePageTitle } from '@/hooks/usePageTitle';

/** Nothing scheduled yet, and the page says so plainly. */
export default function Events() {
  usePageTitle('Events');

  return (
    <div className="wrap">
      <header className="page-head section-head">
        <h1>Events are coming.</h1>
        <p className="lead">
          Nothing is scheduled yet. The first dates will be announced here and in the community groups,
          so stay tuned.
        </p>
      </header>

      <section className="section-tight">
        <Reveal>
          <EmptyState icon="events" title="No events scheduled">
            Once the calendar opens, every session will appear on this page with its date, its topic and
            a way to join.
          </EmptyState>
        </Reveal>
      </section>

      <section className="section-tight">
        <Reveal className="section-head">
          <h2>What they will feel like.</h2>
          <p className="lead">Informal, hands-on and short. Bring a laptop, leave with something that runs.</p>
        </Reveal>

        <Reveal className="pillars mt-l">
          <article className="pillar">
            <span className="pillar-glyph"><Icon name="terminal" /></span>
            <h3>Build sessions</h3>
            <p>One problem, one evening, everyone typing. We start from an empty file and finish with a working pipeline or model.</p>
          </article>
          <article className="pillar">
            <span className="pillar-glyph"><Icon name="challenge" /></span>
            <h3>Challenge nights</h3>
            <p>A dataset drops, the clock starts, and the room compares approaches when it stops. Loud, competitive, friendly.</p>
          </article>
          <article className="pillar">
            <span className="pillar-glyph"><Icon name="users" /></span>
            <h3>Open meetups</h3>
            <p>Someone shows what they built and how it broke, then the questions take over. No slides required.</p>
          </article>
        </Reveal>
      </section>
    </div>
  );
}
