import { Select } from '@/components/ui/Select';
import { useLocale } from '@/hooks/useLocale';
import { Icon } from '@/components/ui/Icon';
import { locale as localeStore, LOCALES, LOCALE_NAMES, LOCALE_SHORT } from '@/services/locale';
import type { Locale } from '@/services/locale';

/**
 * The language picker. Built on the product's own Select so it gets the
 * listbox keyboard behaviour for free, rather than a second implementation
 * of the same thing. Each option is named in its own language.
 */
export function LocaleSwitch({ className }: { className?: string }) {
  const current = useLocale();

  return (
    <div className={`lang-sel${className ? ` ${className}` : ''}`}>
      <Select<Locale>
        options={LOCALES.map(code => ({ value: code, label: LOCALE_NAMES[code] }))}
        value={current}
        onChange={next => localeStore.set(next)}
        label="Language"
        leading={<Icon name="globe" className="lang-glyph" />}
        triggerLabel={LOCALE_SHORT[current]}
      />
    </div>
  );
}
