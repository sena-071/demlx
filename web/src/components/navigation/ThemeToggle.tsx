import { Icon } from '@/components/ui/Icon';
import { useTheme } from '@/app/ThemeProvider';

/**
 * One button, two glyphs: the sun and moon cross-fade with the theme.
 * The new theme is revealed as a circle opening out of this button, so the
 * click is passed along as the origin.
 */
export function ThemeToggle() {
  const { theme, toggle } = useTheme();

  return (
    <button
      className="icon-btn theme-btn"
      id="theme-btn"
      type="button"
      aria-pressed={theme === 'light'}
      aria-label={theme === 'light' ? 'Switch to dark mode' : 'Switch to light mode'}
      onClick={e => {
        const r = e.currentTarget.getBoundingClientRect();
        toggle({ x: r.left + r.width / 2, y: r.top + r.height / 2 });
      }}
    >
      <Icon name="moon" className="moon" />
      <Icon name="sun" className="sun" />
    </button>
  );
}
