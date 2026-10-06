import { Link } from 'react-router-dom';
import { Brand } from '@/components/ui/Brand';
import { EmptyState } from '@/components/ui/EmptyState';
import { LinkButton } from '@/components/ui/Button';
import { usePageTitle } from '@/hooks/usePageTitle';
import { useSession } from '@/hooks/useSession';

/** Nothing at this address. */
export default function NotFound() {
  usePageTitle('Page not found');
  const session = useSession();

  return (
    <div className="auth">
      <Link className="btn-back" to="/">Back to home</Link>
      <div className="wrap" style={{ maxWidth: 560 }}>
        <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 26 }}>
          <Brand to="/" />
        </div>
        <EmptyState
          icon="info"
          title="There is nothing at this address."
          action={
            <LinkButton to={session ? '/path' : '/'}>
              {session ? 'Back to the path' : 'Back to home'}
            </LinkButton>
          }
        >
          The link may be out of date. Everything published is reachable from the path and the course library.
        </EmptyState>
      </div>
    </div>
  );
}
