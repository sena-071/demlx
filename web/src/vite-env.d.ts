/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Base URL of the future API. Empty means "read the static content". */
  readonly VITE_API_BASE?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
