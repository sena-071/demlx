import { existsSync, readFileSync } from 'node:fs';
import { defineConfig } from 'vite';
import type { Plugin } from 'vite';
import react from '@vitejs/plugin-react';
import { fileURLToPath, URL } from 'node:url';

const dataFile = (name: string) => fileURLToPath(new URL(`./public/data/${name}.json`, import.meta.url));

/**
 * `virtual:demlx-counts`: the four numbers in the home page's stat strip,
 * counted from public/data at build time with the same rules as
 * libraryCounts() in services/content.ts. The home page should not make a
 * first-time visitor download the 1.2 MB lesson file to show four numbers,
 * nor show zeros while it arrives.
 */
function counts(): Plugin {
  const ID = 'virtual:demlx-counts';
  const RESOLVED = `\0${ID}`;
  return {
    name: 'demlx-counts',
    resolveId: id => (id === ID ? RESOLVED : undefined),
    load(id) {
      if (id !== RESOLVED) return undefined;
      const [courses, lessons, quizzes] = ['courses', 'lessons', 'quizzes'].map(name => {
        this.addWatchFile(dataFile(name));
        return JSON.parse(readFileSync(dataFile(name), 'utf8'));
      });
      /* the MLOps course is served from its own file until the API registers it; learners see it, so it counts */
      const extra = existsSync(dataFile('mlops')) ? JSON.parse(readFileSync(dataFile('mlops'), 'utf8')) : null;
      if (extra) this.addWatchFile(dataFile('mlops'));
      const allLessons = [...Object.values<any>(lessons), ...Object.values<any>(extra?.lessons ?? {})];
      const allQuizzes = [...Object.values<any>(quizzes), ...Object.values<any>(extra?.quizzes ?? {})];
      const result = {
        courses: Object.keys(courses).length + (extra ? 1 : 0),
        lessons: allLessons.length,
        exercises: allLessons.reduce((n, lesson) => n + lesson.blocks.filter((b: any) => b.type === 'exercise').length, 0),
        questions: allQuizzes.reduce((n, quiz) => n + quiz.questions.length, 0),
      };
      return `export const counts = ${JSON.stringify(result)};`;
    },
  };
}

// DEMLX front end — React + TypeScript + vanilla CSS, no CSS framework.
export default defineConfig({
  plugins: [react(), counts()],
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
