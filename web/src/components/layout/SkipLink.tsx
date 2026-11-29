import { useCopy } from '@/hooks/useLocale';

/** The first thing in the tab order on every layout: a way past the chrome. */
export function SkipLink() {
  const t = useCopy();
  return <a className="skip" href="#content">{t.a11y.skip}</a>;
}
