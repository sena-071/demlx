# DEMLX — front end

The DEMLX learning platform: one ordered path from a first line of Python to
data engineering and machine learning.

React + TypeScript + Vite, with the DEMLX design system written in plain CSS.
No CSS framework, no component library.

---

## Getting started

```bash
npm install     # once
npm run dev     # http://localhost:5173
npm run build   # typecheck, then bundle into dist/
npm run preview # serve the built bundle
```

`npm run typecheck` runs TypeScript on its own.

Node 20.19+ or 22.12+ is required (Vite 8).

---

## What this is, and what it is not

This repository is **front end only**. There is no backend, no database and no
API yet.

* Course content is read from static JSON in `public/data/`, exported from the
  existing course library.
* Learner progress, the session and the preferences live in `localStorage`, so
  every screen works end to end without a server.
* Sign-in and registration are **simulated**. No credential is checked and none
  is stored. The forms only record that somebody signed in, so the product
  shell can appear.

Everything that needs a server says so where it appears, rather than pretending
to work.

---

## Project structure

```
web/
├── index.html              the single HTML entry; theme is set before first paint
├── public/
│   ├── data/               course library JSON (courses, curricula, lessons, quizzes)
│   ├── brand/              the DEMLX mark
│   └── .htaccess           SPA rewrite, for serving dist/ from Apache
└── src/
    ├── main.tsx            mounts React
    ├── App.tsx             providers and the router
    ├── app/                routes, theme provider, toast provider
    ├── components/
    │   ├── layout/         AppLayout, PublicLayout, AuthLayout, footers
    │   ├── navigation/     Sidebar, Topbar, HomeNavbar, GlobalSearch, ThemeToggle
    │   ├── ui/             Button, Card, Badge, Modal, Tabs, Field, Progress, …
    │   └── learning/       CourseCard, LessonBlocks, ExerciseBlock, CodeBlock, …
    ├── features/           page-sized pieces: home sections, profile panels
    ├── pages/              one component per route
    ├── hooks/              useContent, useProgress, useSession, useReveal, …
    ├── services/           content, progress, session, preferences, leaderboard, api
    ├── data/               static typed data: icons, tracks, navigation, resources
    ├── lib/                descent canvas, syntax highlighting, formatting, store
    ├── styles/             the design system, plain CSS
    └── types/              every domain type in one place
```

### Where things live

| You want to change… | Go to |
| --- | --- |
| A page | `src/pages/` |
| A shared component | `src/components/ui/` or `components/learning/` |
| The sidebar or the bars | `src/components/navigation/` |
| Colours, spacing, type | `src/styles/variables.css` |
| Anything visual | `src/styles/` |
| Mock or static data | `src/data/` and `public/data/` |
| Future API calls | `src/services/` |
| A type | `src/types/index.ts` |

---

## Styles

Plain CSS with custom properties, imported once in `src/main.tsx` through
`styles/index.css`. The order matters and is enforced by that file:

```
variables.css    design tokens: colour, type, spacing, radii, motion
base.css         reset, typography, small utilities
layout.css       the shell, the bars, the footer, page grids
components.css   buttons, cards, forms, feedback, code, motion
responsive.css   the rail and drawer overrides, last so they win
pages.css        page-level compositions
```

Every colour comes from a token, for example:

```css
:root {
  --red: #FF0000;
  --bg: #0A0A0B;
  --surface: #111113;
  --ink: #FFFFFF;
  --line: #232327;
  --r-md: 10px;
}
```

Light mode is a second, hand-designed set of the same tokens under
`:root[data-theme="light"]` — never an inversion.

---

## Data and state

| Concern | Module | Storage key |
| --- | --- | --- |
| Course library | `services/content.ts` | fetched from `public/data/` |
| Learner progress | `services/progress.ts` | `demlx.demo.v1` |
| Session | `services/session.ts` | `demlx.session.v1` |
| Preferences | `services/preferences.ts` | `demlx.prefs.v1` |
| Notifications | `services/notifications.ts` | `demlx.notices.v1` |
| Leaderboard | `services/leaderboard.ts` | none yet — see below |

The three local stores are immutable and observable, and React reads them with
`useSyncExternalStore` through `useProgress`, `useSession` and `usePreferences`.
Components never touch `localStorage` directly.

---

## Ready for the API

`src/services/api.ts` is the single boundary. It already carries the planned
endpoints and a `getJson` helper; `VITE_API_BASE` switches the app from static
files to a real server.

```
GET  /courses                  GET  /progress
GET  /courses/:id/curriculum   POST /progress
GET  /lessons/:id              GET  /profile
GET  /quizzes                  GET  /leaderboard
POST /quizzes/:id/submit       GET  /notifications
GET  /assessments              POST /notifications/:id/read
POST /assessments/:id/submit   POST /notifications/read-all
```

To connect the backend, change the body of `loadLibrary()` in
`services/content.ts`, `loadBoard()` in `services/leaderboard.ts` and the
persistence pair inside `services/progress.ts`. No component has to change.

---

## Routes

| Path | Page | Access |
| --- | --- | --- |
| `/` | Home | public |
| `/login`, `/register` | Sign in, Create account | public |
| `/path` | The learning path | signed in |
| `/courses`, `/courses/:courseId` | Library, course detail | signed in |
| `/lessons/:lessonId` | Lesson | signed in |
| `/quizzes`, `/quizzes/:quizId` | Quiz list, quiz runner | signed in |
| `/assessments`, `/assessments/:trackId` | Assessments, assessment runner | signed in |
| `/overview`, `/challenges`, `/events`, `/leaderboard` | Community | signed in |
| `/resources`, `/about` | Reference, about | signed in |
| `/profile` | My space: progress, achievements, certificates, account, settings | signed in |

Signing out returns to `/`. A guest who opens a protected page is sent to
`/login?next=…` and lands where they were headed.

Pages are lazily imported, so each route is its own chunk and a visitor who
only reads the home page downloads nothing else.

---

## Accessibility

Semantic elements, real buttons and labelled fields throughout. The drawer traps
focus and makes the page behind it inert, tabs follow the ARIA pattern with
arrow-key movement, the modal is a native `<dialog>`, focus states are visible
everywhere, and icons are decorative with the meaning carried by text. Reduced
motion is honoured: the hero renders a single still frame and the reveals do not
animate.
