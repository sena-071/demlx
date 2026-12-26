import { useAuthExtra } from '@/data/authExtra';
import type { useTurnstile } from '@/hooks/useTurnstile';
import { consent as consentStore } from '@/services/consent';

/**
 * Cloudflare's own widget (never an imitation of it) where an account
 * form needs one, with a line under it only when something needs saying:
 * loading, retrying, blocked, or switched off in Cookie Settings.
 */
export function TurnstileCheck({ check, flagged }: { check: ReturnType<typeof useTurnstile>; flagged?: boolean }) {
  const t = useAuthExtra().check;
  if (!check.consent) {
    return (
      <div className="ts auth-ts ts-off" role="group" aria-label={t.label}>
        <p>{t.off}</p>
        <button type="button" className="auth-link auth-linkbtn" onClick={() => consentStore.set({ turnstile: true })}>{t.turnOn}</button>
      </div>
    );
  }
  const note = flagged && check.state !== 'passed' ? t.missing : ({
    off: '', shown: '', passed: '',
    loading: t.loading, expired: t.expired, retrying: t.retrying,
    failed: t.failed, setup: t.setup, unsupported: t.unsupported,
  } as const)[check.state];
  const bad = Boolean(flagged && check.state !== 'passed') || ['retrying', 'failed', 'setup', 'unsupported'].includes(check.state);
  return (
    <div className="ts auth-ts" role="group" aria-label={t.label}>
      <div className={`ts-slot${check.compact ? ' is-compact' : ''}`} ref={check.slot} />
      <p className={`ts-msg${bad ? ' is-bad' : ''}`} role="status" hidden={!note}>
        {note}
        {check.state === 'failed' || check.state === 'retrying' ? (
          <>{' '}<button type="button" className="auth-link auth-linkbtn" onClick={check.retry}>{t.retry}</button></>
        ) : null}
      </p>
    </div>
  );
}
