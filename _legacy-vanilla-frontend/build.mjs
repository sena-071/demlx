/* ============================================================
   DELMX frontend build — no dependencies.
   Assembles src/pages/*.html into static pages using src/layout*.html,
   and copies css/js into assets/. Run:  node build.mjs
   ============================================================ */
import { readFile, writeFile, readdir, mkdir, cp, rm } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, 'src');
const out = here;

/* ---------- icon set: Font Awesome 6, one class map for the whole site ---------- */
export const ICONS = {
  home: 'fa-solid fa-house',
  path: 'fa-solid fa-route',
  courses: 'fa-solid fa-layer-group',
  quiz: 'fa-solid fa-circle-question',
  assessment: 'fa-solid fa-clipboard-check',
  challenge: 'fa-solid fa-bolt',
  leaderboard: 'fa-solid fa-ranking-star',
  resources: 'fa-solid fa-folder-open',
  overview: 'fa-solid fa-compass',
  events: 'fa-solid fa-calendar-days',
  community: 'fa-solid fa-user-group',
  profile: 'fa-solid fa-user',
  menu: 'fa-solid fa-bars',
  close: 'fa-solid fa-xmark',
  sun: 'fa-solid fa-sun',
  moon: 'fa-solid fa-moon',
  arrow: 'fa-solid fa-arrow-right-long',
  back: 'fa-solid fa-arrow-left-long',
  eye: 'fa-solid fa-eye',
  eyeOff: 'fa-solid fa-eye-slash',
  upload: 'fa-solid fa-arrow-up-from-bracket',
  idcard: 'fa-regular fa-id-card',
  gear: 'fa-solid fa-gear',
  trash: 'fa-solid fa-trash-can',
  play2: 'fa-solid fa-circle-play',
  chevron: 'fa-solid fa-chevron-down',
  chevronR: 'fa-solid fa-chevron-right',
  check: 'fa-solid fa-check',
  copy: 'fa-regular fa-copy',
  search: 'fa-solid fa-magnifying-glass',
  play: 'fa-solid fa-play',
  spark: 'fa-solid fa-seedling',
  book: 'fa-solid fa-book-open',
  code: 'fa-solid fa-code',
  database: 'fa-solid fa-database',
  brain: 'fa-solid fa-brain',
  target: 'fa-solid fa-bullseye',
  clock: 'fa-regular fa-clock',
  flag: 'fa-solid fa-flag',
  logout: 'fa-solid fa-right-from-bracket',
  alert: 'fa-solid fa-circle-exclamation',
  info: 'fa-solid fa-circle-info',
  lock: 'fa-solid fa-lock',
  certificate: 'fa-solid fa-award',
  refresh: 'fa-solid fa-rotate-right',
  mail: 'fa-solid fa-envelope',
  pin: 'fa-solid fa-location-dot',
  send: 'fa-solid fa-paper-plane',
  instagram: 'fa-brands fa-instagram',
  linkedin: 'fa-brands fa-linkedin-in',
  discord: 'fa-brands fa-discord',
  whatsapp: 'fa-brands fa-whatsapp',
  tiktok: 'fa-brands fa-tiktok',
  sponsor: 'fa-solid fa-hand-holding-heart',
  megaphone: 'fa-solid fa-bullhorn',
  terminal: 'fa-solid fa-terminal',
  users: 'fa-solid fa-users',
};
const icon = (name, cls = '') => {
  const extra = cls.split(/\s+/).filter(c => c && c !== 'ic').join(' ');
  return `<i class="${ICONS[name] || 'fa-solid fa-circle'} ic${extra ? ' ' + extra : ''}" aria-hidden="true"></i>`;
};

/* ---------- brand lockup: the official mark + the DELMX wordmark ----------
   The mark is the supplied brand asset (transparent PNG, never restyled).
   The X is drawn as an outlined letterform so it keeps the original DELMX
   treatment: hollow interior, not a solid glyph.                          */
const WORDMARK_X = `<svg class="wx" viewBox="0 0 100 120" fill="none" aria-hidden="true" focusable="false">
          <path d="M0 0h30l20 34.3L70 0h30L65 60l35 60H70l-20-34.3L30 120H0l35-60z"
                stroke="currentColor" stroke-width="10" stroke-linejoin="round"/>
        </svg>`;
const brand = (cls = '') => `<img class="mark" src="assets/brand/delmx-mark.png" width="512" height="504" alt="" decoding="async">
        <span class="wordmark${cls ? ' ' + cls : ''}">DELM${WORDMARK_X}<span class="sr">X</span></span>`;
const BRAND = brand();

/* ---------- template helpers ---------- */
function applyIcons(html) {
  return html.replace(/\{\{icon:([a-zA-Z]+)(?::([\w\s-]+))?\}\}/g, (_, name, cls) => icon(name, cls || 'ic'));
}
function fill(template, vars) {
  return template.replace(/\{\{(\w+)\}\}/g, (m, key) => (key in vars ? vars[key] : m));
}

async function readPages() {
  const dir = join(src, 'pages');
  const files = (await readdir(dir)).filter(f => f.endsWith('.html'));
  const pages = [];
  for (const file of files) {
    const raw = await readFile(join(dir, file), 'utf8');
    const m = raw.match(/^<!--meta\s*([\s\S]*?)-->/);
    if (!m) throw new Error(`${file}: missing <!--meta {...}--> block`);
    const meta = JSON.parse(m[1]);
    pages.push({ file, meta, body: raw.slice(m[0].length).trim() });
  }
  return pages;
}

async function build() {
  const layouts = {
    app: await readFile(join(src, 'layout.html'), 'utf8'),
    home: await readFile(join(src, 'layout-home.html'), 'utf8'),
    auth: await readFile(join(src, 'layout-auth.html'), 'utf8'),
  };
  const pages = await readPages();

  // assets
  await rm(join(out, 'assets/css'), { recursive: true, force: true });
  await rm(join(out, 'assets/js'), { recursive: true, force: true });
  await mkdir(join(out, 'assets'), { recursive: true });
  await cp(join(src, 'css'), join(out, 'assets/css'), { recursive: true });
  await cp(join(src, 'js'), join(out, 'assets/js'), { recursive: true });

  for (const page of pages) {
    const { meta, body, file } = page;
    const layout = layouts[meta.layout || 'app'];
    const crumb = meta.crumb ?? meta.title;
    let html = fill(layout, {
      TITLE: meta.title,
      DESC: meta.desc || 'Learn data engineering and machine learning by building real pipelines and models.',
      BODYCLASS: meta.bodyClass || '',
      CRUMB: crumb
        ? `<a href="index.html">DELMX</a><span aria-hidden="true">/</span><span class="here">${crumb}</span>`
        : '<span class="here">DELMX</span>',
      CONTENT: body,
      SCRIPT: meta.script ? `<script type="module" src="assets/js/pages/${meta.script}.js"></script>` : '',
      BRAND,
      READLINE: meta.readingLine ? '<div class="read-line" aria-hidden="true"></div>' : '',
    });
    // active navigation item, in the sidebar and in the top bar
    if (meta.nav) {
      html = html.replace(new RegExp(`(<a class="nav-link"[^>]*data-key="${meta.nav}")`), '$1 aria-current="page"');
      html = html.replace(new RegExp(`(<a href="[^"]*" data-key="${meta.nav}")`), '$1 aria-current="page"');
    }
    html = applyIcons(html);
    const name = file.replace(/\.html$/, '') + '.html';
    await writeFile(join(out, name), html, 'utf8');
  }

  const names = pages.map(p => p.file.replace(/\.html$/, '')).sort();
  console.log(`built ${pages.length} pages: ${names.join(', ')}`);
  if (!existsSync(join(out, 'assets/data/courses.json'))) {
    console.warn('warning: assets/data/*.json missing — run legacy/_export_content.php');
  }
}

build().catch(err => { console.error(err); process.exit(1); });
