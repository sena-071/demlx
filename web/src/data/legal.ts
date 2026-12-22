/* ============================================================
   DEMLX — Privacy Policy and Terms of Use: DRAFTS
   Working drafts, marked as such on the page. They state only what the
   website does today, as built, and say "Pending" wherever a fact belongs
   to the backend (storage, retention, providers) or a decision belongs to
   the owner. The final text is written from Codex's inventory of the real
   data flows and approved by DEMLX before accounts or the form open.
   No promise here goes further than the code does.
   ============================================================ */
import type { Locale } from '@/services/locale';
import { frenchSpaces, PHONE } from '@/data/siteCopy';

export interface LegalDoc {
  title: string;
  draftHead: string;
  draftBody: string;
  pending: string;
  sections: { h: string; p: string; pending?: string }[];
}
type Docs = { privacy: LegalDoc; terms: LegalDoc };

const TEL = PHONE.display;

const en: Docs = {
  privacy: {
    title: 'Privacy Policy',
    draftHead: 'Draft for review, not yet in force.',
    draftBody: 'This page describes what the DEMLX website does today, as it is built. DEMLX will review and approve the final policy before accounts and the contact form open.',
    pending: 'Pending',
    sections: [
      { h: 'Who we are', p: `DEMLX is a school for data engineering and machine learning, based in Nouakchott, Mauritania. To reach us, call ${TEL}.` },
      { h: 'What stays in your browser', p: 'Your language and theme. In this preview, the practice session you start and your progress, scores and settings are kept in this browser\u2019s storage only and are not sent to DEMLX. Clearing this site\u2019s data in your browser removes them.' },
      { h: 'What leaves your browser', p: 'The typefaces load from Google Fonts, which receives your IP address. On the contact form, Cloudflare Turnstile checks that a message comes from a person: Cloudflare receives your IP address and details about your browser for that check, under its own privacy policy. You can turn it off in Cookie Settings, and the form then cannot send. DEMLX uses no analytics and no advertising.' },
      { h: 'The contact form', p: 'Once it is connected, the form sends your name, email address and message to DEMLX so that we can answer you.', pending: 'Where messages are kept, for how long and who can read them. Stated here before the form opens.' },
      { h: 'Accounts, progress and the AI Mentor', p: 'These are being built.', pending: 'What they store, where and for how long, and which providers process it, including the AI provider behind the Mentor. Stated here before they open.' },
      { h: 'Your choices', p: 'Change Cookie Settings at any time from the footer, and clear this site\u2019s data from your browser\u2019s settings.' },
    ],
  },
  terms: {
    title: 'Terms of Use',
    draftHead: 'Draft for review, not yet in force.',
    draftBody: 'These are working notes, not yet the terms of use. DEMLX will review and approve the final terms before accounts open.',
    pending: 'Pending',
    sections: [
      { h: 'This preview', p: 'This site is a preview of DEMLX. Lessons, exercises and quizzes can change. Signing in here starts a practice session in this browser only: DEMLX accounts are not open yet.' },
      { h: 'Learning material', p: 'The courses are provided to learn from.', pending: 'How the material may be reused or shared.' },
      { h: 'Using DEMLX', p: 'Accounts, submissions, the Mentor and community spaces are being built.', pending: 'The rules for each, written before it opens.' },
      { h: 'Contact', p: `Questions about these terms: call ${TEL}.` },
    ],
  },
};

const fr: Docs = {
  privacy: {
    title: 'Politique de confidentialit\u00E9',
    draftHead: 'Projet en cours de relecture, pas encore en vigueur.',
    draftBody: 'Cette page d\u00E9crit ce que fait aujourd\u2019hui le site DEMLX, tel qu\u2019il est construit. DEMLX relira et approuvera la politique d\u00E9finitive avant l\u2019ouverture des comptes et du formulaire de contact.',
    pending: '\u00C0 compl\u00E9ter',
    sections: [
      { h: 'Qui sommes-nous', p: `DEMLX est une \u00E9cole d\u2019ing\u00E9nierie des donn\u00E9es et de machine learning, bas\u00E9e \u00E0 Nouakchott, en Mauritanie. Pour nous joindre, appelez le ${TEL}.` },
      { h: 'Ce qui reste dans votre navigateur', p: 'Votre langue et votre th\u00E8me. Dans cet aper\u00E7u, la session d\u2019essai que vous ouvrez ainsi que votre progression, vos scores et vos r\u00E9glages restent dans le stockage de ce navigateur et ne sont pas envoy\u00E9s \u00E0 DEMLX. Effacer les donn\u00E9es de ce site dans votre navigateur les supprime.' },
      { h: 'Ce qui sort de votre navigateur', p: 'Les polices sont charg\u00E9es depuis Google Fonts, qui re\u00E7oit votre adresse IP. Sur le formulaire de contact, Cloudflare Turnstile v\u00E9rifie qu\u2019un message vient d\u2019une personne : Cloudflare re\u00E7oit pour cela votre adresse IP et des informations sur votre navigateur, selon sa propre politique de confidentialit\u00E9. Vous pouvez le d\u00E9sactiver dans les param\u00E8tres des cookies ; le formulaire ne peut alors plus \u00EAtre envoy\u00E9. DEMLX n\u2019utilise ni mesure d\u2019audience ni publicit\u00E9.' },
      { h: 'Le formulaire de contact', p: 'Une fois connect\u00E9, le formulaire envoie votre nom, votre adresse e-mail et votre message \u00E0 DEMLX pour que nous puissions vous r\u00E9pondre.', pending: 'O\u00F9 les messages sont conserv\u00E9s, combien de temps et qui peut les lire. Pr\u00E9cis\u00E9 ici avant l\u2019ouverture du formulaire.' },
      { h: 'Comptes, progression et Mentor IA', p: 'Ils sont en cours de construction.', pending: 'Ce qu\u2019ils conservent, o\u00F9 et combien de temps, et quels prestataires les traitent, dont le fournisseur d\u2019IA du Mentor. Pr\u00E9cis\u00E9 ici avant leur ouverture.' },
      { h: 'Vos choix', p: 'Modifiez \u00E0 tout moment les param\u00E8tres des cookies depuis le pied de page, et effacez les donn\u00E9es de ce site dans les r\u00E9glages de votre navigateur.' },
    ],
  },
  terms: {
    title: 'Conditions d\u2019utilisation',
    draftHead: 'Projet en cours de relecture, pas encore en vigueur.',
    draftBody: 'Ce sont des notes de travail, pas encore les conditions d\u2019utilisation. DEMLX relira et approuvera les conditions d\u00E9finitives avant l\u2019ouverture des comptes.',
    pending: '\u00C0 compl\u00E9ter',
    sections: [
      { h: 'Cet aper\u00E7u', p: 'Ce site est un aper\u00E7u de DEMLX. Les le\u00E7ons, exercices et quiz peuvent changer. Se connecter ici ouvre une session d\u2019essai dans ce navigateur seulement : les comptes DEMLX ne sont pas encore ouverts.' },
      { h: 'Les contenus p\u00E9dagogiques', p: 'Les cours sont fournis pour apprendre.', pending: 'Comment les contenus peuvent \u00EAtre r\u00E9utilis\u00E9s ou partag\u00E9s.' },
      { h: 'Utiliser DEMLX', p: 'Les comptes, les soumissions, le Mentor et les espaces communautaires sont en construction.', pending: 'Les r\u00E8gles de chacun, \u00E9crites avant son ouverture.' },
      { h: 'Contact', p: `Une question sur ces conditions : appelez le ${TEL}.` },
    ],
  },
};

const ar: Docs = {
  privacy: {
    title: '\u0633\u064A\u0627\u0633\u0629 \u0627\u0644\u062E\u0635\u0648\u0635\u064A\u0629',
    draftHead: '\u0645\u0633\u0648\u0651\u062F\u0629 \u0642\u064A\u062F \u0627\u0644\u0645\u0631\u0627\u062C\u0639\u0629\u060C \u063A\u064A\u0631 \u0633\u0627\u0631\u064A\u0629 \u0628\u0639\u062F.',
    draftBody: '\u062A\u0635\u0641 \u0647\u0630\u0647 \u0627\u0644\u0635\u0641\u062D\u0629 \u0645\u0627 \u064A\u0641\u0639\u0644\u0647 \u0645\u0648\u0642\u0639 DEMLX \u0627\u0644\u064A\u0648\u0645 \u0643\u0645\u0627 \u0647\u0648 \u0645\u0628\u0646\u064A. \u0633\u062A\u0631\u0627\u062C\u0639 DEMLX \u0627\u0644\u0633\u064A\u0627\u0633\u0629 \u0627\u0644\u0646\u0647\u0627\u0626\u064A\u0629 \u0648\u062A\u0639\u062A\u0645\u062F\u0647\u0627 \u0642\u0628\u0644 \u0641\u062A\u062D \u0627\u0644\u062D\u0633\u0627\u0628\u0627\u062A \u0648\u0646\u0645\u0648\u0630\u062C \u0627\u0644\u062A\u0648\u0627\u0635\u0644.',
    pending: '\u0642\u064A\u062F \u0627\u0644\u0625\u0643\u0645\u0627\u0644',
    sections: [
      { h: '\u0645\u0646 \u0646\u062D\u0646', p: `DEMLX \u0645\u062F\u0631\u0633\u0629 \u0644\u0647\u0646\u062F\u0633\u0629 \u0627\u0644\u0628\u064A\u0627\u0646\u0627\u062A \u0648\u0627\u0644\u062A\u0639\u0644\u0651\u0645 \u0627\u0644\u0622\u0644\u064A\u060C \u0645\u0642\u0631\u0651\u0647\u0627 \u0646\u0648\u0627\u0643\u0634\u0648\u0637 \u0641\u064A \u0645\u0648\u0631\u064A\u062A\u0627\u0646\u064A\u0627. \u0644\u0644\u062A\u0648\u0627\u0635\u0644 \u0645\u0639\u0646\u0627 \u0627\u062A\u0635\u0644 \u0628\u0627\u0644\u0631\u0642\u0645 \u2066${TEL}\u2069.` },
      { h: '\u0645\u0627 \u064A\u0628\u0642\u0649 \u0641\u064A \u0645\u062A\u0635\u0641\u062D\u0643', p: '\u0644\u063A\u062A\u0643 \u0648\u0645\u0638\u0647\u0631 \u0627\u0644\u0645\u0648\u0642\u0639. \u0641\u064A \u0647\u0630\u0647 \u0627\u0644\u0646\u0633\u062E\u0629 \u0627\u0644\u062A\u062C\u0631\u064A\u0628\u064A\u0629 \u062A\u0628\u0642\u0649 \u062C\u0644\u0633\u0629 \u0627\u0644\u062A\u062C\u0631\u0628\u0629 \u0627\u0644\u062A\u064A \u062A\u0628\u062F\u0624\u0647\u0627 \u0648\u062A\u0642\u062F\u0651\u0645\u0643 \u0648\u062F\u0631\u062C\u0627\u062A\u0643 \u0648\u0625\u0639\u062F\u0627\u062F\u0627\u062A\u0643 \u0641\u064A \u062A\u062E\u0632\u064A\u0646 \u0647\u0630\u0627 \u0627\u0644\u0645\u062A\u0635\u0641\u062D \u0641\u0642\u0637\u060C \u0648\u0644\u0627 \u062A\u064F\u0631\u0633\u064E\u0644 \u0625\u0644\u0649 DEMLX. \u0645\u0633\u062D \u0628\u064A\u0627\u0646\u0627\u062A \u0647\u0630\u0627 \u0627\u0644\u0645\u0648\u0642\u0639 \u0645\u0646 \u0645\u062A\u0635\u0641\u062D\u0643 \u064A\u062D\u0630\u0641\u0647\u0627.' },
      { h: '\u0645\u0627 \u064A\u062E\u0631\u062C \u0645\u0646 \u0645\u062A\u0635\u0641\u062D\u0643', p: '\u062A\u064F\u062D\u0645\u064E\u0651\u0644 \u0627\u0644\u062E\u0637\u0648\u0637 \u0645\u0646 Google Fonts \u0627\u0644\u062A\u064A \u062A\u062A\u0644\u0642\u0651\u0649 \u0639\u0646\u0648\u0627\u0646 IP \u0627\u0644\u062E\u0627\u0635 \u0628\u0643. \u0641\u064A \u0646\u0645\u0648\u0630\u062C \u0627\u0644\u062A\u0648\u0627\u0635\u0644\u060C \u062A\u062A\u062D\u0642\u0642 \u062E\u062F\u0645\u0629 Cloudflare Turnstile \u0645\u0646 \u0623\u0646 \u0627\u0644\u0631\u0633\u0627\u0644\u0629 \u0645\u0631\u0633\u0644\u0629 \u0645\u0646 \u0625\u0646\u0633\u0627\u0646: \u062A\u062A\u0644\u0642\u0651\u0649 Cloudflare \u0644\u0647\u0630\u0627 \u0627\u0644\u063A\u0631\u0636 \u0639\u0646\u0648\u0627\u0646 IP \u0648\u0645\u0639\u0644\u0648\u0645\u0627\u062A \u0639\u0646 \u0645\u062A\u0635\u0641\u062D\u0643\u060C \u0648\u0641\u0642 \u0633\u064A\u0627\u0633\u0629 \u0627\u0644\u062E\u0635\u0648\u0635\u064A\u0629 \u0627\u0644\u062E\u0627\u0635\u0629 \u0628\u0647\u0627. \u064A\u0645\u0643\u0646\u0643 \u0625\u064A\u0642\u0627\u0641\u0647\u0627 \u0645\u0646 \u0625\u0639\u062F\u0627\u062F\u0627\u062A \u0645\u0644\u0641\u0627\u062A \u062A\u0639\u0631\u064A\u0641 \u0627\u0644\u0627\u0631\u062A\u0628\u0627\u0637\u060C \u0648\u0639\u0646\u062F\u0647\u0627 \u0644\u0627 \u064A\u0645\u0643\u0646 \u0625\u0631\u0633\u0627\u0644 \u0627\u0644\u0646\u0645\u0648\u0630\u062C. \u0644\u0627 \u062A\u0633\u062A\u062E\u062F\u0645 DEMLX \u0623\u062F\u0648\u0627\u062A \u062A\u062D\u0644\u064A\u0644 \u0648\u0644\u0627 \u0625\u0639\u0644\u0627\u0646\u0627\u062A.' },
      { h: '\u0646\u0645\u0648\u0630\u062C \u0627\u0644\u062A\u0648\u0627\u0635\u0644', p: '\u0639\u0646\u062F \u0631\u0628\u0637\u0647 \u064A\u0631\u0633\u0644 \u0627\u0644\u0646\u0645\u0648\u0630\u062C \u0627\u0633\u0645\u0643 \u0648\u0628\u0631\u064A\u062F\u0643 \u0627\u0644\u0625\u0644\u0643\u062A\u0631\u0648\u0646\u064A \u0648\u0631\u0633\u0627\u0644\u062A\u0643 \u0625\u0644\u0649 DEMLX \u0644\u0646\u062A\u0645\u0643\u0651\u0646 \u0645\u0646 \u0627\u0644\u0631\u062F\u0651 \u0639\u0644\u064A\u0643.', pending: '\u0623\u064A\u0646 \u062A\u064F\u062D\u0641\u064E\u0638 \u0627\u0644\u0631\u0633\u0627\u0626\u0644 \u0648\u0644\u0623\u064A \u0645\u062F\u0629 \u0648\u0645\u0646 \u064A\u0645\u0643\u0646\u0647 \u0642\u0631\u0627\u0621\u062A\u0647\u0627. \u064A\u064F\u0630\u0643\u064E\u0631 \u0647\u0646\u0627 \u0642\u0628\u0644 \u0641\u062A\u062D \u0627\u0644\u0646\u0645\u0648\u0630\u062C.' },
      { h: '\u0627\u0644\u062D\u0633\u0627\u0628\u0627\u062A \u0648\u0627\u0644\u062A\u0642\u062F\u0651\u0645 \u0648\u0627\u0644\u0645\u0631\u0634\u062F \u0627\u0644\u0630\u0643\u064A', p: '\u0647\u0630\u0647 \u0642\u064A\u062F \u0627\u0644\u0628\u0646\u0627\u0621.', pending: '\u0645\u0627 \u062A\u062D\u0641\u0638\u0647 \u0648\u0623\u064A\u0646 \u0648\u0644\u0623\u064A \u0645\u062F\u0629\u060C \u0648\u0645\u0627 \u0627\u0644\u062C\u0647\u0627\u062A \u0627\u0644\u062A\u064A \u062A\u0639\u0627\u0644\u062C\u0647\u060C \u0628\u0645\u0627 \u0641\u064A\u0647\u0627 \u0645\u0632\u0648\u0651\u062F \u0627\u0644\u0630\u0643\u0627\u0621 \u0627\u0644\u0627\u0635\u0637\u0646\u0627\u0639\u064A \u0644\u0644\u0645\u0631\u0634\u062F. \u064A\u064F\u0630\u0643\u064E\u0631 \u0647\u0646\u0627 \u0642\u0628\u0644 \u0641\u062A\u062D\u0647\u0627.' },
      { h: '\u062E\u064A\u0627\u0631\u0627\u062A\u0643', p: '\u063A\u064A\u0651\u0631 \u0625\u0639\u062F\u0627\u062F\u0627\u062A \u0645\u0644\u0641\u0627\u062A \u062A\u0639\u0631\u064A\u0641 \u0627\u0644\u0627\u0631\u062A\u0628\u0627\u0637 \u0641\u064A \u0623\u064A \u0648\u0642\u062A \u0645\u0646 \u062A\u0630\u064A\u064A\u0644 \u0627\u0644\u0635\u0641\u062D\u0629\u060C \u0648\u0627\u0645\u0633\u062D \u0628\u064A\u0627\u0646\u0627\u062A \u0647\u0630\u0627 \u0627\u0644\u0645\u0648\u0642\u0639 \u0645\u0646 \u0625\u0639\u062F\u0627\u062F\u0627\u062A \u0645\u062A\u0635\u0641\u062D\u0643.' },
    ],
  },
  terms: {
    title: '\u0634\u0631\u0648\u0637 \u0627\u0644\u0627\u0633\u062A\u062E\u062F\u0627\u0645',
    draftHead: '\u0645\u0633\u0648\u0651\u062F\u0629 \u0642\u064A\u062F \u0627\u0644\u0645\u0631\u0627\u062C\u0639\u0629\u060C \u063A\u064A\u0631 \u0633\u0627\u0631\u064A\u0629 \u0628\u0639\u062F.',
    draftBody: '\u0647\u0630\u0647 \u0645\u0644\u0627\u062D\u0638\u0627\u062A \u0639\u0645\u0644 \u0648\u0644\u064A\u0633\u062A \u0634\u0631\u0648\u0637 \u0627\u0644\u0627\u0633\u062A\u062E\u062F\u0627\u0645 \u0628\u0639\u062F. \u0633\u062A\u0631\u0627\u062C\u0639 DEMLX \u0627\u0644\u0634\u0631\u0648\u0637 \u0627\u0644\u0646\u0647\u0627\u0626\u064A\u0629 \u0648\u062A\u0639\u062A\u0645\u062F\u0647\u0627 \u0642\u0628\u0644 \u0641\u062A\u062D \u0627\u0644\u062D\u0633\u0627\u0628\u0627\u062A.',
    pending: '\u0642\u064A\u062F \u0627\u0644\u0625\u0643\u0645\u0627\u0644',
    sections: [
      { h: '\u0647\u0630\u0647 \u0627\u0644\u0646\u0633\u062E\u0629 \u0627\u0644\u062A\u062C\u0631\u064A\u0628\u064A\u0629', p: '\u0647\u0630\u0627 \u0627\u0644\u0645\u0648\u0642\u0639 \u0646\u0633\u062E\u0629 \u062A\u062C\u0631\u064A\u0628\u064A\u0629 \u0645\u0646 DEMLX. \u0642\u062F \u062A\u062A\u063A\u064A\u0651\u0631 \u0627\u0644\u062F\u0631\u0648\u0633 \u0648\u0627\u0644\u062A\u0645\u0627\u0631\u064A\u0646 \u0648\u0627\u0644\u0627\u062E\u062A\u0628\u0627\u0631\u0627\u062A. \u062A\u0633\u062C\u064A\u0644 \u0627\u0644\u062F\u062E\u0648\u0644 \u0647\u0646\u0627 \u064A\u0628\u062F\u0623 \u062C\u0644\u0633\u0629 \u062A\u062C\u0631\u0628\u0629 \u0641\u064A \u0647\u0630\u0627 \u0627\u0644\u0645\u062A\u0635\u0641\u062D \u0641\u0642\u0637: \u062D\u0633\u0627\u0628\u0627\u062A DEMLX \u0644\u0645 \u062A\u064F\u0641\u062A\u062D \u0628\u0639\u062F.' },
      { h: '\u0627\u0644\u0645\u062D\u062A\u0648\u0649 \u0627\u0644\u062A\u0639\u0644\u064A\u0645\u064A', p: '\u0627\u0644\u062F\u0648\u0631\u0627\u062A \u0645\u0642\u062F\u0651\u0645\u0629 \u0644\u0644\u062A\u0639\u0644\u0651\u0645 \u0645\u0646\u0647\u0627.', pending: '\u0643\u064A\u0641 \u064A\u0645\u0643\u0646 \u0625\u0639\u0627\u062F\u0629 \u0627\u0633\u062A\u062E\u062F\u0627\u0645 \u0627\u0644\u0645\u062D\u062A\u0648\u0649 \u0623\u0648 \u0645\u0634\u0627\u0631\u0643\u062A\u0647.' },
      { h: '\u0627\u0633\u062A\u062E\u062F\u0627\u0645 DEMLX', p: '\u0627\u0644\u062D\u0633\u0627\u0628\u0627\u062A \u0648\u0627\u0644\u062A\u0633\u0644\u064A\u0645\u0627\u062A \u0648\u0627\u0644\u0645\u0631\u0634\u062F \u0648\u0645\u0633\u0627\u062D\u0627\u062A \u0627\u0644\u0645\u062C\u062A\u0645\u0639 \u0642\u064A\u062F \u0627\u0644\u0628\u0646\u0627\u0621.', pending: '\u0642\u0648\u0627\u0639\u062F \u0643\u0644 \u0645\u0646\u0647\u0627\u060C \u062A\u064F\u0643\u062A\u0628 \u0642\u0628\u0644 \u0641\u062A\u062D\u0647.' },
      { h: '\u0627\u0644\u062A\u0648\u0627\u0635\u0644', p: `\u0644\u0623\u064A \u0633\u0624\u0627\u0644 \u0639\u0646 \u0647\u0630\u0647 \u0627\u0644\u0634\u0631\u0648\u0637 \u0627\u062A\u0635\u0644 \u0628\u0627\u0644\u0631\u0642\u0645 \u2066${TEL}\u2069.` },
    ],
  },
};

export const LEGAL: Record<Locale, Docs> = { en, fr: frenchSpaces(fr), ar };
