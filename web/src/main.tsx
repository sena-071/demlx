import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import App from './App';
import './styles/index.css';
import { applyLocale, locale } from '@/services/locale';

const container = document.getElementById('root');
if (!container) throw new Error('#root is missing from index.html');

applyLocale(locale.get());

createRoot(container).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
