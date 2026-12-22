import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { useSiteCopy } from '@/data/siteCopy';
import { consent, useConsent } from '@/services/consent';

/**
 * Cookie Settings: what DEMLX keeps or loads, and the one thing a visitor
 * can switch off (Cloudflare Turnstile, the human check on the contact
 * form; on unless turned off, and without it the form cannot send). A
 * native modal dialog,
 * so focus moves into it, Tab stays inside, Escape closes it; on close,
 * focus goes back to the control that opened it. Loaded on demand.
 */
export default function CookieSettings({ onClose }: { onClose: () => void }) {
  const k = useSiteCopy().cookies;
  const saved = useConsent();
  const [check, setCheck] = useState(saved.turnstile);
  const dialog = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const d = dialog.current;
    const opener = document.activeElement as HTMLElement | null;
    if (d && !d.open) d.showModal();
    return () => {
      if (d?.open) d.close();
      opener?.focus?.();
    };
  }, []);

  const done = (turnstile: boolean) => {
    consent.set({ turnstile });
    onClose();
  };

  return (
    <dialog ref={dialog} className="cookie-dialog" aria-labelledby="cookie-title" onClose={onClose}>
      <div className="cookie-head">
        <h2 id="cookie-title">{k.title}</h2>
        <button type="button" className="icon-btn" aria-label={k.close} onClick={onClose}><Icon name="close" /></button>
      </div>
      <p className="cookie-intro">{k.intro}</p>

      <ul className="cookie-list">
        <li>
          <div><h3>{k.necessaryHead}</h3><p>{k.necessaryBody}</p></div>
          <span className="cookie-on">{k.on}</span>
        </li>
        <li>
          <div><h3>{k.fontsHead}</h3><p>{k.fontsBody}</p></div>
          <span className="cookie-on">{k.on}</span>
        </li>
        <li>
          <div><h3 id="cookie-check">{k.checkHead}</h3><p id="cookie-check-body">{k.checkBody}</p></div>
          <label className="switch">
            <input
              type="checkbox" role="switch" checked={check}
              aria-label={k.checkToggle} aria-describedby="cookie-check-body"
              onChange={e => setCheck(e.target.checked)}
            />
            <i aria-hidden="true" />
          </label>
        </li>
      </ul>

      <p className="cookie-policy"><Link to="/privacy" onClick={onClose}>{k.policy}</Link></p>

      <div className="cookie-acts">
        <Button variant="ghost" onClick={() => done(false)}>{k.reject}</Button>
        <Button variant="ghost" onClick={() => done(check)}>{k.save}</Button>
        <Button onClick={() => done(true)}>{k.accept}</Button>
      </div>
    </dialog>
  );
}
