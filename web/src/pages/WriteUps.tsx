import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { usePageTitle } from '@/hooks/usePageTitle';

/** Nothing published yet, and the page says so in one line. */
export default function WriteUps() {
  usePageTitle('Write-ups');

  return (
    <div className="wrap">
      <Reveal as="section" className="soon">
        <span className="soon-glyph" aria-hidden="true"><Icon name="fileLines" /></span>
        <h1>Write-ups are coming soon.</h1>
        <p>Short pieces on how the work is really done. Nothing published yet.</p>
      </Reveal>
    </div>
  );
}
