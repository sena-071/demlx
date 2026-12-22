/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Base URL of the future API. Empty means "read the static content". */
  readonly VITE_API_BASE?: string;
  /** "on" once POST /api/v1/contact exists on this origin (services/contact.ts) */
  readonly VITE_CONTACT_FORM?: string;
  /** Google reCAPTCHA v2 public site key; the secret stays on the server */
  readonly VITE_RECAPTCHA_SITE_KEY?: string;
  /** the contact address, shown as pending until VITE_CONTACT_EMAIL_LIVE=on */
  readonly VITE_CONTACT_EMAIL?: string;
  readonly VITE_CONTACT_EMAIL_LIVE?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
