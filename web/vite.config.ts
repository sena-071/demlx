import { readFileSync } from 'node:fs';
import { defineConfig } from 'vite';
import type { Plugin } from 'vite';
import react from '@vitejs/plugin-react';
import { fileURLToPath, URL } from 'node:url';

const DATA = ['courses', 'curricula', 'lessons', 'quizzes'] as const;
const dataFile = (name: string) => fileURLToPath(new URL(`./public/data/${name}.json`, import.meta.url));

/**
 * `virtual:demlx-catalogue` — the public outline of the course library.
 *
 * The home page lists every course, module and lesson title and states how
 * much there is, and none of that should cost a visitor the 1.4 MB lesson
 * file. It is read from public/data here, at build time, so the page and
 * the library cannot disagree. Titles and totals only: no lesson text, no
 * exercise checks or solutions, no quiz questions.
 */
function catalogue(): Plugin {
  const ID = 'virtual:demlx-catalogue';
  const RESOLVED = `\0${ID}`;

  return {
    name: 'demlx-catalogue',
    resolveId: id => (id === ID ? RESOLVED : undefined),
    load(id) {
      if (id !== RESOLVED) return undefined;
      const [courses, curricula, lessons, quizzes] = DATA.map(name => {
        this.addWatchFile(dataFile(name));
        return JSON.parse(readFileSync(dataFile(name), 'utf8'));
      });

      const outline = Object.values<any>(courses).map(course => ({
        id: course.id,
        title: course.title,
        track: course.stage,
        level: course.difficulty,
        modules: curricula[course.id].map((module: any) => ({
          title: module.title,
          lessons: module.lessons.filter((item: any) => item.type !== 'quiz').map((item: any) => item.title),
          quiz: module.lessons.some((item: any) => item.type === 'quiz'),
        })),
      }));

      const counts = {
        courses: outline.length,
        modules: outline.reduce((n, course) => n + course.modules.length, 0),
        lessons: Object.keys(lessons).length,
        exercises: Object.values<any>(lessons)
          .reduce((n, lesson) => n + lesson.blocks.filter((b: any) => b.type === 'exercise').length, 0),
        questions: Object.values<any>(quizzes)
          .reduce((n, quiz) => n + (quiz.question_count ?? quiz.questions.length), 0),
      };

      return `export const outline = ${JSON.stringify(outline)};\nexport const counts = ${JSON.stringify(counts)};`;
    },
  };
}

// DEMLX front end — React + TypeScript + vanilla CSS, no CSS framework.
export default defineConfig({
  plugins: [react(), catalogue()],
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
