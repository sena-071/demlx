import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { useSiteCopy } from '@/data/siteCopy';
import { consent, useConsent } from '@/services/consent';

/**
 * Cookie settings: what DEMLX keeps or loads, and the one thing that is
 * optional (Google reCAPTCHA on the contact form). A native modal dialog,
 * so focus moves into it, Tab stays inside, Escape closes it; on close,
 * focus goes back to the control that opened it. Loaded on demand.
 */
export default function CookieSettings({ onClose }: { onClose: () => void }) {
  const k = useSiteCopy().cookies;
  const saved = useConsent();
  const [captcha, setCaptcha] = useState(saved.recaptcha);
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

  const done = (recaptcha: boolean) => {
    consent.set({ recaptcha });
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
          <div><h3 id="cookie-captcha">{k.captchaHead}</h3><p>{k.captchaBody}</p></div>
          <label className="switch">
            <input
              type="checkbox" role="switch" checked={captcha}
              aria-label={k.captchaToggle} aria-describedby="cookie-captcha"
              onChange={e => setCaptcha(e.target.checked)}
            />
            <i aria-hidden="true" />
          </label>
        </li>
      </ul>

      <p className="cookie-policy"><Link to="/privacy" onClick={onClose}>{k.policy}</Link></p>

      <div className="cookie-acts">
        <Button variant="ghost" onClick={() => done(false)}>{k.reject}</Button>
        <Button variant="ghost" onClick={() => done(captcha)}>{k.save}</Button>
        <Button onClick={() => done(true)}>{k.accept}</Button>
      </div>
    </dialog>
  );
}
