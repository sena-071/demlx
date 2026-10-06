import { Icon } from '@/components/ui/Icon';
import { useTheme } from '@/app/ThemeProvider';

/** One button, two glyphs: the sun and moon cross-fade with the theme. */
export function ThemeToggle() {
  const { theme, toggle } = useTheme();
  return (
    <button
      className="icon-btn theme-btn"
      id="theme-btn"
      type="button"
      aria-pressed={theme === 'light'}
      aria-label={theme === 'light' ? 'Switch to dark mode' : 'Switch to light mode'}
      onClick={toggle}
    >
      <Icon name="moon" className="moon" />
      <Icon name="sun" className="sun" />
    </button>
  );
}
