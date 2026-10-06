import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { FieldError, FormAlert } from '@/components/ui/Field';
import { useToast } from '@/app/ToastProvider';
import { isEmail } from '@/lib/format';

type FieldName = 'name' | 'email' | 'message';

const VALIDATORS: Record<FieldName, (value: string) => boolean> = {
  name: v => v.trim().length >= 2,
  email: v => isEmail(v),
  message: v => v.trim().length >= 10,
};

const MESSAGES: Record<FieldName, string> = {
  name: 'Tell us who you are.',
  email: 'Enter a valid email address.',
  message: 'A little more detail, please.',
};

/**
 * The contact form, centred, with the ways to reach DEMLX in a strip
 * beneath it. Nothing is sent yet: the submit is simulated until the
 * backend exists, which the success state says plainly.
 */
export function ContactSection() {
  const toast = useToast();
  const [values, setValues] = useState<Record<FieldName, string>>({ name: '', email: '', message: '' });
  const [errors, setErrors] = useState<Partial<Record<FieldName, boolean>>>({});
  const [alert, setAlert] = useState(false);
  const [sending, setSending] = useState(false);
  const [sent, setSent] = useState(false);

  const set = (field: FieldName, value: string) => {
    setValues(v => ({ ...v, [field]: value }));
    // clear an error as soon as it is fixed, never while first typing
    if (errors[field] && VALIDATORS[field](value)) setErrors(e => ({ ...e, [field]: false }));
  };

  const leave = (field: FieldName) => {
    if (!values[field].trim()) { setErrors(e => ({ ...e, [field]: false })); return; }
    setErrors(e => ({ ...e, [field]: !VALIDATORS[field](values[field]) }));
  };

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    const next: Partial<Record<FieldName, boolean>> = {};
    (Object.keys(VALIDATORS) as FieldName[]).forEach(f => { next[f] = !VALIDATORS[f](values[f]); });
    setErrors(next);
    if (Object.values(next).some(Boolean)) {
      setAlert(true);
      return;
    }
    setAlert(false);
    setSending(true);
    window.setTimeout(() => {
      setSending(false);
      setSent(true);
      toast('Thanks. Your message is queued.');
    }, 900);
  };

  return (
    <section className="section" id="contact">
      <div className="wrap">
        <Reveal className="section-head">
          <p className="spec">contact</p>
          <h2>Reach out to us</h2>
          <p className="lead">Have a question or an idea? Drop us a message.</p>
        </Reveal>

        <div className="contact-body mt-l">
          {sent ? (
            <div className="contact-form contact-bare">
              <div className="sent">
                <span className="sent-glyph"><Icon name="check" /></span>
                <h3>Message sent</h3>
                <p className="lead" style={{ textAlign: 'center' }}>
                  We reply within two working days. In this preview the message is not delivered yet,
                  it will be once the backend is connected.
                </p>
                <Button className="mt-l" variant="quiet" onClick={() => {
                  setSent(false);
                  setValues({ name: '', email: '', message: '' });
                }}>
                  Write another
                </Button>
              </div>
            </div>
          ) : (
            <form className="contact-form contact-bare reveal in done" noValidate onSubmit={submit}>
              <FormAlert show={alert} title="Almost.">Check the highlighted fields and send again.</FormAlert>

              <div className="two-up">
                <label className="field">
                  <span className="label">Your name</span>
                  <input
                    className="input" id="c-name" type="text" name="name" autoComplete="name"
                    placeholder="Your name" required minLength={2}
                    value={values.name}
                    aria-invalid={errors.name ? true : undefined}
                    onChange={e => set('name', e.target.value)}
                    onBlur={() => leave('name')}
                  />
                  <FieldError show={Boolean(errors.name)}>{MESSAGES.name}</FieldError>
                </label>

                <label className="field">
                  <span className="label">Email</span>
                  <input
                    className="input" id="c-email" type="email" name="email" autoComplete="email"
                    inputMode="email" placeholder="Your email" required
                    value={values.email}
                    aria-invalid={errors.email ? true : undefined}
                    onChange={e => set('email', e.target.value)}
                    onBlur={() => leave('email')}
                  />
                  <FieldError show={Boolean(errors.email)}>{MESSAGES.email}</FieldError>
                </label>
              </div>

              <label className="field">
                <span className="label">Message</span>
                <textarea
                  className="textarea" id="c-message" name="message" rows={6}
                  placeholder="What's on your mind" required minLength={10}
                  value={values.message}
                  aria-invalid={errors.message ? true : undefined}
                  onChange={e => set('message', e.target.value)}
                  onBlur={() => leave('message')}
                />
                <FieldError show={Boolean(errors.message)}>{MESSAGES.message}</FieldError>
              </label>

              <div className="row-between mt-l">
                <p className="spec">we reply within two working days</p>
                <Button type="submit" id="c-submit" loading={sending} disabled={sending}>
                  Send message <Icon name="send" />
                </Button>
              </div>
            </form>
          )}
        </div>

        <Reveal className="contact-strip mt-xl">
          <div className="cstrip">
            <span className="contact-glyph"><Icon name="mail" /></span>
            <h4>Email</h4>
            <a className="contact-value soft" href="mailto:contact@demlx.com">contact@demlx.com</a>
          </div>

          <div className="cstrip">
            <span className="contact-glyph"><Icon name="pin" /></span>
            <h4>Location</h4>
            <p className="contact-value soft">Nouakchott, Mauritania</p>
          </div>

          <div className="cstrip">
            <span className="contact-glyph"><Icon name="nodes" /></span>
            <h4>Follow DEMLX on socials</h4>
            <ul className="social-row">
              <li><a className="ibtn" href="#contact" aria-label="DEMLX on LinkedIn"><Icon name="linkedin" /></a></li>
              <li>
                <a className="ibtn" href="https://www.instagram.com/del_xm" target="_blank" rel="noopener noreferrer" aria-label="DEMLX on Instagram">
                  <Icon name="instagram" />
                </a>
              </li>
              <li><Link className="ibtn" to="/overview" aria-label="DEMLX on Discord"><Icon name="discord" /></Link></li>
              <li><Link className="ibtn" to="/overview" aria-label="DEMLX on WhatsApp"><Icon name="whatsapp" /></Link></li>
              <li><a className="ibtn" href="#contact" aria-label="DEMLX on TikTok"><Icon name="tiktok" /></a></li>
            </ul>
          </div>
        </Reveal>
      </div>
    </section>
  );
}
