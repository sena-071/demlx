import { BrowserRouter } from 'react-router-dom';
import { AppRoutes } from '@/app/routes';
import { ThemeProvider } from '@/app/ThemeProvider';
import { ToastProvider } from '@/app/ToastProvider';
import { usePreferenceEffects } from '@/hooks/usePreferenceEffects';

function Shell() {
  usePreferenceEffects();
  return <AppRoutes />;
}

export default function App() {
  return (
    <ThemeProvider>
      <ToastProvider>
        <BrowserRouter>
          <Shell />
        </BrowserRouter>
      </ToastProvider>
    </ThemeProvider>
  );
}
