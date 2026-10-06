import { EmptyState } from './EmptyState';
import { Button } from './Button';

/** Shown when the content library cannot be read. */
export function ErrorState({ error, onRetry }: { error: Error; onRetry?: () => void }) {
  return (
    <div className="wrap" style={{ paddingTop: 48 }}>
      <EmptyState icon="alert" title="The course library did not load.">
        {error.message}
      </EmptyState>
      {onRetry ? (
        <div className="row" style={{ justifyContent: 'center', marginTop: 20 }}>
          <Button variant="quiet" onClick={onRetry}>Try again</Button>
        </div>
      ) : null}
    </div>
  );
}
