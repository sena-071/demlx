import { Icon } from '@/components/ui/Icon';
import { fill } from '@/data/auth';
import { useAuthExtra } from '@/data/authExtra';
import { PASSWORD_MIN, passwordRules } from '@/services/auth';

/**
 * The password rule, ticked off while the learner types: quiet grey until
 * met, then a check. Read out with the field (aria-describedby on the
 * input points here), never announced on every key.
 */
export function PasswordRules({ id, password, email }: { id: string; password: string; email: string }) {
  const t = useAuthExtra().password;
  const met = passwordRules(password, email);
  const rules = [
    { ok: met.length, text: fill(t.ruleLength, { n: PASSWORD_MIN }) },
    { ok: met.notEmail, text: t.ruleEmail },
  ];
  return (
    <div className="auth-rules" id={id}>
      <span className="sr">{t.rulesLabel}</span>
      <ul>
        {rules.map(r => (
          <li key={r.text} className={r.ok ? 'is-met' : undefined}>
            <span className="auth-rule-mark" aria-hidden="true">{r.ok ? <Icon name="check" /> : null}</span>
            <span>{r.text}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
