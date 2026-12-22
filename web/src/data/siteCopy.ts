/* ============================================================
   DEMLX — words for the contact form, Cookie settings and the legal
   links, in the three languages (the rest of the home is data/locale.ts).
   Every state the form can be in has its own line, and none of them says
   a message went anywhere unless the server said so.
   ============================================================ */
import { useLocale } from '@/hooks/useLocale';
import type { Locale } from '@/services/locale';

export interface SiteCopy {
  contact: {
    emailLabel: string; emailSoon: string; emailPending: string;
    phoneLabel: string; locationLabel: string; location: string;
    followLabel: string; followPending: string; linkSoon: string;
    formLabel: string;
    name: string; namePh: string; email: string; emailPh: string; message: string; messagePh: string;
    send: string; sending: string;
    errName: string; errEmail: string; errMessage: string;
    alertTitle: string; alertBody: string;
    captchaLabel: string; captchaConsent: string; captchaAllow: string; captchaSettings: string;
    captchaLoading: string; captchaLoadFailed: string; captchaRetry: string;
    captchaMissing: string; captchaExpired: string; captchaFailed: string;
    offTitle: string; offBody: string;
    sentHead: string; sentBody: string; another: string;
    errInvalid: string; errTooLarge: string; errRate: string; errOffline: string;
    errUnavailable: string; errServer: string; reference: string;
  };
  cookies: {
    title: string; intro: string; on: string;
    necessaryHead: string; necessaryBody: string;
    fontsHead: string; fontsBody: string;
    captchaHead: string; captchaBody: string; captchaToggle: string;
    reject: string; accept: string; save: string; close: string; policy: string;
  };
  legal: { cookies: string; privacy: string; terms: string; nav: string };
}

const en: SiteCopy = {
  contact: {
    emailLabel: 'Email', emailSoon: 'Coming soon', emailPending: 'not active yet',
    phoneLabel: 'Call us', locationLabel: 'Location', location: 'Nouakchott, Mauritania',
    followLabel: 'Follow us', followPending: 'Each link opens once the account is confirmed.', linkSoon: 'link coming soon',
    formLabel: 'Send us a message',
    name: 'Your name', namePh: 'First and last name\u2026',
    email: 'Your email', emailPh: 'name@example.com',
    message: 'Your message', messagePh: 'A question, an idea, a sponsorship request\u2026',
    send: 'Send message', sending: 'Sending\u2026',
    errName: 'Enter your name, 2 to 80 characters.',
    errEmail: 'Enter an email address such as name@example.com.',
    errMessage: 'Write at least 10 characters, and no more than 2,000.',
    alertTitle: 'Almost.', alertBody: 'Check the highlighted fields, then send again.',
    captchaLabel: 'Human verification',
    captchaConsent: 'Sending needs Google reCAPTCHA, which checks that you are a person and sets Google\u2019s own cookies.',
    captchaAllow: 'Allow reCAPTCHA', captchaSettings: 'Cookie settings',
    captchaLoading: 'Loading the verification\u2026',
    captchaLoadFailed: 'The verification could not load. Check your connection, then try again.',
    captchaRetry: 'Try again',
    captchaMissing: 'Tick \u201CI\u2019m not a robot\u201D first.',
    captchaExpired: 'The verification expired. Tick the box again.',
    captchaFailed: 'The verification was not accepted. Tick the box again.',
    offTitle: 'This form is not connected yet.',
    offBody: 'Nothing typed here is sent or kept. Until it opens, call us:',
    sentHead: 'Message sent.',
    sentBody: 'The DEMLX server confirmed it has your message. We will answer at the email address you gave.',
    another: 'Write another message',
    errInvalid: 'The server could not accept the message as written. Check the fields and try again.',
    errTooLarge: 'The message is too long to send. Shorten it and try again.',
    errRate: 'Too many messages from this connection. You can send again in {s} s.',
    errOffline: 'You seem to be offline. Your message is still here: send it again once you are connected.',
    errUnavailable: 'The contact service is not available right now. Your message is still here: try again later.',
    errServer: 'Something went wrong on our side. Your message is still here: try again.',
    reference: 'Reference',
  },
  cookies: {
    title: 'Cookie settings',
    intro: 'DEMLX has no advertising and no analytics. This is everything the site keeps in your browser or loads from elsewhere.',
    on: 'Always on',
    necessaryHead: 'Needed for the site',
    necessaryBody: 'Your language and theme and, in this preview, your practice session and progress, kept in this browser\u2019s storage so the site works the way you left it. They are not sent anywhere.',
    fontsHead: 'Fonts',
    fontsBody: 'The typefaces load from Google Fonts, which receives your IP address to deliver them. No cookies are set for them.',
    captchaHead: 'Google reCAPTCHA',
    captchaBody: 'Loaded on the contact form only, and only if you allow it, to check that a message comes from a person. Google sets its own cookies and receives your IP address and browser details. Without it the form cannot be sent.',
    captchaToggle: 'Allow Google reCAPTCHA',
    reject: 'Reject optional', accept: 'Allow all', save: 'Save choices', close: 'Close',
    policy: 'Privacy Policy (draft)',
  },
  legal: { cookies: 'Cookie settings', privacy: 'Privacy Policy', terms: 'Terms of Use', nav: 'Legal' },
};

const fr: SiteCopy = {
  contact: {
    emailLabel: 'E-mail', emailSoon: 'Bient\u00F4t disponible', emailPending: 'pas encore actif',
    phoneLabel: 'Appelez-nous', locationLabel: 'Adresse', location: 'Nouakchott, Mauritanie',
    followLabel: 'Suivez-nous', followPending: 'Chaque lien s\u2019ouvrira d\u00E8s que le compte sera confirm\u00E9.', linkSoon: 'lien bient\u00F4t disponible',
    formLabel: 'Envoyez-nous un message',
    name: 'Votre nom', namePh: 'Pr\u00E9nom et nom\u2026',
    email: 'Votre e-mail', emailPh: 'nom@exemple.com',
    message: 'Votre message', messagePh: 'Une question, une id\u00E9e, une demande de partenariat\u2026',
    send: 'Envoyer le message', sending: 'Envoi\u2026',
    errName: 'Indiquez votre nom, de 2 \u00E0 80 caract\u00E8res.',
    errEmail: 'Saisissez une adresse e-mail comme nom@exemple.com.',
    errMessage: '\u00C9crivez au moins 10 caract\u00E8res, et pas plus de 2\u00A0000.',
    alertTitle: 'Presque.', alertBody: 'V\u00E9rifiez les champs signal\u00E9s, puis renvoyez.',
    captchaLabel: 'V\u00E9rification humaine',
    captchaConsent: 'L\u2019envoi n\u00E9cessite Google reCAPTCHA, qui v\u00E9rifie que vous \u00EAtes une personne et d\u00E9pose ses propres cookies.',
    captchaAllow: 'Autoriser reCAPTCHA', captchaSettings: 'Param\u00E8tres des cookies',
    captchaLoading: 'Chargement de la v\u00E9rification\u2026',
    captchaLoadFailed: 'La v\u00E9rification n\u2019a pas pu se charger. V\u00E9rifiez votre connexion, puis r\u00E9essayez.',
    captchaRetry: 'R\u00E9essayer',
    captchaMissing: 'Cochez d\u2019abord \u00AB Je ne suis pas un robot \u00BB.',
    captchaExpired: 'La v\u00E9rification a expir\u00E9. Cochez de nouveau la case.',
    captchaFailed: 'La v\u00E9rification n\u2019a pas \u00E9t\u00E9 accept\u00E9e. Cochez de nouveau la case.',
    offTitle: 'Ce formulaire n\u2019est pas encore connect\u00E9.',
    offBody: 'Rien de ce que vous tapez ici n\u2019est envoy\u00E9 ni conserv\u00E9. En attendant, appelez-nous :',
    sentHead: 'Message envoy\u00E9.',
    sentBody: 'Le serveur DEMLX a confirm\u00E9 la r\u00E9ception de votre message. Nous r\u00E9pondrons \u00E0 l\u2019adresse e-mail indiqu\u00E9e.',
    another: '\u00C9crire un autre message',
    errInvalid: 'Le serveur n\u2019a pas pu accepter le message tel quel. V\u00E9rifiez les champs et r\u00E9essayez.',
    errTooLarge: 'Le message est trop long pour \u00EAtre envoy\u00E9. Raccourcissez-le et r\u00E9essayez.',
    errRate: 'Trop de messages depuis cette connexion. Vous pourrez renvoyer dans {s} s.',
    errOffline: 'Vous semblez hors ligne. Votre message est toujours l\u00E0 : renvoyez-le une fois connect\u00E9.',
    errUnavailable: 'Le service de contact est indisponible pour le moment. Votre message est toujours l\u00E0 : r\u00E9essayez plus tard.',
    errServer: 'Un probl\u00E8me est survenu de notre c\u00F4t\u00E9. Votre message est toujours l\u00E0 : r\u00E9essayez.',
    reference: 'R\u00E9f\u00E9rence',
  },
  cookies: {
    title: 'Param\u00E8tres des cookies',
    intro: 'DEMLX n\u2019a ni publicit\u00E9 ni mesure d\u2019audience. Voici tout ce que le site conserve dans votre navigateur ou charge d\u2019ailleurs.',
    on: 'Toujours actif',
    necessaryHead: 'N\u00E9cessaire au site',
    necessaryBody: 'Votre langue et votre th\u00E8me et, dans cet aper\u00E7u, votre session d\u2019essai et votre progression, conserv\u00E9s dans le stockage de ce navigateur pour que le site reste tel que vous l\u2019avez laiss\u00E9. Ils ne sont envoy\u00E9s nulle part.',
    fontsHead: 'Polices',
    fontsBody: 'Les polices sont charg\u00E9es depuis Google Fonts, qui re\u00E7oit votre adresse IP pour les fournir. Aucun cookie n\u2019est d\u00E9pos\u00E9 pour elles.',
    captchaHead: 'Google reCAPTCHA',
    captchaBody: 'Charg\u00E9 uniquement sur le formulaire de contact, et seulement si vous l\u2019autorisez, pour v\u00E9rifier qu\u2019un message vient d\u2019une personne. Google d\u00E9pose ses propres cookies et re\u00E7oit votre adresse IP et des informations sur votre navigateur. Sans lui, le formulaire ne peut pas \u00EAtre envoy\u00E9.',
    captchaToggle: 'Autoriser Google reCAPTCHA',
    reject: 'Refuser l\u2019optionnel', accept: 'Tout autoriser', save: 'Enregistrer', close: 'Fermer',
    policy: 'Politique de confidentialit\u00E9 (projet)',
  },
  legal: { cookies: 'Param\u00E8tres des cookies', privacy: 'Politique de confidentialit\u00E9', terms: 'Conditions d\u2019utilisation', nav: 'Mentions l\u00E9gales' },
};

const ar: SiteCopy = {
  contact: {
    emailLabel: '\u0627\u0644\u0628\u0631\u064A\u062F \u0627\u0644\u0625\u0644\u0643\u062A\u0631\u0648\u0646\u064A', emailSoon: '\u0642\u0631\u064A\u0628\u064B\u0627', emailPending: '\u063A\u064A\u0631 \u0645\u0641\u0639\u0651\u0644 \u0628\u0639\u062F',
    phoneLabel: '\u0627\u062A\u0635\u0644 \u0628\u0646\u0627', locationLabel: '\u0627\u0644\u0645\u0648\u0642\u0639', location: '\u0646\u0648\u0627\u0643\u0634\u0648\u0637\u060C \u0645\u0648\u0631\u064A\u062A\u0627\u0646\u064A\u0627',
    followLabel: '\u062A\u0627\u0628\u0639\u0646\u0627', followPending: '\u064A\u064F\u0641\u062A\u062D \u0643\u0644 \u0631\u0627\u0628\u0637 \u0641\u0648\u0631 \u062A\u0623\u0643\u064A\u062F \u0627\u0644\u062D\u0633\u0627\u0628.', linkSoon: '\u0627\u0644\u0631\u0627\u0628\u0637 \u0642\u0631\u064A\u0628\u064B\u0627',
    formLabel: '\u0623\u0631\u0633\u0644 \u0644\u0646\u0627 \u0631\u0633\u0627\u0644\u0629',
    name: '\u0627\u0633\u0645\u0643', namePh: '\u0627\u0644\u0627\u0633\u0645 \u0648\u0627\u0644\u0644\u0642\u0628\u2026',
    email: '\u0628\u0631\u064A\u062F\u0643 \u0627\u0644\u0625\u0644\u0643\u062A\u0631\u0648\u0646\u064A', emailPh: 'name@example.com',
    message: '\u0631\u0633\u0627\u0644\u062A\u0643', messagePh: '\u0633\u0624\u0627\u0644\u060C \u0641\u0643\u0631\u0629\u060C \u0637\u0644\u0628 \u0631\u0639\u0627\u064A\u0629\u2026',
    send: '\u0623\u0631\u0633\u0644 \u0627\u0644\u0631\u0633\u0627\u0644\u0629', sending: '\u062C\u0627\u0631\u064D \u0627\u0644\u0625\u0631\u0633\u0627\u0644\u2026',
    errName: '\u0623\u062F\u062E\u0644 \u0627\u0633\u0645\u0643\u060C \u0645\u0646 2 \u0625\u0644\u0649 80 \u062D\u0631\u0641\u064B\u0627.',
    errEmail: '\u0623\u062F\u062E\u0644 \u0628\u0631\u064A\u062F\u064B\u0627 \u0625\u0644\u0643\u062A\u0631\u0648\u0646\u064A\u064B\u0627 \u0645\u062B\u0644 name@example.com.',
    errMessage: '\u0627\u0643\u062A\u0628 10 \u0623\u062D\u0631\u0641 \u0639\u0644\u0649 \u0627\u0644\u0623\u0642\u0644\u060C \u0648\u0644\u0627 \u062A\u062A\u062C\u0627\u0648\u0632 2000 \u062D\u0631\u0641.',
    alertTitle: '\u0644\u062D\u0638\u0629.', alertBody: '\u0631\u0627\u062C\u0639 \u0627\u0644\u062D\u0642\u0648\u0644 \u0627\u0644\u0645\u064F\u0639\u0644\u0651\u064E\u0645\u0629 \u062B\u0645 \u0623\u0639\u062F \u0627\u0644\u0625\u0631\u0633\u0627\u0644.',
    captchaLabel: '\u0627\u0644\u062A\u062D\u0642\u0642 \u0645\u0646 \u0623\u0646\u0643 \u0625\u0646\u0633\u0627\u0646',
    captchaConsent: '\u064A\u062A\u0637\u0644\u0651\u0628 \u0627\u0644\u0625\u0631\u0633\u0627\u0644 \u062E\u062F\u0645\u0629 Google reCAPTCHA \u0627\u0644\u062A\u064A \u062A\u062A\u062D\u0642\u0642 \u0645\u0646 \u0623\u0646\u0643 \u0625\u0646\u0633\u0627\u0646 \u0648\u062A\u0636\u0639 \u0645\u0644\u0641\u0627\u062A \u062A\u0639\u0631\u064A\u0641 \u0627\u0644\u0627\u0631\u062A\u0628\u0627\u0637 \u0627\u0644\u062E\u0627\u0635\u0629 \u0628\u0640 Google.',
    captchaAllow: '\u0627\u0644\u0633\u0645\u0627\u062D \u0628\u0640 reCAPTCHA', captchaSettings: '\u0625\u0639\u062F\u0627\u062F\u0627\u062A \u0645\u0644\u0641\u0627\u062A \u062A\u0639\u0631\u064A\u0641 \u0627\u0644\u0627\u0631\u062A\u0628\u0627\u0637',
    captchaLoading: '\u062C\u0627\u0631\u064D \u062A\u062D\u0645\u064A\u0644 \u0627\u0644\u062A\u062D\u0642\u0642\u2026',
    captchaLoadFailed: '\u062A\u0639\u0630\u0651\u0631 \u062A\u062D\u0645\u064A\u0644 \u0627\u0644\u062A\u062D\u0642\u0642. \u062A\u0623\u0643\u0651\u062F \u0645\u0646 \u0627\u062A\u0635\u0627\u0644\u0643 \u062B\u0645 \u062D\u0627\u0648\u0644 \u0645\u062C\u062F\u062F\u064B\u0627.',
    captchaRetry: '\u062D\u0627\u0648\u0644 \u0645\u062C\u062F\u062F\u064B\u0627',
    captchaMissing: '\u0636\u0639 \u0639\u0644\u0627\u0645\u0629 \u0639\u0644\u0649 \u00AB\u0623\u0646\u0627 \u0644\u0633\u062A \u0631\u0648\u0628\u0648\u062A\u064B\u0627\u00BB \u0623\u0648\u0644\u064B\u0627.',
    captchaExpired: '\u0627\u0646\u062A\u0647\u062A \u0635\u0644\u0627\u062D\u064A\u0629 \u0627\u0644\u062A\u062D\u0642\u0642. \u0636\u0639 \u0627\u0644\u0639\u0644\u0627\u0645\u0629 \u0645\u062C\u062F\u062F\u064B\u0627.',
    captchaFailed: '\u0644\u0645 \u064A\u064F\u0642\u0628\u064E\u0644 \u0627\u0644\u062A\u062D\u0642\u0642. \u0636\u0639 \u0627\u0644\u0639\u0644\u0627\u0645\u0629 \u0645\u062C\u062F\u062F\u064B\u0627.',
    offTitle: '\u0647\u0630\u0627 \u0627\u0644\u0646\u0645\u0648\u0630\u062C \u063A\u064A\u0631 \u0645\u062A\u0635\u0644 \u0628\u0639\u062F.',
    offBody: '\u0644\u0627 \u064A\u064F\u0631\u0633\u064E\u0644 \u0623\u064A \u0645\u0645\u0651\u0627 \u062A\u0643\u062A\u0628\u0647 \u0647\u0646\u0627 \u0648\u0644\u0627 \u064A\u064F\u062D\u0641\u064E\u0638. \u0625\u0644\u0649 \u0623\u0646 \u064A\u064F\u0641\u062A\u062D\u060C \u0627\u062A\u0635\u0644 \u0628\u0646\u0627:',
    sentHead: '\u062A\u0645 \u0625\u0631\u0633\u0627\u0644 \u0627\u0644\u0631\u0633\u0627\u0644\u0629.',
    sentBody: '\u0623\u0643\u0651\u062F \u062E\u0627\u062F\u0645 DEMLX \u0623\u0646 \u0631\u0633\u0627\u0644\u062A\u0643 \u0648\u0635\u0644\u062A. \u0633\u0646\u0631\u062F\u0651 \u0639\u0644\u0649 \u0627\u0644\u0628\u0631\u064A\u062F \u0627\u0644\u0630\u064A \u0623\u062F\u062E\u0644\u062A\u0647.',
    another: '\u0627\u0643\u062A\u0628 \u0631\u0633\u0627\u0644\u0629 \u0623\u062E\u0631\u0649',
    errInvalid: '\u062A\u0639\u0630\u0651\u0631 \u0639\u0644\u0649 \u0627\u0644\u062E\u0627\u062F\u0645 \u0642\u0628\u0648\u0644 \u0627\u0644\u0631\u0633\u0627\u0644\u0629 \u0643\u0645\u0627 \u0643\u064F\u062A\u0628\u062A. \u0631\u0627\u062C\u0639 \u0627\u0644\u062D\u0642\u0648\u0644 \u062B\u0645 \u062D\u0627\u0648\u0644 \u0645\u062C\u062F\u062F\u064B\u0627.',
    errTooLarge: '\u0627\u0644\u0631\u0633\u0627\u0644\u0629 \u0623\u0637\u0648\u0644 \u0645\u0646 \u0623\u0646 \u062A\u064F\u0631\u0633\u064E\u0644. \u0627\u062E\u062A\u0635\u0631\u0647\u0627 \u062B\u0645 \u062D\u0627\u0648\u0644 \u0645\u062C\u062F\u062F\u064B\u0627.',
    errRate: '\u0631\u0633\u0627\u0626\u0644 \u0643\u062B\u064A\u0631\u0629 \u0645\u0646 \u0647\u0630\u0627 \u0627\u0644\u0627\u062A\u0635\u0627\u0644. \u064A\u0645\u0643\u0646\u0643 \u0627\u0644\u0625\u0631\u0633\u0627\u0644 \u0645\u062C\u062F\u062F\u064B\u0627 \u0628\u0639\u062F {s} \u062B\u0627\u0646\u064A\u0629.',
    errOffline: '\u064A\u0628\u062F\u0648 \u0623\u0646\u0643 \u063A\u064A\u0631 \u0645\u062A\u0635\u0644 \u0628\u0627\u0644\u0625\u0646\u062A\u0631\u0646\u062A. \u0631\u0633\u0627\u0644\u062A\u0643 \u0645\u0627 \u0632\u0627\u0644\u062A \u0647\u0646\u0627: \u0623\u0639\u062F \u0625\u0631\u0633\u0627\u0644\u0647\u0627 \u0628\u0639\u062F \u0639\u0648\u062F\u0629 \u0627\u0644\u0627\u062A\u0635\u0627\u0644.',
    errUnavailable: '\u062E\u062F\u0645\u0629 \u0627\u0644\u062A\u0648\u0627\u0635\u0644 \u063A\u064A\u0631 \u0645\u062A\u0627\u062D\u0629 \u0627\u0644\u0622\u0646. \u0631\u0633\u0627\u0644\u062A\u0643 \u0645\u0627 \u0632\u0627\u0644\u062A \u0647\u0646\u0627: \u062D\u0627\u0648\u0644 \u0644\u0627\u062D\u0642\u064B\u0627.',
    errServer: '\u062D\u062F\u062B \u062E\u0637\u0623 \u0645\u0646 \u062C\u0647\u062A\u0646\u0627. \u0631\u0633\u0627\u0644\u062A\u0643 \u0645\u0627 \u0632\u0627\u0644\u062A \u0647\u0646\u0627: \u062D\u0627\u0648\u0644 \u0645\u062C\u062F\u062F\u064B\u0627.',
    reference: '\u0627\u0644\u0645\u0631\u062C\u0639',
  },
  cookies: {
    title: '\u0625\u0639\u062F\u0627\u062F\u0627\u062A \u0645\u0644\u0641\u0627\u062A \u062A\u0639\u0631\u064A\u0641 \u0627\u0644\u0627\u0631\u062A\u0628\u0627\u0637',
    intro: '\u0644\u0627 \u062A\u0633\u062A\u062E\u062F\u0645 DEMLX \u0625\u0639\u0644\u0627\u0646\u0627\u062A \u0648\u0644\u0627 \u0623\u062F\u0648\u0627\u062A \u062A\u062D\u0644\u064A\u0644. \u0647\u0630\u0627 \u0643\u0644 \u0645\u0627 \u064A\u062D\u0641\u0638\u0647 \u0627\u0644\u0645\u0648\u0642\u0639 \u0641\u064A \u0645\u062A\u0635\u0641\u062D\u0643 \u0623\u0648 \u064A\u062D\u0645\u0651\u0644\u0647 \u0645\u0646 \u0645\u0643\u0627\u0646 \u0622\u062E\u0631.',
    on: '\u0645\u0641\u0639\u0651\u0644 \u062F\u0627\u0626\u0645\u064B\u0627',
    necessaryHead: '\u0636\u0631\u0648\u0631\u064A \u0644\u0639\u0645\u0644 \u0627\u0644\u0645\u0648\u0642\u0639',
    necessaryBody: '\u0644\u063A\u062A\u0643 \u0648\u0645\u0638\u0647\u0631 \u0627\u0644\u0645\u0648\u0642\u0639\u060C \u0648\u0641\u064A \u0647\u0630\u0647 \u0627\u0644\u0646\u0633\u062E\u0629 \u0627\u0644\u062A\u062C\u0631\u064A\u0628\u064A\u0629 \u062C\u0644\u0633\u0629 \u0627\u0644\u062A\u062C\u0631\u0628\u0629 \u0648\u062A\u0642\u062F\u0651\u0645\u0643\u060C \u062A\u064F\u062D\u0641\u064E\u0638 \u0641\u064A \u062A\u062E\u0632\u064A\u0646 \u0647\u0630\u0627 \u0627\u0644\u0645\u062A\u0635\u0641\u062D \u0644\u064A\u0628\u0642\u0649 \u0627\u0644\u0645\u0648\u0642\u0639 \u0643\u0645\u0627 \u062A\u0631\u0643\u062A\u0647. \u0644\u0627 \u062A\u064F\u0631\u0633\u064E\u0644 \u0625\u0644\u0649 \u0623\u064A \u0645\u0643\u0627\u0646.',
    fontsHead: '\u0627\u0644\u062E\u0637\u0648\u0637',
    fontsBody: '\u062A\u064F\u062D\u0645\u0651\u064E\u0644 \u0627\u0644\u062E\u0637\u0648\u0637 \u0645\u0646 Google Fonts \u0627\u0644\u062A\u064A \u062A\u062A\u0644\u0642\u0651\u0649 \u0639\u0646\u0648\u0627\u0646 IP \u0627\u0644\u062E\u0627\u0635 \u0628\u0643 \u0644\u062A\u0642\u062F\u064A\u0645\u0647\u0627. \u0644\u0627 \u062A\u064F\u0648\u0636\u064E\u0639 \u0623\u064A \u0645\u0644\u0641\u0627\u062A \u062A\u0639\u0631\u064A\u0641 \u0627\u0631\u062A\u0628\u0627\u0637 \u0644\u0623\u062C\u0644\u0647\u0627.',
    captchaHead: 'Google reCAPTCHA',
    captchaBody: '\u064A\u064F\u062D\u0645\u0651\u064E\u0644 \u0641\u064A \u0646\u0645\u0648\u0630\u062C \u0627\u0644\u062A\u0648\u0627\u0635\u0644 \u0641\u0642\u0637\u060C \u0648\u0641\u0642\u0637 \u0625\u0630\u0627 \u0633\u0645\u062D\u062A \u0628\u0647\u060C \u0644\u0644\u062A\u062D\u0642\u0642 \u0645\u0646 \u0623\u0646 \u0627\u0644\u0631\u0633\u0627\u0644\u0629 \u0645\u0646 \u0625\u0646\u0633\u0627\u0646. \u062A\u0636\u0639 Google \u0645\u0644\u0641\u0627\u062A \u062A\u0639\u0631\u064A\u0641 \u0627\u0631\u062A\u0628\u0627\u0637 \u062E\u0627\u0635\u0629 \u0628\u0647\u0627 \u0648\u062A\u062A\u0644\u0642\u0651\u0649 \u0639\u0646\u0648\u0627\u0646 IP \u0648\u0645\u0639\u0644\u0648\u0645\u0627\u062A \u0645\u062A\u0635\u0641\u062D\u0643. \u0628\u062F\u0648\u0646\u0647 \u0644\u0627 \u064A\u0645\u0643\u0646 \u0625\u0631\u0633\u0627\u0644 \u0627\u0644\u0646\u0645\u0648\u0630\u062C.',
    captchaToggle: '\u0627\u0644\u0633\u0645\u0627\u062D \u0628\u0640 Google reCAPTCHA',
    reject: '\u0631\u0641\u0636 \u0627\u0644\u0627\u062E\u062A\u064A\u0627\u0631\u064A', accept: '\u0627\u0644\u0633\u0645\u0627\u062D \u0628\u0627\u0644\u0643\u0644', save: '\u062D\u0641\u0638 \u0627\u0644\u0627\u062E\u062A\u064A\u0627\u0631\u0627\u062A', close: '\u0625\u063A\u0644\u0627\u0642',
    policy: '\u0633\u064A\u0627\u0633\u0629 \u0627\u0644\u062E\u0635\u0648\u0635\u064A\u0629 (\u0645\u0633\u0648\u0651\u062F\u0629)',
  },
  legal: { cookies: '\u0625\u0639\u062F\u0627\u062F\u0627\u062A \u0645\u0644\u0641\u0627\u062A \u062A\u0639\u0631\u064A\u0641 \u0627\u0644\u0627\u0631\u062A\u0628\u0627\u0637', privacy: '\u0633\u064A\u0627\u0633\u0629 \u0627\u0644\u062E\u0635\u0648\u0635\u064A\u0629', terms: '\u0634\u0631\u0648\u0637 \u0627\u0644\u0627\u0633\u062A\u062E\u062F\u0627\u0645', nav: '\u0627\u0644\u0645\u0639\u0644\u0648\u0645\u0627\u062A \u0627\u0644\u0642\u0627\u0646\u0648\u0646\u064A\u0629' },
};

/* French puts a no-break space before ? ! : ; and inside guillemets */
export function frenchSpaces<T>(value: T): T {
  if (typeof value === 'string') return value.replace(/ ([?!:;\u00BB])/g, '\u00A0$1').replace(/\u00AB /g, '\u00AB\u00A0') as T;
  if (Array.isArray(value)) return value.map(frenchSpaces) as T;
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, frenchSpaces(v)])) as T;
  }
  return value;
}

const COPY: Record<Locale, SiteCopy> = { en, fr: frenchSpaces(fr), ar };

export function useSiteCopy(): SiteCopy {
  return COPY[useLocale()];
}

/* the number the owner chose to publish; tel: needs it without spaces */
export const PHONE = { display: '+222 42 72 85 82', tel: '+22242728582' };
