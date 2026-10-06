<?php
session_start();

// ─── Session / utilisateur ─────────────────────────────────────────────
// NOTE : à connecter à votre vraie table `eleves` plus tard.
$eleve_connecte = isset($_SESSION['eleve_nom']);
$eleve_nom = $_SESSION['eleve_nom'] ?? null;

// ─── Données dynamiques (à terme : requêtes SQL) ───────────────────────
$stats = [
    ['valeur' => '12',  'label' => 'Courses',        'couleur' => '#F2A838', 'icone' => 'book'],
    ['valeur' => '87',  'label' => 'Quizzes solved',  'couleur' => '#E8291B', 'icone' => 'trophy'],
    ['valeur' => '156', 'label' => 'Days learning',   'couleur' => '#4C8EF7', 'icone' => 'calendar'],
];

$etapes = [
    ['num' => '01', 'titre' => 'Data Engineering', 'desc' => 'Collect, store, and process data at scale.',              'progres' => 66, 'couleur' => '#E8291B', 'icone' => 'db'],
    ['num' => '02', 'titre' => 'Machine Learning',  'desc' => 'Train models and make accurate predictions.',            'progres' => 45, 'couleur' => '#A466E8', 'icone' => 'brain'],
    ['num' => '03', 'titre' => 'MLOps',             'desc' => 'Deploy, monitor, and improve ML models in production.',  'progres' => 30, 'couleur' => '#4C8EF7', 'icone' => 'cloud'],
];

// ─── Bibliothèque d'icônes (SVG inline, stroke="currentColor") ─────────
$icones = [
    'book'     => '<path d="M3 4a1 1 0 011-1h4a2 2 0 012 2 2 2 0 012-2h4a1 1 0 011 1v11a1 1 0 01-1 1h-4a2 2 0 00-2 2 2 2 0 00-2-2H4a1 1 0 01-1-1V4z" stroke="currentColor" stroke-width="1.5"/>',
    'code'     => '<path d="M7 6L3 10l4 4M13 6l4 4-4 4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>',
    'trophy'   => '<path d="M6 3h8v4a4 4 0 01-8 0V3z" stroke="currentColor" stroke-width="1.5"/><path d="M6 4H3v1a3 3 0 003 3M14 4h3v1a3 3 0 01-3 3M10 11v3M7 17h6l-1-3H8l-1 3z" stroke="currentColor" stroke-width="1.4"/>',
    'calendar' => '<rect x="3" y="4" width="14" height="12" rx="1" stroke="currentColor" stroke-width="1.5"/><path d="M3 8h14M7 2v4M13 2v4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>',
    'db'       => '<path d="M4 6c0-1.1 2.7-2 6-2s6 .9 6 2-2.7 2-6 2-6-.9-6-2z" stroke="currentColor" stroke-width="1.4"/><path d="M4 6v8c0 1.1 2.7 2 6 2s6-.9 6-2V6" stroke="currentColor" stroke-width="1.4"/><path d="M4 10c0 1.1 2.7 2 6 2s6-.9 6-2" stroke="currentColor" stroke-width="1.4"/>',
    'brain'    => '<path d="M6 12c-1-1-1-3 0-4M14 12c1-1 1-3 0-4M10 3c-3 0-4 2-4 4 0 1 0 2-1 3 1 1 1 2 1 3 0 2 1 4 4 4s4-2 4-4c0-1 0-2 1-3-1-1-1-2-1-3 0-2-1-4-4-4z" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/>',
    'cloud'    => '<path d="M6 14a3 3 0 01-1-5.8A4 4 0 0113 6a3.5 3.5 0 011 6.9" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/><path d="M10 10v5M8 13l2 2 2-2" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>',
    'folder'   => '<path d="M3 6a1 1 0 011-1h3l1 2h8a1 1 0 011 1v6a1 1 0 01-1 1H4a1 1 0 01-1-1V6z" stroke="currentColor" stroke-width="1.4"/>',
];
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>About — DELMX</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@500;700;800&family=Inter:wght@400;500;600&family=Space+Mono:wght@700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
<style>
  :root {
    --bg-1: #160705;
    --bg-2: #0D0605;
    --sidebar-bg: #120807;
    --ink: #F5E9E5;
    --ink-white: #F4F6FB;
    --muted: #B08076;
    --muted-2: #8A6157;
    --border: #4A2C24;
    --red: #E8291B;
    --amber: #F2A838;
    --gold: #F4C542;
    --purple: #A466E8;
    --blue: #4C8EF7;
    --teal: #2FBF9F;
    --radius: 12px;
    --radius-sm: 8px;
    --sidebar-w: 214px;
  }

  html[data-theme="light"] {
    --bg-1: #FFFFFF;
    --bg-2: #F5F3F0;
    --ink: #2B2B2B;
    --ink-white: #1A1A1A;
    --muted: #6B6B6B;
    --muted-2: #999999;
    --border: #D4C4B8;
    --sidebar-bg: #F5F3F0;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }

  html { scrollbar-width: none; -ms-overflow-style: none; }
  html::-webkit-scrollbar { display: none; }

  body {
    font-family: 'Inter', sans-serif;
    color: var(--ink);
    background-color: var(--bg-2);
    min-height: 100vh;
    overflow-x: hidden;
  }
  a { color: inherit; }

  /* ---------- Sidebar ---------- */
  aside.sidebar {
    position: fixed;
    left: 0; top: 0; bottom: 0;
    width: var(--sidebar-w);
    background: var(--sidebar-bg);
    border-right: 1px solid var(--border);
    padding: 1rem 0.8rem 1.5rem;
    z-index: 30;
    overflow-y: auto; overflow-x: hidden;
    scrollbar-width: none; -ms-overflow-style: none;
    display: flex;
    flex-direction: column;
    transition: transform 0.25s ease;
  }

  .sb-logo { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 3rem; }
  .sb-logo svg { display: block; }

  .sb-close {
    display: none;
    background: none;
    border: none;
    color: var(--muted);
    cursor: pointer;
    padding: 4px;
  }

  nav.sb-nav { flex: 1; }
  .sb-group { display: flex; flex-direction: column; gap: 0.15rem; }
  .sb-group:not(:first-child) { margin-top: 0.8rem; }

  .sb-label {
    font-size: 0.74rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--muted-2);
    padding: 0 0.5rem;
    margin-bottom: 0.3rem;
  }

  .sb-link {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    padding: 0.55rem 0.65rem;
    border-radius: var(--radius-sm);
    font-size: 0.9rem;
    color: var(--muted);
    text-decoration: none;
    line-height: 1.3;
    border: 1px solid transparent;
    transition: all 0.2s ease;
  }



  .sb-link:hover, .sb-link:focus-visible { background: rgba(255,255,255,0.03); color: #F4C542; }
  .sb-link.active { 
    background: rgba(255,255,255,0.03);
    border: 1px solid transparent;
    color: #F4C542;
    font-weight: 600;
  }
  .sb-link .ic { width: 16px; font-size: 0.92rem; text-align: center; flex-shrink: 0; }

  .sb-login-btn {
    display: flex;
    align-items: center;
    justify-content: flex-start;
    gap: 9px;
    padding: 8px 10px;
    margin-top: 1.5rem;
    background: transparent;
    color: var(--muted);
    border: none;
    border-radius: 6px;
    font-weight: 500;
    font-size: 0.9rem;
    letter-spacing: 0.5px;
    cursor: pointer;
    text-decoration: none;
    font-family: inherit;
    transition: all 0.2s ease;
    width: 100%;
  }
  .sb-login-btn:hover, .sb-login-btn:focus-visible {
    background: rgba(255,255,255,0.03);
    color: #F4C542;
  }
  @media (max-height: 900px) {
    .sb-group { margin-bottom: 0.4rem; }
    .sb-link { padding: 0.3rem 0.52rem; }
    .sb-logo { margin-bottom: 1.4rem; }
  }

  .sb-overlay {
    display: none;
    position: fixed; inset: 0;
    background: rgba(0,0,0,0.55);
    z-index: 20;
  }

  /* ---------- Main shell ---------- */
  .main-shell { position: relative; z-index: 1; margin-left: var(--sidebar-w); padding: 1.5rem 2rem 4rem; }

  /* ---------- Top bar ---------- */
  .topbar {
    display: flex; align-items: center; gap: 1.25rem; margin-bottom: 2.25rem; flex-wrap: wrap;
    position: sticky; top: 0; z-index: 25; background: var(--bg-2);
    padding: 0.9rem 0; margin-top: -0.9rem;
    transition: box-shadow 0.25s ease, border-color 0.25s ease;
    border-bottom: 1px solid transparent;
  }
  .topbar.scrolled { box-shadow: 0 8px 20px rgba(0,0,0,0.35); border-bottom-color: var(--border); }

  .theme-toggle {
    background: transparent;
    border: none;
    color: var(--muted);
    font-size: 1.1rem;
    cursor: pointer;
    padding: 0;
    border-radius: 0;
    transition: color 0.3s ease;
    display: flex;
    align-items: center;
    justify-content: center;
    width: auto;
    height: auto;
  }
  .theme-toggle:hover {
    color: var(--gold);
  }
  .theme-toggle:focus-visible {
    outline: 2px solid var(--amber);
    outline-offset: 2px;
  }

  .menu-btn {
    display: none;
    background: transparent;
    border: 1px solid var(--border);
    color: var(--ink);
    border-radius: var(--radius-sm);
    padding: 0.5rem;
    cursor: pointer;
    transition: border-color 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease;
  }
  .menu-btn:hover { border-color: var(--red); box-shadow: 0 4px 12px rgba(0,0,0,0.3), 0 0 14px rgba(232,41,27,0.25); transform: translateY(-2px); }

  .search-box {
    flex: 1;
    min-width: 220px;
    max-width: 380px;
    display: flex;
    align-items: center;
    gap: 0.6rem;
    background: rgba(255,255,255,0.03);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 0.55rem 1rem;
  }

  .search-box svg { flex-shrink: 0; color: var(--muted-2); }

  #search-input {
    background: none; border: none; outline: none;
    color: var(--ink); font-family: inherit; font-size: 0.85rem;
    width: 100%;
  }
  #search-input::placeholder { color: var(--muted-2); }

  #search-status { font-size: 0.72rem; color: var(--muted-2); margin-top: 0.4rem; min-height: 1em; }

  .top-links { display: flex; gap: 1.3rem; font-size: 0.85rem; margin-left: auto; }
  .top-links a { text-decoration: none; color: var(--muted); transition: color 0.2s ease; }
  .top-links a:hover, .top-links a:focus-visible { color: var(--gold); }.btn-ghost {
    background: transparent; border: 1px solid var(--border); color: var(--ink);
    font-size: 0.82rem; font-family: inherit; padding: 0.5rem 1.05rem;
    border-radius: var(--radius-sm); cursor: pointer; text-decoration: none;
    transition: border-color 0.5s ease, box-shadow 0.5s ease, color 0.5s ease, transform 0.5s ease;
  }
  .btn-ghost:hover { border-color: var(--red); box-shadow: 0 6px 16px rgba(0,0,0,0.3), 0 0 16px rgba(232,41,27,0.25); transform: translateY(-2px); }

  .btn-primary {
    background: var(--red); color: #1A0906; border: none; font-weight: 600;
    font-size: 0.85rem; padding: 0.9rem 1.5rem; border-radius: 10px;
    cursor: pointer; font-family: inherit; text-decoration: none;
    display: inline-block; text-align: center; width: 100%; max-width: 340px;
    transition: background 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease;
  }
  .btn-primary:hover { background: #F5321F; box-shadow: 0 8px 20px rgba(232,41,27,0.4), 0 0 20px rgba(232,41,27,0.35); transform: translateY(-2px); }

  .btn-primary:focus-visible, .btn-ghost:focus-visible, a:focus-visible, .sb-link:focus-visible { outline: 2px solid var(--amber); outline-offset: 2px; }
  #search-input:focus { outline: none; }
  .search-box { transition: border-color 0.2s ease, box-shadow 0.2s ease; }
  .search-box:focus-within { border-color: var(--red); box-shadow: 0 0 18px rgba(232,41,27,0.3); }

    width: 30px; height: 30px; border-radius: 50%;
    background: linear-gradient(145deg, #FF9466, var(--red));
    display: flex; align-items: center; justify-content: center;
    font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.8rem; color: #1A0906;
  }

  /* ---------- Hero ---------- */
  .hero { display: grid; grid-template-columns: 1.25fr 1fr; gap: 1.5rem; align-items: center; margin-bottom: 2.5rem; }
  .hero h1 { font-family: 'Syne', sans-serif; font-weight: 800; line-height: 1.16; }
  .hero h1 .line-1 { font-size: 2.15rem; color: var(--ink-white); display: block; }
  .hero h1 .line-2 {
    font-size: 1.8rem; display: block;
    background: linear-gradient(90deg, var(--red), var(--amber));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .hero p.lede { color: var(--muted-2); font-size: 0.95rem; line-height: 1.65; max-width: 440px; margin: 1.1rem 0 1.5rem; }
  .cta-row { display: flex; gap: 0.75rem; flex-wrap: wrap; }
  .graphic-wrap { display: flex; justify-content: center; }

  @media (prefers-reduced-motion: no-preference) {
    .halo1 { animation: pulse1 3.5s ease-in-out infinite; transform-origin: 150px 150px; }
    .halo2 { animation: pulse2 3.5s ease-in-out infinite 0.4s; transform-origin: 150px 150px; }
    .core-node { animation: corepulse 3.5s ease-in-out infinite; transform-origin: 150px 150px; }
    .node-a { animation: bob 4s ease-in-out infinite; }
    .node-b { animation: bob 4s ease-in-out infinite 1.2s; }
    .orbit-x { animation: spin 22s linear infinite; transform-origin: 150px 150px; }
    .orbit-y { animation: spinRev 30s linear infinite; transform-origin: 150px 150px; }
    .star-a { animation: twinkle 2.4s ease-in-out infinite; }
    .star-b { animation: twinkle 2.4s ease-in-out infinite 0.8s; }
    .star-c { animation: twinkle 2.4s ease-in-out infinite 1.6s; }
    .reveal { opacity: 0; transform: translateY(14px); transition: opacity 0.5s ease, transform 0.5s ease; }
    .reveal.in-view { opacity: 1; transform: translateY(0); }
  }
  @keyframes pulse1 { 0%,100% { opacity: .04; transform: scale(1); } 50% { opacity: .1; transform: scale(1.06); } }
  @keyframes pulse2 { 0%,100% { opacity: .06; transform: scale(1); } 50% { opacity: .14; transform: scale(1.05); } }
  @keyframes corepulse { 0%,100% { opacity: 1; transform: scale(1); } 50% { opacity: .85; transform: scale(1.08); } }
  @keyframes bob { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-4px); } }
  @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
  @keyframes spinRev { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }
  @keyframes twinkle { 0%,100% { opacity: .15; } 50% { opacity: .6; } }

  /* ---------- Stats row ---------- */
  .stats-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; margin-bottom: 2.75rem; }
  .stat-card { display: flex; align-items: center; gap: 0.8rem; background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); padding: 1rem 1.1rem; }
  .stat-icon { width: 38px; height: 38px; border-radius: 10px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
  .stat-card .value { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.15rem; color: var(--ink-white); }
  .stat-card .label { font-size: 0.76rem; color: var(--muted-2); }

  /* ---------- Path section ---------- */
  section.block { margin-top: 3rem; }
  .block-head-row { display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 1.5rem; flex-wrap: wrap; gap: 0.75rem; }
  .eyebrow { font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--amber); margin-bottom: 0.4rem; }
  .block-head h2 { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.45rem; color: var(--ink-white); }
  .fancy-heading {
    font-size: 2rem;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 60%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .view-all { font-size: 0.83rem; color: var(--red); text-decoration: none; white-space: nowrap; }
  .view-all:hover { text-decoration: underline; }

  .path-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .path-card {
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 1.15rem; border-top: 3px solid var(--card-accent, var(--red));
    transition: opacity 0.5s ease, transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease;
  }
  .path-card:hover {
    transform: translateY(-4px);
    border-color: color-mix(in srgb, var(--card-accent, var(--red)) 60%, var(--border));
  }
  .path-card.filtered-out { display: none; }
  .path-card .top-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.7rem; }
  .path-card .num { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.85rem; color: var(--card-accent, var(--red)); }
  .path-card .card-icon { width: 30px; height: 30px; border-radius: 8px; background: color-mix(in srgb, var(--card-accent, var(--red)) 16%, transparent); color: var(--card-accent, var(--red)); display: flex; align-items: center; justify-content: center; }
  .path-card h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.98rem; color: var(--ink-white); margin-bottom: 0.35rem; }
  .path-card p { font-size: 0.8rem; color: var(--muted-2); line-height: 1.5; margin-bottom: 1rem; }


  /* ---------- Lesson steps ---------- */
  .block-head { margin-bottom: 1.5rem; max-width: 480px; }
  .block-head p { color: var(--muted-2); font-size: 0.9rem; line-height: 1.6; }
  .steps-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .step {
    background: rgba(255,255,255,0.025); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 1.1rem; text-align: center;
    transition: transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease;
  }
  .step:hover { transform: translateY(-4px); border-color: var(--red); }
  .step .step-icon { width: 34px; height: 34px; margin: 0 auto 0.75rem; border-radius: 50%; background: rgba(232,41,27,0.12); color: var(--red); display: flex; align-items: center; justify-content: center; font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.85rem; }
  .step h4 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.92rem; color: var(--ink-white); margin-bottom: 0.35rem; }
  .step p { font-size: 0.78rem; color: var(--muted-2); line-height: 1.5; }

  /* ---------- Footer ---------- */
  footer.site-footer { margin-top: 4rem; padding-top: 2.5rem; border-top: 1px solid var(--border); }
  .footer-grid { display: grid; grid-template-columns: 1.4fr 1fr 1fr 1fr; gap: 1.5rem; margin-bottom: 2rem; }
  .footer-brand-col .foot-logo { display: flex; align-items: center; gap: 8px; margin-bottom: 1rem; }
  .footer-brand-col p { font-size: 0.85rem; color: var(--muted-2); line-height: 1.6; max-width: 320px; margin-bottom: 1.1rem; }
  .footer-socials { display: flex; gap: 0.6rem; }
  .footer-socials a {
    width: 38px; height: 38px; border-radius: 9px; font-size: 1rem;
    background: rgba(255,255,255,0.04); border: 1px solid var(--border);
    display: flex; align-items: center; justify-content: center; color: var(--muted);
    text-decoration: none; transition: color 0.5s ease, border-color 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease;
  }
  .footer-socials a:hover, .footer-socials a:focus-visible { color: var(--red); border-color: var(--red); box-shadow: 0 6px 16px rgba(0,0,0,0.3), 0 0 14px rgba(232,41,27,0.3); transform: translateY(-3px); }
  .footer-col h4 {
    font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.78rem; text-transform: uppercase;
    letter-spacing: 0.08em; color: var(--red); margin-bottom: 0.6rem; position: relative; padding-bottom: 0.6rem;
  }
  .footer-col h4::after { content: ""; position: absolute; left: 0; bottom: 0; width: 22px; height: 2px; background: var(--red); }
  .footer-col { display: flex; flex-direction: column; gap: 0.5rem; }
  .footer-col a { font-size: 0.83rem; color: var(--muted-2); text-decoration: none; display: inline-block; transition: color 0.2s ease, transform 0.2s ease; }
  .footer-col a:hover, .footer-col a:focus-visible { color: var(--gold); transform: translateX(5px); }
  .footer-bottom { border-top: 1px solid var(--border); padding-top: 1.25rem; font-size: 0.78rem; color: var(--muted-2); }

  @media (max-width: 760px) {
    .footer-grid { grid-template-columns: 1fr 1fr; }
    .footer-brand-col { grid-column: 1 / -1; }
  }

  @media (max-width: 700px) {
    aside.sidebar { transform: translateX(-100%); }
    aside.sidebar.open { transform: translateX(0); }
    .sb-close { display: block; }
    .sb-overlay.open { display: block; }
    .main-shell { margin-left: 0; }
    .menu-btn { display: inline-flex; align-items: center; justify-content: center; }
  }

  @media (max-width: 860px) {
    .hero { grid-template-columns: 1fr; }
    .graphic-wrap { order: -1; }
    .top-links { display: none; }
    .stats-row { grid-template-columns: 1fr 1fr; }
    .path-grid, .steps-row { grid-template-columns: 1fr 1fr; }
  }

  @media (max-width: 560px) {
    .stats-row, .path-grid, .steps-row { grid-template-columns: 1fr; }
  }  /* ---------- Contact ---------- */
  section.contact-block { margin-top: 3.5rem; }
  .contact-block .block-head { text-align: center; margin: 0 auto 2rem; max-width: 520px; }
  .contact-block .eyebrow { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 0.95rem; letter-spacing: 0.14em; }
  .contact-grid { display: grid; grid-template-columns: 1fr 1.3fr; gap: 0.9rem; }
  .contact-col { display: flex; flex-direction: column; gap: 0.9rem; }

  .info-card {
    display: flex; align-items: flex-start; gap: 0.9rem;
    background: rgba(255,255,255,0.03); border: 1px solid var(--border);
    border-radius: var(--radius); padding: 1.1rem;
    transition: transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease;
  }
  .info-card:hover { transform: translateY(-4px); border-color: var(--red); }
  .info-card .info-icon {
    width: 36px; height: 36px; border-radius: 9px; flex-shrink: 0;
    background: rgba(232,41,27,0.14); color: var(--red);
    display: flex; align-items: center; justify-content: center;
  }
  .info-card h4 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.92rem; color: var(--ink-white); margin-bottom: 0.25rem; }
  .info-card p { font-size: 0.83rem; color: var(--muted-2); }

  .follow-card { background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.1rem; }
  .follow-card h4 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.92rem; color: var(--ink-white); margin-bottom: 0.8rem; }
  .follow-icons { display: flex; gap: 0.6rem; }
  .follow-icons a {
    width: 46px; height: 46px; border-radius: 11px;
    background: rgba(255,255,255,0.04); border: 1px solid var(--border);
    display: flex; align-items: center; justify-content: center; color: var(--muted);
    text-decoration: none; transition: color 0.15s ease, border-color 0.15s ease, box-shadow 0.2s ease;
  }
  .follow-icons a:hover, .follow-icons a:focus-visible { color: var(--red); border-color: var(--red); box-shadow: 0 0 18px rgba(232,41,27,0.35); }

  .contact-form {
    display: flex; flex-direction: column; gap: 0.75rem;
    background: rgba(255,255,255,0.03); border: 1px solid var(--border);
    border-radius: var(--radius); padding: 1.1rem;
  }
  .contact-form input, .contact-form textarea {
    width: 100%; background: rgba(255,255,255,0.03); border: 1px solid var(--border);
    border-radius: var(--radius-sm); padding: 0.75rem 0.9rem;
    color: var(--ink); font-family: inherit; font-size: 0.88rem; resize: vertical;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
  }
  .contact-form textarea { min-height: 130px; }
  .contact-form input::placeholder, .contact-form textarea::placeholder { color: var(--muted-2); }
  .contact-form input:focus, .contact-form textarea:focus { outline: none; border-color: var(--red); box-shadow: 0 0 18px rgba(232,41,27,0.3); }
  .btn-send {
    display: flex; align-items: center; justify-content: center; gap: 0.5rem;
    background: var(--red); color: #1A0906; border: none; font-weight: 600;
    font-size: 0.9rem; padding: 0.8rem; border-radius: var(--radius-sm);
    cursor: pointer; font-family: inherit;
    transition: background 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease;
  }
  .btn-send:hover { background: #F5321F; box-shadow: 0 8px 20px rgba(232,41,27,0.4), 0 0 20px rgba(232,41,27,0.35); transform: translateY(-2px); }
  .btn-send:focus-visible { outline: 2px solid var(--amber); outline-offset: 2px; }

  @media (max-width: 760px) {
    .contact-grid { grid-template-columns: 1fr; }
  }


  /* ---------- About page ---------- */
  .about-hero-grid { display: grid; grid-template-columns: 1fr 1.3fr; gap: 2rem; align-items: center; margin-bottom: 3.5rem; }
  .about-illustration { display: flex; justify-content: center; }
  .about-hero { max-width: 620px; }
  .about-hero h1 { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 2rem; color: var(--ink-white); margin-bottom: 1rem; }
  .about-hero p { font-size: 1rem; color: var(--muted-2); line-height: 1.75; }
  .about-hero p + p { margin-top: 1rem; }

  .values-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .value-card {
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 1.3rem; transition: transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease;
  }
  .value-card:hover { transform: translateY(-4px); border-color: var(--red); }
  .value-card .v-icon {
    width: 40px; height: 40px; border-radius: 10px; margin-bottom: 0.9rem;
    background: transparent; color: var(--red);
    display: flex; align-items: center; justify-content: center; font-size: 1.2rem;
  }
  .value-card h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1rem; color: var(--ink-white); margin-bottom: 0.5rem; }
  .value-card p { font-size: 0.83rem; color: var(--muted-2); line-height: 1.55; }

  .features-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.9rem; }
  .feature-card {
    display: flex; gap: 0.9rem; align-items: flex-start;
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 1.15rem; transition: transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease;
  }
  .feature-card:hover { transform: translateY(-4px); border-color: var(--amber); }
  .feature-card .f-icon {
    width: 34px; height: 34px; border-radius: 9px; flex-shrink: 0;
    background: transparent; color: var(--amber);
    display: flex; align-items: center; justify-content: center; font-size: 1.1rem;
  }
  .feature-card h4 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.92rem; color: var(--ink-white); margin-bottom: 0.3rem; }
  .feature-card p { font-size: 0.8rem; color: var(--muted-2); line-height: 1.5; }

  .why-list { display: flex; flex-direction: column; gap: 0.8rem; max-width: 640px; }
  .why-item { display: flex; gap: 0.8rem; align-items: flex-start; }
  .why-item .w-check {
    width: 26px; height: 26px; border-radius: 50%; flex-shrink: 0; margin-top: 0.1rem;
    background: rgba(47,191,159,0.14); color: var(--teal);
    display: flex; align-items: center; justify-content: center; font-size: 0.78rem;
  }
  .why-item strong { color: var(--ink-white); font-size: 0.92rem; }
  .why-item span { color: var(--muted-2); font-size: 0.85rem; display: block; margin-top: 0.15rem; line-height: 1.5; }

  @media (max-width: 860px) {
    .values-grid { grid-template-columns: 1fr 1fr; }
    .about-hero-grid { grid-template-columns: 1fr; }
    .about-illustration { order: -1; max-width: 260px; margin: 0 auto; }
    .features-grid { grid-template-columns: 1fr 1fr; }
  }
  @media (max-width: 560px) {
    .values-grid, .features-grid { grid-template-columns: 1fr; }
  }

  /* ===== START BUTTON (LOGIN STYLE) ===== */
  .btn-start {
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 8px !important;
    padding: 12px 50px !important;
    background: transparent !important;
    border: 1.5px solid #E8291B !important;
    border-radius: 6px !important;
    color: #E8291B !important;
    font-family: inherit !important;
    font-size: 0.9rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.5px !important;
    text-decoration: none !important;
    cursor: pointer !important;
    transition: all 0.3s ease !important;
    position: relative !important;
    overflow: hidden !important;
  }

  .btn-start:before {
    content: "" !important;
    position: absolute !important;
    inset: 0 !important;
    background: linear-gradient(135deg, rgba(255,255,255,0.2) 0%, transparent 60%) !important;
    opacity: 0 !important;
    transition: opacity 0.3s ease !important;
  }

  .btn-start:hover, .btn-start:focus-visible {
    background: #E8291B !important;
    color: #F5E9E5 !important;
    border-color: #E8291B !important;
    box-shadow: 0 0 30px #E8291B73, 0 4px 20px #000000ad !important;
    transform: translateY(-2px) !important;
  }

  .btn-start:hover:before, .btn-start:focus-visible:before {
    opacity: 1 !important;
  }
</style>
</head>
<body>


<div class="sb-overlay" id="sb-overlay"></div>

<aside class="sidebar" id="sidebar">
  <div class="sb-logo">
    <a href="index.php" aria-label="DELMX home">
      <span style="display:inline-flex;align-items:center;gap:10px;"><img src="assets/delmx_logo.png?v=2" alt="DELMX logo" width="50" height="50" style="display:block;"><span style="font-family:'Syne', sans-serif;font-weight:800;font-size:1.1rem;letter-spacing:0.3px;white-space:nowrap;"><span style="color:#F4F6FB;">DEL</span><span style="color:#F4F6FB;">M</span><span style="color:transparent;-webkit-text-stroke:1px #E8291B;">X</span></span></span>
    </a>
    <button class="sb-close" id="sb-close" aria-label="Close menu">
      <svg width="18" height="18" viewBox="0 0 20 20" fill="none"><path d="M5 5l10 10M15 5L5 15" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
    </button>
  </div>
 
  <nav class="sb-nav">
    <div class="sb-group">
      <a href="index.php" class="sb-link"><i class="fa-solid fa-house ic"></i>Home</a>
    </div>

    <div class="sb-group">
      <div class="sb-label">Learn</div>
      <a href="path.php" class="sb-link"><i class="fa-solid fa-route ic"></i>Path</a>
      <a href="courses.php" class="sb-link"><i class="fa-solid fa-book-open ic"></i>Courses</a>
      <a href="quizzes.php" class="sb-link"><i class="fa-solid fa-circle-question ic"></i>Quizzes</a>
      <a href="assessments.php" class="sb-link"><i class="fa-solid fa-clipboard ic"></i>Assessments</a>
    </div>
 
    <div class="sb-group">
      <div class="sb-label">Community</div>
      <a href="overview.php" class="sb-link"><i class="fa-solid fa-users ic"></i>Overview</a>
      <a href="challenges.php" class="sb-link"><i class="fa-solid fa-bolt ic"></i>Challenges</a>
      <a href="leaderboard.php" class="sb-link"><i class="fa-solid fa-arrow-trend-up ic"></i>Leaderboard</a>
      <a href="events.php" class="sb-link"><i class="fa-solid fa-calendar ic"></i>Events</a>
    </div>
 
    <?php if ($eleve_connecte): ?>
    <div class="sb-group">
      <div class="sb-label">My Space</div>
      <a href="profile.php" class="sb-link"><i class="fa-solid fa-user ic"></i>Profile</a>
      <a href="logout.php" class="sb-link" style="color: var(--red);"><i class="fa-solid fa-right-from-bracket ic"></i>Log out</a>
    </div>
    <?php endif; ?>

    <div class="sb-group">

    <?php if (!$eleve_connecte): ?>
    <a href="login.php" class="sb-login-btn">
      <i class="fa-solid fa-right-to-bracket"></i>
      Sign in
    </a>
    <?php endif; ?>
  </nav>
</aside>

<div class="main-shell">

  <div class="topbar">
    <button class="menu-btn" id="menu-btn" aria-label="Open menu" aria-expanded="false" aria-controls="sidebar">
      <svg width="18" height="18" viewBox="0 0 20 20" fill="none"><path d="M3 5h14M3 10h14M3 15h14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
    </button>

    <form class="search-box" id="search-form" role="search" onsubmit="return false;">
      <svg width="16" height="16" viewBox="0 0 20 20" fill="none"><circle cx="9" cy="9" r="6" stroke="currentColor" stroke-width="1.4"/><path d="M17 17l-4-4" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>
      <input type="text" id="search-input" placeholder="Search courses, topics, projects…" autocomplete="off">
    </form>

    <div class="top-links">
      <a href="resources.php"><i class="fa-solid fa-book"></i> Resources</a>
      <a href="about.php"><i class="fa-solid fa-circle-info"></i> About</a>
      <a href="index.php#contact" class="top-contact-link"><i class="fa-solid fa-envelope"></i> Contact</a>
    </div>

    <button id="theme-toggle" class="theme-toggle" aria-label="Toggle dark mode">
      <i class="fa-solid fa-moon"></i>
    </button>

    <?php if ($eleve_connecte): ?>
    <?php else: ?>
      <a href="login.php" class="btn-ghost">Sign in</a>
    <?php endif; ?>
  </div>

  <section class="about-hero-grid">
    <div class="about-hero">
      <div class="eyebrow">About DELMX</div>
      <h1>The first educational platform for Data Engineering and Machine Learning in Mauritania.</h1>
      <p>DELMX is a specialized learning platform designed to teach Data Engineering, Machine Learning, and MLOps. We focus on one thing: turning people from zero to job-ready through structured, hands-on learning.</p>
      <p>We believe the best way to learn is by <strong>doing</strong>, not watching. Every concept is followed by challenges you solve yourself. From your first Python script to your first trained model, you're building real skills, not just watching tutorials.</p>
    </div>
    <div class="about-illustration">
      <svg width="100%" viewBox="0 0 320 300" role="img" aria-label="Illustration of a laptop showing code, surrounded by data icons">
        <defs>
          <linearGradient id="laptopGrad" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#2A1410"/><stop offset="100%" stop-color="#160705"/></linearGradient>
        </defs>
        <circle cx="160" cy="150" r="130" fill="#E8291B" opacity="0.06"/>
        <circle cx="160" cy="150" r="95" fill="#F2A838" opacity="0.05"/>

        <!-- connecting lines (drawn first, to the laptop's edges) -->
        <line x1="66" y1="82" x2="103" y2="103" stroke="#4A2C24" stroke-width="1" stroke-dasharray="3 3"/>
        <line x1="254" y1="88" x2="217" y2="103" stroke="#4A2C24" stroke-width="1" stroke-dasharray="3 3"/>
        <line x1="256" y1="198" x2="212" y2="178" stroke="#4A2C24" stroke-width="1" stroke-dasharray="3 3"/>

        <!-- floating icons -->
        <g opacity="0.9">
          <rect x="32" y="58" width="36" height="36" rx="9" fill="#160705" stroke="#4C8EF7" stroke-width="1.6"/>
          <path d="M43 76h16M43 69h16M43 83h10" stroke="#4C8EF7" stroke-width="1.6" stroke-linecap="round"/>
        </g>
        <g opacity="0.9">
          <ellipse cx="256" cy="68" rx="18" ry="7.5" fill="#160705" stroke="#2FBF9F" stroke-width="1.6"/>
          <path d="M238 68v17c0 4.1 8.1 7.5 18 7.5s18-3.4 18-7.5V68" stroke="#2FBF9F" stroke-width="1.6" fill="none"/>
          <path d="M238 76.5c0 4.1 8.1 7.5 18 7.5s18-3.4 18-7.5" stroke="#2FBF9F" stroke-width="1.6" fill="none"/>
        </g>
        <g opacity="0.9">
          <circle cx="258" cy="203" r="19" fill="#160705" stroke="#A466E8" stroke-width="1.6"/>
          <rect x="249" y="194" width="18" height="18" rx="3" stroke="#A466E8" stroke-width="1.4" fill="none"/>
          <path d="M253 194v-4M263 194v-4M253 212v4M263 212v4M249 199h-4M249 207h-4M267 199h4M267 207h4" stroke="#A466E8" stroke-width="1.3" stroke-linecap="round"/>
        </g>

        <!-- laptop -->
        <rect x="95" y="95" width="130" height="90" rx="7" fill="url(#laptopGrad)" stroke="#4A2C24" stroke-width="1.5"/>
        <rect x="103" y="103" width="114" height="72" rx="3" fill="#0A0403"/>
        <rect x="112" y="113" width="60" height="5" rx="2.5" fill="#E8291B"/>
        <rect x="112" y="125" width="90" height="5" rx="2.5" fill="#5B6B8C"/>
        <rect x="112" y="137" width="44" height="5" rx="2.5" fill="#F2A838"/>
        <rect x="112" y="149" width="76" height="5" rx="2.5" fill="#5B6B8C"/>
        <rect x="112" y="161" width="34" height="5" rx="2.5" fill="#2FBF9F"/>
        <path d="M95,185 L225,185 L237,204 Q238,209 233,209 L87,209 Q82,209 83,204 Z" fill="#1A0906" stroke="#4A2C24" stroke-width="1.5" stroke-linejoin="round"/>
        <rect x="147" y="185" width="26" height="4" rx="2" fill="#4A2C24"/>
      </svg>
    </div>
  </section>

  <section class="block" aria-labelledby="values-heading">
    <div class="block-head">
      <div class="eyebrow">How We Teach</div>
      <h2 id="values-heading">Our approach to learning</h2>
    </div>
    <div class="values-grid">
      <div class="value-card">
        <div class="v-icon"><i class="fa-solid fa-keyboard"></i></div>
        <h3>Learn by Doing</h3>
        <p>Every concept gets followed by challenges you solve yourself. Code, test, debug, learn.</p>
      </div>
      <div class="value-card">
        <div class="v-icon"><i class="fa-solid fa-route"></i></div>
        <h3>Structured Path</h3>
        <p>One clear progression from zero to mastery. Data Engineering → Machine Learning → MLOps.</p>
      </div>
      <div class="value-card">
        <div class="v-icon"><i class="fa-solid fa-chart-line"></i></div>
        <h3>Measurable Progress</h3>
        <p>Track exactly where you are. Quizzes lock in concepts. Assessments validate your skills.</p>
      </div>
      <div class="value-card">
        <div class="v-icon"><i class="fa-solid fa-people-group"></i></div>
        <h3>Community Learning</h3>
        <p>Challenges, leaderboards, and peers on the same path. Learn together, stay motivated.</p>
      </div>
    </div>
  </section>

  <section class="block" aria-labelledby="features-heading">
    <div class="block-head">
      <div class="eyebrow">What's Inside</div>
      <h2 id="features-heading">Everything you need in one place</h2>
    </div>
    <div class="features-grid">
      <div class="feature-card">
        <div class="f-icon"><i class="fa-solid fa-book-open"></i></div>
        <div><h4>Structured Courses</h4><p>Carefully designed modules that build on each other, step by step.</p></div>
      </div>
      <div class="feature-card">
        <div class="f-icon"><i class="fa-solid fa-code"></i></div>
        <div><h4>Hands-On Practice</h4><p>Write real code, run it, debug it. No simulations, no theory without practice.</p></div>
      </div>
      <div class="feature-card">
        <div class="f-icon"><i class="fa-solid fa-circle-check"></i></div>
        <div><h4>Quizzes &amp; Assessments</h4><p>Quick checks after lessons, plus comprehensive stage assessments to validate mastery.</p></div>
      </div>
      <div class="feature-card">
        <div class="f-icon"><i class="fa-solid fa-chart-column"></i></div>
        <div><h4>Progress Tracking</h4><p>See exactly where you stand, what you've mastered, and what comes next.</p></div>
      </div>
      <div class="feature-card">
        <div class="f-icon"><i class="fa-solid fa-trophy"></i></div>
        <div><h4>Certificates &amp; Recognition</h4><p>Earn certificates when you complete stages. Show what you've learned.</p></div>
      </div>
      <div class="feature-card">
        <div class="f-icon"><i class="fa-solid fa-comments"></i></div>
        <div><h4>Community Features</h4><p>Challenges, leaderboards, and events. Compete, collaborate, and grow together.</p></div>
      </div>
    </div>
  </section>

  <section class="block" aria-labelledby="why-heading">
    <div class="block-head">
      <div class="eyebrow">Why DELMX</div>
      <h2 id="why-heading">Different approach, real results</h2>
    </div>
    <div class="why-list">
      <div class="why-item">
        <div class="w-check"><i class="fa-solid fa-check"></i></div>
        <div><strong>Learning through problems, not videos.</strong><span>Solve challenges, not sit through lectures.</span></div>
      </div>
      <div class="why-item">
        <div class="w-check"><i class="fa-solid fa-check"></i></div>
        <div><strong>No prerequisites needed.</strong><span>Start from zero. If you can use a browser, you can begin today.</span></div>
      </div>
      <div class="why-item">
        <div class="w-check"><i class="fa-solid fa-check"></i></div>
        <div><strong>Focused on Data &amp; AI.</strong><span>Not a generic coding platform. Every lesson builds toward Data Engineering and Machine Learning.</span></div>
      </div>
      <div class="why-item">
        <div class="w-check"><i class="fa-solid fa-check"></i></div>
        <div><strong>Built for Mauritania.</strong><span>The first platform of its kind here, by people who understand the local tech landscape.</span></div>
      </div>
    </div>
  </section>

  <section class="block" style="text-align:center">
    <h2 class="fancy-heading" style="font-size:1.9rem;margin-bottom:1.2rem">Ready to start?</h2>
    <a href="path.php" class="btn-start" style="width:auto;display:inline-flex;align-items:center;justify-content:center;gap:8px;padding:12px 50px;background:transparent;border:1.5px solid #E8291B;border-radius:6px;color:#E8291B;font-family:inherit;font-size:0.9rem;font-weight:600;letter-spacing:0.5px;text-decoration:none;cursor:pointer;transition:all 0.3s ease;position:relative;overflow:hidden"><i class="fa-solid fa-arrow-right"></i> Start Learning</a>
  </section>

  <footer class="site-footer">
    <div class="footer-grid">
      <div class="footer-brand-col">
        <div class="foot-logo">
          <img src="assets/delmx_logo.png?v=2" alt="DELMX logo" width="65" height="65" style="display:block;">
          <span style="font-family:'Syne',sans-serif;font-weight:800;font-size:1.1rem"><span style="color:#F4F6FB;">DEL</span><span style="color:#F4F6FB;">M</span><span style="color:transparent;-webkit-text-stroke:1px #E8291B;">X</span></span>
        </div>
        <p>Transforming data enthusiasts into production-ready engineers and AI specialists.</p>
        <div class="footer-socials">
          <a href="#" aria-label="Facebook"><i class="fa-brands fa-facebook-f"></i></a>
          <a href="#" aria-label="Discord"><i class="fa-brands fa-discord"></i></a>
          <a href="#" aria-label="WhatsApp"><i class="fa-brands fa-whatsapp"></i></a>
          <a href="mailto:delmx@gmail.com" aria-label="Email"><i class="fa-solid fa-envelope"></i></a>
        </div>
      </div>

      <div class="footer-col">
        <h4>Quick Links</h4>
        <a href="overview.php">Community</a>
        <a href="about.php">About</a>
      </div>

      <div class="footer-col">
        <h4>Resources</h4>
        <a href="resources.php">Write-ups</a>
      </div>

      <div class="footer-col">
        <h4>Path</h4>
        <a href="path.php">Explore</a>
      </div>
    </div>

    <div class="footer-bottom">2026 DELMX. All rights reserved.</div>
  </footer>



</div>

<script>
(function () {
  // ---- Menu mobile (sidebar en tiroir) ----
  // ---- Sticky topbar: subtle shadow once the page has scrolled ----
  var topbar = document.querySelector('.topbar');
  if (topbar) {
    window.addEventListener('scroll', function () {
      topbar.classList.toggle('scrolled', window.scrollY > 8);
    }, { passive: true });
  }

  var sidebar = document.getElementById('sidebar');

  // ---- Garder la position de scroll de la sidebar d'une page à l'autre ----
  var scrollSauvegarde = sessionStorage.getItem('sidebarScrollTop');
  if (scrollSauvegarde !== null) { sidebar.scrollTop = parseInt(scrollSauvegarde, 10); }
  sidebar.addEventListener('scroll', function () {
    sessionStorage.setItem('sidebarScrollTop', sidebar.scrollTop);
  });
  var overlay = document.getElementById('sb-overlay');
  var menuBtn = document.getElementById('menu-btn');
  var closeBtn = document.getElementById('sb-close');

  function openMenu() {
    sidebar.classList.add('open');
    overlay.classList.add('open');
    menuBtn.setAttribute('aria-expanded', 'true');
  }
  function closeMenu() {
    sidebar.classList.remove('open');
    overlay.classList.remove('open');
    menuBtn.setAttribute('aria-expanded', 'false');
  }
  menuBtn.addEventListener('click', openMenu);
  closeBtn.addEventListener('click', closeMenu);
  overlay.addEventListener('click', closeMenu);
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeMenu();
  });

  // ---- Recherche en direct sur les cartes du parcours ----
  var input = document.getElementById('search-input');
  var cards = document.querySelectorAll('.path-card');
  var status = document.getElementById('search-status');

  input.addEventListener('input', function () {
    var q = input.value.trim().toLowerCase();
    var visibles = 0;
    cards.forEach(function (card) {
      var match = q === '' || card.dataset.search.indexOf(q) !== -1;
      card.classList.toggle('filtered-out', !match);
      if (match) visibles++;
    });
    status.textContent = q === '' ? '' : (visibles + ' of ' + cards.length + ' stages match "' + q + '"');
  });

  // ---- Barres de progression animées + apparition au défilement ----
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  var revealEls = document.querySelectorAll('.reveal');

  if (reduceMotion) {
    revealEls.forEach(function (el) { el.classList.add('in-view'); });
  } else if ('IntersectionObserver' in window) {
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('in-view');
        obs.unobserve(entry.target);
      });
    }, { threshold: 0.2 });
    revealEls.forEach(function (el) { obs.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('in-view'); });
  }
})();
  
  var themeToggle = document.getElementById('theme-toggle');
  var html = document.documentElement;
  
  // Check for saved theme preference or default to dark
  var savedTheme = localStorage.getItem('theme') || 'dark';
  html.setAttribute('data-theme', savedTheme);
  updateThemeIcon(savedTheme);
  
  if (themeToggle) {
    themeToggle.addEventListener('click', function () {
      var currentTheme = html.getAttribute('data-theme') || 'dark';
      var newTheme = currentTheme === 'dark' ? 'light' : 'dark';
      html.setAttribute('data-theme', newTheme);
      localStorage.setItem('theme', newTheme);
      updateThemeIcon(newTheme);
    });
  }
  

  function updateThemeIcon(theme) {
    if (themeToggle) {
      var icon = themeToggle.querySelector('i');
      if (theme === 'dark') {
        icon.classList.remove('fa-sun');
        icon.classList.add('fa-moon');
        themeToggle.setAttribute('aria-label', 'Switch to light mode');
      } else {
        icon.classList.remove('fa-moon');
        icon.classList.add('fa-sun');
        themeToggle.setAttribute('aria-label', 'Switch to dark mode');
      }
    }
  }
  
  // ---- Contact link active state persistence ----
  var contactLink = document.querySelector('.top-links a[href="index.php#contact"]');
  var resourcesLink = document.querySelector('.top-links a[href="resources.php"]');
  var aboutLink = document.querySelector('.top-links a[href="about.php"]');
  var currentPagePath = window.location.pathname.split('/').pop() || 'index.php';
  var currentHash = window.location.hash;
  
  // Set active state on page load based on current location
  if (currentPagePath === 'index.php' && currentHash === '#contact') {
    if (contactLink) contactLink.classList.add('active');
  } else if (currentPagePath === 'resources.php') {
    // Don't set active for resources since Contact link points to index
  }
  
  // Handle Contact link clicks
  if (contactLink) {
    contactLink.addEventListener('click', function () {
      // Remove active from all top-links
      document.querySelectorAll('.top-links a').forEach(function (link) {
        link.classList.remove('active');
      });
      // Add active to Contact link
      contactLink.classList.add('active');
      // Navigate to index.php#contact
      window.location.href = 'index.php#contact';
    });
  }
  
  // Handle other link clicks to remove active state when leaving page
  if (resourcesLink) {
    resourcesLink.addEventListener('click', function () {
      document.querySelectorAll('.top-links a').forEach(function (link) {
        link.classList.remove('active');
      });
    });
  }
</script>

</body>
</html>