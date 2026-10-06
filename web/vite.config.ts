import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { fileURLToPath, URL } from 'node:url';

// DEMLX front end — React + TypeScript + vanilla CSS, no CSS framework.
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
  server: { port: 5173, open: false },
  build: {
    outDir: 'dist',
    sourcemap: false,
    // pages are lazily imported, so the bundler already splits them per route
  },
});
