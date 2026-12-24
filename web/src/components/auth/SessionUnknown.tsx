import { EmptyState } from '@/components/ui/EmptyState';
import { Button } from '@/components/ui/Button';
import { useAuthCopy } from '@/data/auth';
import { session } from '@/services/session';

/** The server could not say whether anyone is signed in. */
export default function SessionUnknown() {
  const t = useAuthCopy().problems;
  return (
    <div className="wrap" style={{ paddingTop: 72 }}>
      <EmptyState icon="alert" title={t.unknownHead}>{t.unknownLead}</EmptyState>
      <div className="row" style={{ justifyContent: 'center', marginTop: 20 }}>
        <Button variant="quiet" onClick={() => { void session.refresh(); }}>{t.retry}</Button>
      </div>
    </div>
  );
}
