import { BrowserRouter } from 'react-router-dom';
import { AppRoutes } from '@/app/routes';
import { ThemeProvider } from '@/app/ThemeProvider';
import { ToastProvider } from '@/app/ToastProvider';
import { usePreferenceEffects } from '@/hooks/usePreferenceEffects';
import { XIntro, claimIntro } from '@/components/layout/XIntro';

/* decided once per page load, before the first render */
const PLAY_INTRO = claimIntro();

function Shell() {
  usePreferenceEffects();
  return <AppRoutes />;
}

export default function App() {
  return (
    <ThemeProvider>
      <ToastProvider>
        {PLAY_INTRO ? <XIntro /> : null}
        <BrowserRouter>
          <Shell />
        </BrowserRouter>
      </ToastProvider>
    </ThemeProvider>
  );
}
