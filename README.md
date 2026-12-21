# DEMLX Academy

The website is a React and TypeScript app in [web/](web/README.md). Vite builds
the site and its static course library. Sign-in is simulated, and learner
progress stays in the current browser.

## Local development

Use Node.js 24 and npm. From the repository root, run

```sh
npm run setup
npm run dev
```

Run `npm run build` to type-check the app and generate `web/dist/`. Use
`npm run preview` to serve that build locally.

## Hosting

Set the Vercel project root to `web`, use the Vite preset, build with
`npm run build`, and publish `dist`. The rewrite in `web/vercel.json`
allows direct visits to React Router pages. Netlify uses `netlify.toml`.

Publish only the built site. The archived projects in `legacy/` and
`_legacy-vanilla-frontend/` are separate from the academy app.
