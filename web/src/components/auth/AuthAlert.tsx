import { forwardRef } from 'react';
import type { ReactNode } from 'react';
import { Icon } from '@/components/ui/Icon';

type Tone = 'error' | 'info' | 'ok';

interface AuthAlertProps {
  tone?: Tone;
  children: ReactNode;
  /** a request ID or similar, set apart in small print */
  detail?: ReactNode;
  actions?: ReactNode;
}

/**
 * One message about the form as a whole: what the server said, or what
 * the page can and cannot do. Errors are announced at once (role=alert),
 * everything else politely. It can take focus, so a page can move the
 * reader to it after a failed request.
 */
export const AuthAlert = forwardRef<HTMLDivElement, AuthAlertProps>(function AuthAlert(
  { tone = 'error', children, detail, actions }, ref,
) {
  return (
    <div ref={ref} className={`auth-alert is-${tone}`} role={tone === 'error' ? 'alert' : 'status'} tabIndex={-1}>
      <Icon name={tone === 'error' ? 'alert' : tone === 'ok' ? 'ok' : 'info'} />
      <div className="auth-alert-body">
        <p>{children}</p>
        {detail ? <p className="auth-alert-detail">{detail}</p> : null}
        {actions ? <div className="auth-alert-actions">{actions}</div> : null}
      </div>
    </div>
  );
});
