import { EmptyState } from '@/components/ui/EmptyState';
import { Reveal } from '@/components/ui/Reveal';
import { usePageTitle } from '@/hooks/usePageTitle';

/** Nothing open yet, and the page says so plainly. */
export default function Challenges() {
  usePageTitle('Challenges');

  return (
    <div className="wrap">
      <header className="page-head section-head">
        <h1>Challenges are coming.</h1>
        <p className="lead">
          Nothing is open yet. The first challenges will be announced here and in the community groups,
          so stay tuned.
        </p>
      </header>

      <section className="section-tight">
        <Reveal>
          <EmptyState icon="challenge" title="No challenges yet">
            Once they open, every challenge will appear on this page with its dataset, its goal and a way
            to submit your answer.
          </EmptyState>
        </Reveal>
      </section>
    </div>
  );
}
