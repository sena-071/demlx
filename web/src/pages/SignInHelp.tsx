import { Link } from 'react-router-dom';
import { LinkButton } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { useAuthCopy } from '@/data/auth';
import { usePageTitle } from '@/hooks/usePageTitle';

/**
 * Account recovery for a passwordless sign-in. There is no password to
 * forget, so there is no reset form; this page answers the three ways a
 * code-based sign-in actually goes wrong, and the last one (losing the
 * inbox) goes to a person, because the server has no address-change flow.
 * /forgot-password and /reset-password lead here.
 */
export default function SignInHelp() {
  const t = useAuthCopy();
  usePageTitle(t.help.title);

  return (
    <>
      <h1 className="auth-head">{t.help.head}</h1>
      <p className="auth-lead">{t.help.lead}</p>

      <dl className="auth-help">
        {t.help.items.map(item => (
          <div key={item.q}>
            <dt>{item.q}</dt>
            <dd>{item.a}</dd>
          </div>
        ))}
      </dl>

      <div className="auth-fields">
        <LinkButton to="/login" className="auth-submit" block>
          <span>{t.help.back}</span>
          <span className="auth-submit-go" aria-hidden="true"><Icon name="arrow" /></span>
        </LinkButton>
      </div>
      <div className="auth-foot">
        <p><Link className="auth-link" to="/#contact">{t.help.contact}</Link></p>
      </div>
    </>
  );
}
