<?php
session_start();
require_once __DIR__ . '/config/database.php';
require_once __DIR__ . '/includes/auth.php';
require_authentication();

// ─────────────────────────────────────────────────────────────────────────
// Community Stats — séparé de l'UI pour rester database-ready.
// Pas de nombres inventés : tant que MySQL n'est pas branché, on affiche
// des valeurs honnêtes à 0 plutôt que des statistiques qui auraient l'air
// réelles sans l'être.
// TODO structure DB future :
//   users(user_id, ...), events(event_id, ...),
//   challenge_completions(user_id, challenge_id, completed_at),
//   "active members" = utilisateurs avec une activité récente (ex: 7 derniers jours).
// ─────────────────────────────────────────────────────────────────────────
function getCommunityStats(?PDO $pdo): array {
    if ($pdo) {
        // TODO: SELECT COUNT(*) FROM users; SELECT COUNT(*) FROM events; ...
        return ['members' => 0, 'events_hosted' => 0, 'challenges_completed' => 0, 'active_members' => 0];
    }
    return ['members' => 0, 'events_hosted' => 0, 'challenges_completed' => 0, 'active_members' => 0];
}

$stats = getCommunityStats($pdo);

$community_capabilities = [
    ['icon' => 'fa-comments',       'title' => 'Discuss', 'text' => 'Ask questions and get help on Discord or WhatsApp.'],
    ['icon' => 'fa-bullseye',       'title' => 'Practice', 'text' => 'Take practical challenges and apply what you learn.'],
    ['icon' => 'fa-ranking-star',   'title' => 'Compete', 'text' => 'Follow the leaderboard and track community achievements.'],
    ['icon' => 'fa-calendar-days',  'title' => 'Participate', 'text' => 'Discover upcoming community events and activities.'],
];

$community_sections = [
    ['key' => 'challenges',  'icon' => 'fa-bullseye',       'title' => 'Challenges',  'color' => '#E8291B',
     'desc' => 'Practical challenges designed to help learners apply their knowledge.',
     'cta' => 'Explore Challenges', 'href' => 'challenges.php', 'status' => 'active'],
    ['key' => 'leaderboard', 'icon' => 'fa-ranking-star',   'title' => 'Leaderboard', 'color' => '#F4C542',
     'desc' => 'See community rankings based on participation and achievements.',
     'cta' => 'View Leaderboard', 'href' => 'leaderboard.php', 'status' => 'active'],
    ['key' => 'events',      'icon' => 'fa-calendar-days',  'title' => 'Events',      'color' => '#A466E8',
     'desc' => 'Future workshops, coding sessions, and community activities.',
     'cta' => 'Not Available', 'href' => 'events.php', 'status' => 'soon'],
];

$guidelines = [
    ['title' => 'Be respectful', 'desc' => 'Treat other learners with courtesy, even when you disagree.'],
    ['title' => 'Help others learn', 'desc' => 'Answer questions and share what helped you understand something.'],
    ['title' => 'Share knowledge', 'desc' => 'Post what you\'ve learned — a solution, a resource, a useful tip.'],
    ['title' => 'Stay on topic', 'desc' => 'Keep discussions relevant to Data Engineering, ML, MLOps, and programming.'],
    ['title' => 'No spam', 'desc' => 'No self-promotion, unrelated links, or repeated posts.'],
];
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Community Overview — DELMX</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@500;700;800&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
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

  * { box-sizing: border-box; margin: 0; padding: 0; }

  html { scrollbar-width: none; -ms-overflow-style: none; scroll-behavior: smooth; }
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



  .sb-overlay { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.55); z-index: 20; }

  /* ---------- Main shell ---------- */
  .main-shell { position: relative; z-index: 1; margin-left: var(--sidebar-w); padding: 1.5rem 2rem 3.5rem; }

  /* ---------- Top bar ---------- */
  .topbar {
    display: flex; align-items: center; gap: 1.25rem; margin-bottom: 2rem; flex-wrap: wrap;
    position: sticky; top: 0; z-index: 25; background: var(--bg-2);
    padding: 0.9rem 0; margin-top: -0.9rem;
    transition: box-shadow 0.25s ease, border-color 0.25s ease;
    border-bottom: 1px solid transparent;
  }
  .topbar.scrolled { box-shadow: 0 8px 20px rgba(0,0,0,0.35); border-bottom-color: var(--border); }

  .menu-btn {
    display: none; background: transparent; border: 1px solid var(--border); color: var(--ink);
    border-radius: var(--radius-sm); padding: 0.5rem; cursor: pointer;
    transition: border-color 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease;
  }
  .menu-btn:hover { border-color: var(--red); box-shadow: 0 4px 12px rgba(0,0,0,0.3), 0 0 14px rgba(232,41,27,0.25); transform: translateY(-2px); }

  .search-box {
    flex: 1; min-width: 180px; max-width: 380px;
    display: flex; align-items: center; gap: 0.6rem;
    background: rgba(255,255,255,0.03); border: 1px solid var(--border);
    border-radius: 999px; padding: 0.55rem 1rem;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
  }
  .search-box:focus-within { border-color: var(--red); box-shadow: 0 0 18px rgba(232,41,27,0.3); }
  .search-box svg { flex-shrink: 0; color: var(--muted-2); }
  #search-input { background: none; border: none; outline: none; color: var(--ink); font-family: inherit; font-size: 0.85rem; width: 100%; min-width: 0; }
  #search-input::placeholder { color: var(--muted-2); }

  .top-links { display: flex; gap: 1.3rem; font-size: 0.85rem; margin-left: auto; }
  .top-links a { text-decoration: none; color: var(--muted); transition: color 0.2s ease; }
  .top-links a:hover, .top-links a:focus-visible { color: var(--gold); }.btn-ghost {
    background: transparent; border: 1px solid var(--border); color: var(--ink);
    font-size: 0.82rem; font-family: inherit; padding: 0.5rem 1.05rem;
    border-radius: var(--radius-sm); cursor: pointer; text-decoration: none;
    transition: border-color 0.5s ease, box-shadow 0.5s ease, color 0.5s ease, transform 0.5s ease;
    display: inline-block;
  }
  .btn-ghost:hover { border-color: var(--red); box-shadow: 0 6px 16px rgba(0,0,0,0.3), 0 0 16px rgba(232,41,27,0.25); transform: translateY(-2px); }

  .btn-primary {
    background: var(--red); color: #1A0906; border: none; font-weight: 600;
    font-size: 0.85rem; padding: 0.85rem 1.4rem; border-radius: 10px;
    cursor: pointer; font-family: inherit; text-decoration: none;
    display: inline-block; text-align: center;
    transition: background 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease;
  }
  .btn-primary:hover { background: #F5321F; box-shadow: 0 8px 20px rgba(232,41,27,0.4), 0 0 20px rgba(232,41,27,0.35); transform: translateY(-2px); }
  .btn-primary:focus-visible, .btn-ghost:focus-visible, a:focus-visible, .sb-link:focus-visible, button:focus-visible {
    outline: 2px solid var(--amber); outline-offset: 2px;
  }

    width: 30px; height: 30px; border-radius: 50%;
    background: linear-gradient(145deg, #FF9466, var(--red));
    display: flex; align-items: center; justify-content: center;
    font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.8rem; color: #1A0906;
  }

  /* ---------- Hero ---------- */
  .ov-hero { text-align: center; max-width: 660px; margin: 1rem auto 3rem; }
  .ov-hero-eyebrow {
    display: inline-flex; align-items: center; gap: 0.4rem;
    font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--amber);
    background: rgba(242,168,56,0.1); border: 1px solid rgba(242,168,56,0.3);
    padding: 0.35rem 0.85rem; border-radius: 999px; margin-bottom: 1.1rem;
  }
  .ov-hero h1 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 2.3rem; line-height: 1.15;
    margin-bottom: 0.9rem; display: inline-block;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 60%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .ov-hero-sub { font-size: 0.95rem; color: var(--muted-2); line-height: 1.65; margin-bottom: 1.8rem; }
  .ov-hero-sub strong { color: var(--ink); font-weight: 600; }

  /* ---------- Shared section head ---------- */
  section.ov-block { margin-top: 3rem; }
  section.ov-block-primary { margin-top: 3.4rem; }
  section.ov-block-secondary { margin-top: 2.6rem; opacity: 0.94; }
  section.ov-block-tiny { margin-top: 2.2rem; }
  .ov-block-head { text-align: center; max-width: 560px; margin: 0 auto 1.6rem; }
  .ov-block-head h2 { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.35rem; color: var(--ink-white); margin-bottom: 0.5rem; }
  .ov-block-primary .ov-block-head h2 { font-size: 1.55rem; }
  .ov-block-secondary .ov-block-head h2 { font-size: 1.1rem; }
  .ov-block-tiny .ov-block-head h2 { font-size: 1rem; margin-bottom: 0.3rem; }
  .ov-block-head p { font-size: 0.85rem; color: var(--muted-2); line-height: 1.6; }
  .ov-block-head.left { text-align: left; margin: 0 0 1.6rem; }
  .ov-stats-note { font-size: 0.76rem; color: var(--muted-2); font-style: italic; }

  /* ---------- What you can do here ---------- */
  .ov-capabilities { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .ov-capability { display: flex; align-items: flex-start; gap: 0.7rem; background: rgba(255,255,255,0.025); border: 1px solid var(--border); border-radius: var(--radius); padding: 0.9rem 1rem; }
  .ov-capability i { width: 32px; height: 32px; border-radius: 9px; background: rgba(232,41,27,0.12); color: var(--red); display: flex; align-items: center; justify-content: center; font-size: 0.8rem; flex-shrink: 0; margin-top: 0.1rem; }
  .ov-capability-title { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.85rem; color: var(--ink-white); margin-bottom: 0.2rem; }
  .ov-capability span { font-size: 0.78rem; color: var(--muted-2); line-height: 1.4; }

  /* ---------- Explore DELMX Community — main navigation hub, visual centerpiece ---------- */
  .ov-card {
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 1.3rem; display: flex; flex-direction: column;
    transition: transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease, background 0.5s ease;
  }
  .ov-block-primary .ov-card { padding: 1.5rem; }
  .ov-card:hover {
    background: rgba(255,255,255,0.05);
    transform: translateY(-3px);
    box-shadow: 0 8px 18px rgba(0,0,0,0.3), 0 0 12px color-mix(in srgb, var(--card-accent, var(--red)) 22%, transparent);
    border-color: color-mix(in srgb, var(--card-accent, var(--red)) 50%, var(--border));
  }
  .ov-section-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .ov-card-icon {
    width: 42px; height: 42px; border-radius: 11px; margin-bottom: 0.9rem;
    background: color-mix(in srgb, var(--card-accent, var(--red)) 16%, transparent); color: var(--card-accent, var(--red));
    display: flex; align-items: center; justify-content: center; font-size: 1.05rem;
    transition: background 0.5s ease, filter 0.5s ease;
  }
  .ov-card:hover .ov-card-icon { background: color-mix(in srgb, var(--card-accent, var(--red)) 28%, transparent); filter: brightness(1.25); }
  .ov-card h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1rem; color: var(--ink-white); margin-bottom: 0.5rem; }
  .ov-card p { font-size: 0.82rem; color: var(--muted-2); line-height: 1.55; flex: 1; margin-bottom: 1rem; }
  .ov-card-cta {
    display: block; text-align: center; text-decoration: none;
    font-size: 0.8rem; font-weight: 600; padding: 0.6rem; border-radius: var(--radius-sm);
    background: color-mix(in srgb, var(--card-accent, var(--red)) 85%, black 0%);
    background: var(--card-accent, var(--red)); color: #1A0906;
    transition: filter 0.2s ease;
  }
  .ov-card-cta:hover { filter: brightness(1.1); }
  .ov-card.soon .ov-card-cta { background: transparent; border: 1px solid var(--border); color: var(--muted); cursor: default; }

  /* ---------- Community Stats ---------- */
  .ov-stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .ov-stat-card {
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 1.2rem; text-align: center;
    box-shadow: 0 0 18px color-mix(in srgb, var(--card-accent, var(--red)) 20%, transparent);
  }
  .ov-stat-value { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.6rem; color: var(--ink-white); line-height: 1.1; }
  .ov-stat-label { font-size: 0.76rem; color: var(--muted-2); margin-top: 0.35rem; }

  /* ---------- Guidelines ---------- */
  .ov-guidelines-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 0.7rem; }
  .ov-guideline-card {
    background: rgba(255,255,255,0.025); border: 1px solid var(--border); border-radius: var(--radius-sm);
    padding: 0.85rem 0.9rem; display: flex; align-items: flex-start; gap: 0.55rem;
    box-shadow: 0 0 16px rgba(47,191,159,0.18);
  }
  .ov-guideline-card i { color: var(--teal); font-size: 0.78rem; margin-top: 0.2rem; flex-shrink: 0; }
  .ov-guideline-title { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.8rem; color: var(--ink-white); margin-bottom: 0.25rem; }
  .ov-guideline-card p { font-size: 0.74rem; color: var(--muted-2); line-height: 1.4; }

  /* ---------- Footer ---------- */
  footer.site-footer { margin-top: 3.5rem; padding-top: 2.2rem; border-top: 1px solid var(--border); }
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

  /* ---------- Responsive ---------- */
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
  @media (max-width: 980px) {
    .top-links { display: none; }
    .ov-capabilities { grid-template-columns: 1fr 1fr; }
    .ov-section-grid { grid-template-columns: 1fr 1fr; }
    .ov-stats-grid { grid-template-columns: 1fr 1fr; }
    .ov-guidelines-grid { grid-template-columns: 1fr 1fr 1fr; }
  }
  @media (max-width: 700px) {
    .ov-hero h1 { font-size: 1.7rem; }
    .ov-capabilities { grid-template-columns: 1fr; }
    .ov-section-grid { grid-template-columns: 1fr; }
    .ov-stats-grid { grid-template-columns: 1fr 1fr; }
    .ov-guidelines-grid { grid-template-columns: 1fr 1fr; }
  }
  @media (max-width: 420px) {
    .search-box { min-width: 0; }
    .ov-stats-grid { grid-template-columns: 1fr; }
    .ov-guidelines-grid { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>


<div class="sb-overlay" id="sb-overlay" aria-hidden="true"></div>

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
      <a href="overview.php" class="sb-link active"><i class="fa-solid fa-users ic"></i>Overview</a>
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

<div class="sb-overlay" id="sb-overlay" aria-hidden="true"></div>
session_start();
require_once __DIR__ . '/config/database.php';
require_once __DIR__ . '/includes/auth.php';
require_authentication();

// ─────────────────────────────────────────────────────────────────────────
// Community Stats — séparé de l'UI pour rester database-ready.
// Pas de nombres inventés : tant que MySQL n'est pas branché, on affiche
// des valeurs honnêtes à 0 plutôt que des statistiques qui auraient l'air
// réelles sans l'être.
// TODO structure DB future :
//   users(user_id, ...), events(event_id, ...),
//   challenge_completions(user_id, challenge_id, completed_at),
//   "active members" = utilisateurs avec une activité récente (ex: 7 derniers jours).
// ─────────────────────────────────────────────────────────────────────────
function getCommunityStats(?PDO $pdo): array {
    if ($pdo) {
        // TODO: SELECT COUNT(*) FROM users; SELECT COUNT(*) FROM events; ...
        return ['members' => 0, 'events_hosted' => 0, 'challenges_completed' => 0, 'active_members' => 0];
    }
    return ['members' => 0, 'events_hosted' => 0, 'challenges_completed' => 0, 'active_members' => 0];
}

$stats = getCommunityStats($pdo);

$community_capabilities = [
    ['icon' => 'fa-comments',       'title' => 'Discuss', 'text' => 'Ask questions and get help on Discord or WhatsApp.'],
    ['icon' => 'fa-bullseye',       'title' => 'Practice', 'text' => 'Take practical challenges and apply what you learn.'],
    ['icon' => 'fa-ranking-star',   'title' => 'Compete', 'text' => 'Follow the leaderboard and track community achievements.'],
    ['icon' => 'fa-calendar-days',  'title' => 'Participate', 'text' => 'Discover upcoming community events and activities.'],
];

$community_sections = [
    ['key' => 'challenges',  'icon' => 'fa-bullseye',       'title' => 'Challenges',  'color' => '#E8291B',
     'desc' => 'Practical challenges designed to help learners apply their knowledge.',
     'cta' => 'Explore Challenges', 'href' => 'challenges.php', 'status' => 'active'],
    ['key' => 'leaderboard', 'icon' => 'fa-ranking-star',   'title' => 'Leaderboard', 'color' => '#F4C542',
     'desc' => 'See community rankings based on participation and achievements.',
     'cta' => 'View Leaderboard', 'href' => 'leaderboard.php', 'status' => 'active'],
    ['key' => 'events',      'icon' => 'fa-calendar-days',  'title' => 'Events',      'color' => '#A466E8',
     'desc' => 'Future workshops, coding sessions, and community activities.',
     'cta' => 'Not Available', 'href' => 'events.php', 'status' => 'soon'],
];

$guidelines = [
    ['title' => 'Be respectful', 'desc' => 'Treat other learners with courtesy, even when you disagree.'],
    ['title' => 'Help others learn', 'desc' => 'Answer questions and share what helped you understand something.'],
    ['title' => 'Share knowledge', 'desc' => 'Post what you\'ve learned — a solution, a resource, a useful tip.'],
    ['title' => 'Stay on topic', 'desc' => 'Keep discussions relevant to Data Engineering, ML, MLOps, and programming.'],
    ['title' => 'No spam', 'desc' => 'No self-promotion, unrelated links, or repeated posts.'],
];
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Community Overview — DELMX</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@500;700;800&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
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

  * { box-sizing: border-box; margin: 0; padding: 0; }

  html { scrollbar-width: none; -ms-overflow-style: none; scroll-behavior: smooth; }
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

  .sb-close { display: none; background: none; border: none; color: var(--muted); cursor: pointer; padding: 4px; }

  nav.sb-nav { flex: 1; }
  .sb-group { margin-bottom: 1.5rem; }

  .sb-label {
    font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.06em;
    color: var(--muted-2); padding: 0 0.5rem; margin-bottom: 0.7rem;
  }

  .sb-link {
    display: flex; align-items: center; gap: 0.5rem;
    padding: 0.56rem 0.6rem; border-radius: var(--radius-sm);
    font-size: 0.88rem; color: var(--muted); text-decoration: none; line-height: 1.3;
  }
  .sb-link:hover, .sb-link:focus-visible { background: rgba(255,255,255,0.03); color: var(--gold); }
  .sb-link.active { background: rgba(232,41,27,0.12); color: var(--red); font-weight: 600; }
  .sb-link:hover, .sb-link:focus-visible { background: rgba(255,255,255,0.03); color: #F4C542; }
  .sb-link.active { 
    background: rgba(255,255,255,0.03);
    border: 1px solid transparent;
    color: #F4C542;
    font-weight: 600;
  }
  .sb-link .ic { width: 16px; font-size: 0.92rem; text-align: center; flex-shrink: 0; }
  @media (max-height: 900px) {
    .sb-group { margin-bottom: 0.4rem; }
    .sb-link { padding: 0.3rem 0.52rem; }
    .sb-logo { margin-bottom: 1.4rem; }
  }

  .sb-overlay { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.55); z-index: 20; }

  /* ---------- Main shell ---------- */
  .main-shell { position: relative; z-index: 1; margin-left: var(--sidebar-w); padding: 1.5rem 2rem 3.5rem; }

  /* ---------- Top bar ---------- */
  .topbar {
    display: flex; align-items: center; gap: 1.25rem; margin-bottom: 2rem; flex-wrap: wrap;
    position: sticky; top: 0; z-index: 25; background: var(--bg-2);
    padding: 0.9rem 0; margin-top: -0.9rem;
    transition: box-shadow 0.25s ease, border-color 0.25s ease;
    border-bottom: 1px solid transparent;
  }
  .topbar.scrolled { box-shadow: 0 8px 20px rgba(0,0,0,0.35); border-bottom-color: var(--border); }

  .menu-btn {
    display: none; background: transparent; border: 1px solid var(--border); color: var(--ink);
    border-radius: var(--radius-sm); padding: 0.5rem; cursor: pointer;
    transition: border-color 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease;
  }
  .menu-btn:hover { border-color: var(--red); box-shadow: 0 4px 12px rgba(0,0,0,0.3), 0 0 14px rgba(232,41,27,0.25); transform: translateY(-2px); }

  .search-box {
    flex: 1; min-width: 180px; max-width: 380px;
    display: flex; align-items: center; gap: 0.6rem;
    background: rgba(255,255,255,0.03); border: 1px solid var(--border);
    border-radius: 999px; padding: 0.55rem 1rem;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
  }
  .search-box:focus-within { border-color: var(--red); box-shadow: 0 0 18px rgba(232,41,27,0.3); }
  .search-box svg { flex-shrink: 0; color: var(--muted-2); }
  #search-input { background: none; border: none; outline: none; color: var(--ink); font-family: inherit; font-size: 0.85rem; width: 100%; min-width: 0; }
  #search-input::placeholder { color: var(--muted-2); }

  .top-links { display: flex; gap: 1.3rem; font-size: 0.85rem; margin-left: auto; }
  .top-links a { text-decoration: none; color: var(--muted); transition: color 0.2s ease; }
  .top-links a:hover, .top-links a:focus-visible { color: var(--gold); }.btn-ghost {
    background: transparent; border: 1px solid var(--border); color: var(--ink);
    font-size: 0.82rem; font-family: inherit; padding: 0.5rem 1.05rem;
    border-radius: var(--radius-sm); cursor: pointer; text-decoration: none;
    transition: border-color 0.5s ease, box-shadow 0.5s ease, color 0.5s ease, transform 0.5s ease;
    display: inline-block;
  }
  .btn-ghost:hover { border-color: var(--red); box-shadow: 0 6px 16px rgba(0,0,0,0.3), 0 0 16px rgba(232,41,27,0.25); transform: translateY(-2px); }

  .btn-primary {
    background: var(--red); color: #1A0906; border: none; font-weight: 600;
    font-size: 0.85rem; padding: 0.85rem 1.4rem; border-radius: 10px;
    cursor: pointer; font-family: inherit; text-decoration: none;
    display: inline-block; text-align: center;
    transition: background 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease;
  }
  .btn-primary:hover { background: #F5321F; box-shadow: 0 8px 20px rgba(232,41,27,0.4), 0 0 20px rgba(232,41,27,0.35); transform: translateY(-2px); }
  .btn-primary:focus-visible, .btn-ghost:focus-visible, a:focus-visible, .sb-link:focus-visible, button:focus-visible {
    outline: 2px solid var(--amber); outline-offset: 2px;
  }

    width: 30px; height: 30px; border-radius: 50%;
    background: linear-gradient(145deg, #FF9466, var(--red));
    display: flex; align-items: center; justify-content: center;
    font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.8rem; color: #1A0906;
  }

  /* ---------- Hero ---------- */
  .ov-hero { text-align: center; max-width: 660px; margin: 1rem auto 3rem; }
  .ov-hero-eyebrow {
    display: inline-flex; align-items: center; gap: 0.4rem;
    font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--amber);
    background: rgba(242,168,56,0.1); border: 1px solid rgba(242,168,56,0.3);
    padding: 0.35rem 0.85rem; border-radius: 999px; margin-bottom: 1.1rem;
  }
  .ov-hero h1 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 2.3rem; line-height: 1.15;
    margin-bottom: 0.9rem; display: inline-block;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 60%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .ov-hero-sub { font-size: 0.95rem; color: var(--muted-2); line-height: 1.65; margin-bottom: 1.8rem; }
  .ov-hero-sub strong { color: var(--ink); font-weight: 600; }

  /* ---------- Shared section head ---------- */
  section.ov-block { margin-top: 3rem; }
  section.ov-block-primary { margin-top: 3.4rem; }
  section.ov-block-secondary { margin-top: 2.6rem; opacity: 0.94; }
  section.ov-block-tiny { margin-top: 2.2rem; }
  .ov-block-head { text-align: center; max-width: 560px; margin: 0 auto 1.6rem; }
  .ov-block-head h2 { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.35rem; color: var(--ink-white); margin-bottom: 0.5rem; }
  .ov-block-primary .ov-block-head h2 { font-size: 1.55rem; }
  .ov-block-secondary .ov-block-head h2 { font-size: 1.1rem; }
  .ov-block-tiny .ov-block-head h2 { font-size: 1rem; margin-bottom: 0.3rem; }
  .ov-block-head p { font-size: 0.85rem; color: var(--muted-2); line-height: 1.6; }
  .ov-block-head.left { text-align: left; margin: 0 0 1.6rem; }
  .ov-stats-note { font-size: 0.76rem; color: var(--muted-2); font-style: italic; }

  /* ---------- What you can do here ---------- */
  .ov-capabilities { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .ov-capability { display: flex; align-items: flex-start; gap: 0.7rem; background: rgba(255,255,255,0.025); border: 1px solid var(--border); border-radius: var(--radius); padding: 0.9rem 1rem; }
  .ov-capability i { width: 32px; height: 32px; border-radius: 9px; background: rgba(232,41,27,0.12); color: var(--red); display: flex; align-items: center; justify-content: center; font-size: 0.8rem; flex-shrink: 0; margin-top: 0.1rem; }
  .ov-capability-title { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.85rem; color: var(--ink-white); margin-bottom: 0.2rem; }
  .ov-capability span { font-size: 0.78rem; color: var(--muted-2); line-height: 1.4; }

  /* ---------- Explore DELMX Community — main navigation hub, visual centerpiece ---------- */
  .ov-card {
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 1.3rem; display: flex; flex-direction: column;
    transition: transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease, background 0.5s ease;
  }
  .ov-block-primary .ov-card { padding: 1.5rem; }
  .ov-card:hover {
    background: rgba(255,255,255,0.05);
    transform: translateY(-3px);
    box-shadow: 0 8px 18px rgba(0,0,0,0.3), 0 0 12px color-mix(in srgb, var(--card-accent, var(--red)) 22%, transparent);
    border-color: color-mix(in srgb, var(--card-accent, var(--red)) 50%, var(--border));
  }
  .ov-section-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .ov-card-icon {
    width: 42px; height: 42px; border-radius: 11px; margin-bottom: 0.9rem;
    background: color-mix(in srgb, var(--card-accent, var(--red)) 16%, transparent); color: var(--card-accent, var(--red));
    display: flex; align-items: center; justify-content: center; font-size: 1.05rem;
    transition: background 0.5s ease, filter 0.5s ease;
  }
  .ov-card:hover .ov-card-icon { background: color-mix(in srgb, var(--card-accent, var(--red)) 28%, transparent); filter: brightness(1.25); }
  .ov-card h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1rem; color: var(--ink-white); margin-bottom: 0.5rem; }
  .ov-card p { font-size: 0.82rem; color: var(--muted-2); line-height: 1.55; flex: 1; margin-bottom: 1rem; }
  .ov-card-cta {
    display: block; text-align: center; text-decoration: none;
    font-size: 0.8rem; font-weight: 600; padding: 0.6rem; border-radius: var(--radius-sm);
    background: color-mix(in srgb, var(--card-accent, var(--red)) 85%, black 0%);
    background: var(--card-accent, var(--red)); color: #1A0906;
    transition: filter 0.2s ease;
  }
  .ov-card-cta:hover { filter: brightness(1.1); }
  .ov-card.soon .ov-card-cta { background: transparent; border: 1px solid var(--border); color: var(--muted); cursor: default; }

  /* ---------- Community Stats ---------- */
  .ov-stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .ov-stat-card {
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 1.2rem; text-align: center;
    box-shadow: 0 0 18px color-mix(in srgb, var(--card-accent, var(--red)) 20%, transparent);
  }
  .ov-stat-value { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.6rem; color: var(--ink-white); line-height: 1.1; }
  .ov-stat-label { font-size: 0.76rem; color: var(--muted-2); margin-top: 0.35rem; }

  /* ---------- Guidelines ---------- */
  .ov-guidelines-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 0.7rem; }
  .ov-guideline-card {
    background: rgba(255,255,255,0.025); border: 1px solid var(--border); border-radius: var(--radius-sm);
    padding: 0.85rem 0.9rem; display: flex; align-items: flex-start; gap: 0.55rem;
    box-shadow: 0 0 16px rgba(47,191,159,0.18);
  }
  .ov-guideline-card i { color: var(--teal); font-size: 0.78rem; margin-top: 0.2rem; flex-shrink: 0; }
  .ov-guideline-title { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.8rem; color: var(--ink-white); margin-bottom: 0.25rem; }
  .ov-guideline-card p { font-size: 0.74rem; color: var(--muted-2); line-height: 1.4; }

  /* ---------- Footer ---------- */
  footer.site-footer { margin-top: 3.5rem; padding-top: 2.2rem; border-top: 1px solid var(--border); }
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

  /* ---------- Responsive ---------- */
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
  @media (max-width: 980px) {
    .top-links { display: none; }
    .ov-capabilities { grid-template-columns: 1fr 1fr; }
    .ov-section-grid { grid-template-columns: 1fr 1fr; }
    .ov-stats-grid { grid-template-columns: 1fr 1fr; }
    .ov-guidelines-grid { grid-template-columns: 1fr 1fr 1fr; }
  }
  @media (max-width: 700px) {
    .ov-hero h1 { font-size: 1.7rem; }
    .ov-capabilities { grid-template-columns: 1fr; }
    .ov-section-grid { grid-template-columns: 1fr; }
    .ov-stats-grid { grid-template-columns: 1fr 1fr; }
    .ov-guidelines-grid { grid-template-columns: 1fr 1fr; }
  }
  @media (max-width: 420px) {
    .search-box { min-width: 0; }
    .ov-stats-grid { grid-template-columns: 1fr; }
    .ov-guidelines-grid { grid-template-columns: 1fr; }
  }
  /* Big page titles with gradient effect (white → gold → orange/red) */
  .page-title, .fancy-heading, .courses-head h1, section h1 {
    background: linear-gradient(90deg, #F4F6FB 0%, #F4F6FB 20%, #F4C542 50%, #E8291B 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }
</style>
</head>
<body>


<div class="sb-overlay" id="sb-overlay" aria-hidden="true"></div>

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
      <input type="text" id="search-input" placeholder="Search courses, topics, projects…" autocomplete="off" aria-label="Search the DELMX catalog">
    </form>

    <div class="top-links">
      <a href="resources.php"><i class="fa-solid fa-book"></i> Resources</a>
      <a href="about.php"><i class="fa-solid fa-circle-info"></i> About</a>
      <a href="index.php#contact" class="top-contact-link"><i class="fa-solid fa-envelope"></i> Contact</a>
    </div>

    <?php if ($eleve_connecte): ?>
    <?php else: ?>
      <a href="login.php" class="btn-ghost">Sign in</a>
    <?php endif; ?>
  </div>

  <!-- ========== Hero ========== -->
  <div class="ov-hero">
    <div class="ov-hero-eyebrow"><i class="fa-solid fa-users"></i> Community</div>
    <h1>DELMX Community</h1>
    <p class="ov-hero-sub">Where DELMX learners connect, compete, and grow together — take on real challenges, climb the leaderboard, and get ready for what's next.</p>
  </div>

  <!-- ========== What you can do here ========== -->
  <section class="ov-block">
    <div class="ov-block-head">
      <h2>What you can do here</h2>
      <p>Four things, matching the four Community sections.</p>
    </div>
    <div class="ov-capabilities">
      <?php foreach ($community_capabilities as $cap): ?>
      <div class="ov-capability">
        <i class="fa-solid <?= htmlspecialchars($cap['icon']) ?>"></i>
        <div>
          <div class="ov-capability-title"><?= htmlspecialchars($cap['title']) ?></div>
          <span><?= htmlspecialchars($cap['text']) ?></span>
        </div>
      </div>
      <?php endforeach; ?>
    </div>
  </section>

  <!-- ========== Explore DELMX Community — main navigation hub ========== -->
  <section class="ov-block ov-block-primary">
    <div class="ov-block-head">
      <h2>Explore DELMX Community</h2>
      <p>Four sections. Pick where you want to go.</p>
    </div>
    <div class="ov-section-grid">
      <?php foreach ($community_sections as $sec): ?>
      <div class="ov-card <?= $sec['status'] === 'soon' ? 'soon' : '' ?>" style="--card-accent:<?= htmlspecialchars($sec['color']) ?>">
        <div class="ov-card-icon"><i class="fa-solid <?= htmlspecialchars($sec['icon']) ?>"></i></div>
        <h3><?= htmlspecialchars($sec['title']) ?></h3>
        <p><?= htmlspecialchars($sec['desc']) ?></p>
        <a href="<?= htmlspecialchars($sec['href']) ?>" class="ov-card-cta"><?= htmlspecialchars($sec['cta']) ?></a>
      </div>
      <?php endforeach; ?>
    </div>
  </section>

  <!-- ========== Community Stats — secondary, honest zeros until DB is connected ========== -->
  <section class="ov-block ov-block-secondary">
    <div class="ov-block-head">
      <h2>Community Activity</h2>
      <p class="ov-stats-note">Live once the Community database is connected.</p>
    </div>
    <div class="ov-stats-grid">
      <div class="ov-stat-card" style="--card-accent:#4C8EF7">
        <div class="ov-stat-value"><?= (int) $stats['members'] ?></div>
        <div class="ov-stat-label">Members</div>
      </div>
      <div class="ov-stat-card" style="--card-accent:#A466E8">
        <div class="ov-stat-value"><?= (int) $stats['events_hosted'] ?></div>
        <div class="ov-stat-label">Events Hosted</div>
      </div>
      <div class="ov-stat-card" style="--card-accent:#E8291B">
        <div class="ov-stat-value"><?= (int) $stats['challenges_completed'] ?></div>
        <div class="ov-stat-label">Challenges Completed</div>
      </div>
      <div class="ov-stat-card" style="--card-accent:#F2A838">
        <div class="ov-stat-value"><?= (int) $stats['active_members'] ?></div>
        <div class="ov-stat-label">Active Members</div>
      </div>
    </div>
  </section>

  <!-- ========== Community Guidelines — small reminder, not a major section ========== -->
  <section class="ov-block ov-block-tiny">
    <div class="ov-block-head">
      <h2>Community Guidelines</h2>
    </div>
    <div class="ov-guidelines-grid">
      <?php foreach ($guidelines as $g): ?>
        <div class="ov-guideline-card">
          <i class="fa-solid fa-circle-check"></i>
          <div>
            <div class="ov-guideline-title"><?= htmlspecialchars($g['title']) ?></div>
            <p><?= htmlspecialchars($g['desc']) ?></p>
          </div>
        </div>
      <?php endforeach; ?>
    </div>
  </section>

  <footer class="site-footer">
    <div class="footer-grid">
      <div class="footer-brand-col">
        <div class="foot-logo">
          <img src="assets/delmx-logo.png" alt="DELMX logo" width="34" height="34" style="display:block;">
          <span style="font-family:'Syne',sans-serif;font-weight:800;font-size:1.1rem"><span style="color:var(--ink-white)">DEL</span><span style="color:transparent;-webkit-text-stroke:1px var(--ink-white)">M</span><span style="color:transparent;-webkit-text-stroke:1px var(--red)">X</span></span>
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
        <a href="challenges.php">Challenges</a>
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

    <div class="footer-bottom">© 2026 DELMX. All rights reserved.</div>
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

  // ---- Recherche globale (topbar) — redirige vers Courses ----
  var input = document.getElementById('search-input');
  if (input) {
    document.getElementById('search-form').addEventListener('submit', function (e) {
      e.preventDefault();
      var q = input.value.trim();
      if (q) window.location.href = 'courses.php?q=' + encodeURIComponent(q);
    });
  }
})();
</script>

</body>
</html>