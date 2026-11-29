import { EmptyState } from '@/components/ui/EmptyState';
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

    </div>
  );
}
