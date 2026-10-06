<?php
session_start();

// ─── Require authentication ───────────────────────────────────────────────
require_once __DIR__ . '/config/database.php';
require_once __DIR__ . '/includes/auth.php';
require_authentication();

// ─────────────────────────────────────────────────────────────────────────
// Statuts pris en charge par une challenge card, une fois le backend prêt.
// Pour l'instant, tous les challenges de preview sont 'locked' — aucune
// donnée utilisateur (points, complétion) n'est inventée.
// ─────────────────────────────────────────────────────────────────────────
const CHALLENGE_STATUSES = ['locked', 'available', 'in_progress', 'completed'];

/** Couleur associée à chaque piste, cohérente avec le reste du site. */
function trackColor(string $categorie): string {
    $map = ['Data Engineering' => '#4C8EF7', 'Machine Learning' => '#A466E8', 'MLOps' => '#2FBF9F'];
    return $map[$categorie] ?? '#E8291B';
}

/**
 * Challenges à venir, présentés en avant-première.
 * TODO structure DB future :
 *   challenges(challenge_id, title, category_id, description, skills, difficulty,
 *              duration_minutes_min, duration_minutes_max, status, created_at)
 * `status` doit valoir l'une des valeurs de CHALLENGE_STATUSES ; tant que
 * la base n'est pas connectée, tout reste 'locked' — aucune progression
 * utilisateur n'est simulée.
 */
function getPreviewChallenges(?PDO $pdo): array {
    if ($pdo) {
        // TODO: SELECT ... FROM challenges JOIN categories ... WHERE status != 'locked' ORDER BY created_at DESC
        return [];
    }
    // Aucun challenge réel n'existe encore. Ne jamais afficher de contenu
    // fictif (titres, compétences, difficulté) tant que la BDD n'alimente
    // pas cette liste — la section "Coming Soon" gère cet état vide.
    return [];
}

$difficulty_colors = ['Beginner' => '#2FBF9F', 'Intermediate' => '#F2A838', 'Advanced' => '#E8291B'];

$preview_challenges = getPreviewChallenges($pdo);

$floating_skills = ['Python', 'SQL', 'Pandas', 'ETL', 'Machine Learning'];
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Challenges — DELMX Community</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@500;700;800&family=Inter:wght@400;500;600&family=Space+Mono:wght@700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
<style>
  :root {
    --bg-1: #160705; --bg-2: #0D0605; --sidebar-bg: #120807;
    --ink: #F5E9E5; --ink-white: #F4F6FB; --muted: #B08076; --muted-2: #8A6157; --border: #4A2C24;
    --red: #E8291B; --amber: #F2A838; --gold: #F4C542; --purple: #A466E8; --blue: #4C8EF7; --teal: #2FBF9F;
    --radius: 12px; --radius-sm: 8px; --sidebar-w: 214px;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html { scrollbar-width: none; -ms-overflow-style: none; scroll-behavior: smooth; }
  html::-webkit-scrollbar { display: none; }
  body {
    font-family: 'Inter', sans-serif; color: var(--ink); background-color: var(--bg-2); min-height: 100vh; overflow-x: hidden;
  }
  a { color: inherit; }

  aside.sidebar {
    position: fixed; left: 0; top: 0; bottom: 0; width: var(--sidebar-w);
    background: var(--sidebar-bg); border-right: 1px solid var(--border); padding: 1rem 0.8rem 1.5rem;
    z-index: 30; overflow-y: auto; overflow-x: hidden; scrollbar-width: none; -ms-overflow-style: none;
    display: flex; flex-direction: column; transition: transform 0.25s ease;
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

  .sb-overlay { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.55); z-index: 20; }

  .main-shell { position: relative; z-index: 1; margin-left: var(--sidebar-w); padding: 0 0 3.5rem; }
  .topbar {
    display: flex; align-items: center; gap: 1.25rem; flex-wrap: wrap;
    position: sticky; top: 0; z-index: 25; background: var(--bg-2);
    padding: 1.5rem 2rem 0.9rem; margin: 0;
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
  .menu-btn { display: none; background: transparent; border: 1px solid var(--border); color: var(--ink); border-radius: var(--radius-sm); padding: 0.5rem; cursor: pointer; transition: border-color 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease; }
  .menu-btn:hover { border-color: var(--red); box-shadow: 0 4px 12px rgba(0,0,0,0.3), 0 0 14px rgba(232,41,27,0.25); transform: translateY(-2px); }
  .search-box { flex: 1; min-width: 180px; max-width: 380px; display: flex; align-items: center; gap: 0.6rem; background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: 999px; padding: 0.55rem 1rem; transition: border-color 0.2s ease, box-shadow 0.2s ease; }
  .search-box:focus-within { border-color: var(--red); box-shadow: 0 0 18px rgba(232,41,27,0.3); }
  .search-box svg { flex-shrink: 0; color: var(--muted-2); }
  #search-input { background: none; border: none; outline: none; color: var(--ink); font-family: inherit; font-size: 0.85rem; width: 100%; min-width: 0; }
  #search-input::placeholder { color: var(--muted-2); }
  .top-links { display: flex; gap: 1.3rem; font-size: 0.85rem; margin-left: auto; }
  .top-links a { text-decoration: none; color: var(--muted); transition: color 0.2s ease; }
  .top-links a:hover, .top-links a:focus-visible { color: var(--gold); }.btn-ghost { background: transparent; border: 1px solid var(--border); color: var(--ink); font-size: 0.82rem; font-family: inherit; padding: 0.5rem 1.05rem; border-radius: var(--radius-sm); cursor: pointer; text-decoration: none; transition: border-color 0.5s ease, box-shadow 0.5s ease, color 0.5s ease, transform 0.5s ease; display: inline-flex; align-items: center; gap: 0.4rem; }
  .btn-ghost:hover { border-color: var(--red); box-shadow: 0 6px 16px rgba(0,0,0,0.3), 0 0 16px rgba(232,41,27,0.25); transform: translateY(-2px); }
  .btn-primary { background: var(--red); color: #1A0906; border: none; font-weight: 600; font-size: 0.85rem; padding: 0.85rem 1.4rem; border-radius: 10px; cursor: pointer; font-family: inherit; text-decoration: none; display: inline-flex; align-items: center; justify-content: center; gap: 0.4rem; transition: background 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease; }
  .btn-primary:hover { background: #F5321F; box-shadow: 0 8px 20px rgba(232,41,27,0.4), 0 0 20px rgba(232,41,27,0.35); transform: translateY(-2px); }
  .btn-primary:focus-visible, .btn-ghost:focus-visible, a:focus-visible, .sb-link:focus-visible, button:focus-visible { outline: 2px solid var(--amber); outline-offset: 2px; }

  .content-pad { padding: 0 2rem; }

  /* ---------- Reveal on scroll ---------- */
  .reveal { opacity: 0; transform: translateY(16px); transition: opacity 0.6s ease, transform 0.6s ease; }
  .reveal.in-view { opacity: 1; transform: translateY(0); }

  /* ---------- Hero ---------- */
  .ch-hero {
    position: relative; overflow: hidden; margin-top: 1.4rem; padding: 3.4rem 2rem 3rem; text-align: center;
    border-bottom: 1px solid var(--border);
  }
  .ch-hero-bg { position: absolute; inset: 0; z-index: 0; pointer-events: none; }
  .ch-hero-inner { position: relative; z-index: 2; max-width: 720px; margin: 0 auto; }
  .ch-badge {
    display: inline-flex; align-items: center; gap: 0.4rem; font-size: 0.7rem; font-weight: 700; letter-spacing: 0.1em;
    text-transform: uppercase; color: var(--amber); background: rgba(242,168,56,0.1); border: 1px solid rgba(242,168,56,0.3);
    padding: 0.4rem 0.9rem; border-radius: 999px; margin-bottom: 1.3rem;
  }
  .ch-badge .pulse-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--amber); }
  .ch-hero h1 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 2.5rem; line-height: 1.15; margin-bottom: 1.1rem;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 55%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .ch-hero-lede { font-size: 1rem; color: var(--ink); font-weight: 600; margin-bottom: 0.6rem; }
  .ch-hero-sub { font-size: 0.92rem; color: var(--muted-2); line-height: 1.65; max-width: 560px; margin: 0 auto 1.6rem; }
  .ch-hero-status { display: inline-flex; align-items: center; gap: 0.5rem; font-size: 0.85rem; color: var(--gold); font-weight: 600; }
  .ch-hero-status i { font-size: 0.8rem; }

  .ch-float-skills { position: relative; z-index: 2; max-width: 680px; margin: 1.6rem auto 0; height: 90px; }
  .ch-skill-chip {
    position: absolute; font-family: 'Space Mono', monospace; font-size: 0.72rem; font-weight: 700;
    color: var(--ink); background: rgba(255,255,255,0.05); border: 1px solid color-mix(in srgb, var(--chip-accent, var(--amber)) 55%, var(--border));
    padding: 0.4rem 0.8rem; border-radius: 999px; white-space: nowrap;
    box-shadow: 0 0 16px color-mix(in srgb, var(--chip-accent, var(--amber)) 35%, transparent);
    opacity: 0; animation: chipSettle 0.6s ease forwards;
  }
  @keyframes chipSettle { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }

  /* Animated grid background */
  .ch-grid-bg { position: absolute; inset: 0; opacity: 0.3; }
  .ch-grid-bg line { stroke: var(--border); stroke-width: 1; }
  .ch-grid-bg circle { fill: var(--amber); opacity: 0.4; }
  .ch-grid-bg .pulse-line { stroke: var(--red); stroke-width: 1.2; opacity: 0; animation: linePulse 4s ease-in-out infinite; }
  @keyframes linePulse { 0%,100% { opacity: 0; } 50% { opacity: 0.6; } }

  @media (prefers-reduced-motion: reduce) {
    .ch-skill-chip, .ch-grid-bg .pulse-line { animation: none !important; }
    .ch-skill-chip { opacity: 1; }
  }

  /* ---------- Section shell ---------- */
  section.ch-block { max-width: 1080px; margin: 3.6rem auto 0; }
  .ch-block-head { text-align: center; max-width: 620px; margin: 0 auto 2rem; }
  .ch-block-head h2 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.6rem; margin-bottom: 0.7rem; display: inline-block;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 60%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .ch-block-head p { font-size: 0.9rem; color: var(--muted-2); line-height: 1.65; }
  .ch-block-head .accent-line { font-size: 0.85rem; color: var(--gold); font-weight: 600; margin-top: 0.7rem; }

  /* ---------- Challenges Coming Soon panel ---------- */
  .ch-soon-panel {
    max-width: 680px; margin: 0 auto; text-align: center; padding: 3rem 2.4rem;
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius);
    position: relative; overflow: hidden;
  }
  .ch-soon-panel::after {
    content: ""; position: absolute; top: -30%; left: 50%; transform: translateX(-50%);
    width: 320px; height: 320px; background: radial-gradient(circle, rgba(232,41,27,0.14), transparent 70%);
    pointer-events: none;
  }
  .ch-soon-badge {
    position: relative; z-index: 1; display: inline-flex; align-items: center; gap: 0.4rem;
    font-size: 0.68rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: var(--gold);
    background: rgba(244,197,66,0.1); border: 1px solid rgba(244,197,66,0.35);
    padding: 0.35rem 0.8rem; border-radius: 999px; margin-bottom: 1.4rem;
  }
  .ch-soon-badge .dot { width: 6px; height: 6px; border-radius: 50%; background: var(--gold); animation: chSoonPulse 1.8s ease-in-out infinite; }
  @keyframes chSoonPulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }
  .ch-soon-icon {
    position: relative; z-index: 1; width: 64px; height: 64px; margin: 0 auto 1.4rem; border-radius: 18px;
    background: linear-gradient(145deg, #FF6A4D, var(--red)); color: #1A0906;
    display: flex; align-items: center; justify-content: center; font-size: 1.6rem;
    box-shadow: 0 8px 22px rgba(232,41,27,0.35);
  }
  .ch-soon-panel h2 {
    position: relative; z-index: 1;
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.7rem; margin-bottom: 0.9rem; display: inline-block;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 60%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .ch-soon-panel p { position: relative; z-index: 1; font-size: 0.94rem; color: var(--muted-2); line-height: 1.7; max-width: 480px; margin: 0 auto 1.6rem; }
  .ch-soon-quote {
    position: relative; z-index: 1; display: inline-block;
    font-size: 0.88rem; font-weight: 600; color: var(--gold);
    border-top: 1px solid var(--border); padding-top: 1.2rem; margin-top: 0.2rem;
  }

  /* ---------- Challenge preview cards ---------- */
  .ch-card-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 1.1rem; }
  .ch-card {
    position: relative; overflow: hidden; border-radius: var(--radius); border: 1px solid var(--border);
    background: rgba(255,255,255,0.03);
    transition: transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease;
  }
  .ch-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 14px 28px rgba(0,0,0,0.4), 0 0 18px color-mix(in srgb, var(--card-accent, var(--red)) 25%, transparent);
    border-color: color-mix(in srgb, var(--card-accent, var(--red)) 55%, var(--border));
  }
  .ch-card-art {
    position: relative; height: 170px; overflow: hidden;
    background: linear-gradient(160deg, color-mix(in srgb, var(--card-accent, var(--red)) 18%, var(--bg-1)), var(--bg-1));
  }
  .ch-card-art svg { position: absolute; inset: 0; width: 100%; height: 100%; transition: transform 0.6s ease; }
  .ch-card:hover .ch-card-art svg { transform: scale(1.06); }
  .ch-card-art::after { content: ""; position: absolute; inset: 0; background: linear-gradient(180deg, transparent 40%, rgba(13,6,5,0.92) 100%); }
  .ch-not-available {
    position: absolute; top: 0.9rem; right: 0.9rem; z-index: 2;
    font-size: 0.62rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em;
    color: #FCA5A5; background: rgba(220,38,38,0.18); border: 1px solid rgba(220,38,38,0.5);
    padding: 0.3rem 0.65rem; border-radius: 999px; display: inline-flex; align-items: center; gap: 0.35rem;
  }
  .ch-card-num {
    position: absolute; top: 0.9rem; left: 0.9rem; z-index: 2;
    font-family: 'Space Mono', monospace; font-size: 0.7rem; color: var(--muted-2);
    background: rgba(13,6,5,0.6); border: 1px solid var(--border); padding: 0.25rem 0.55rem; border-radius: 6px;
  }
  .ch-card-body { padding: 1.3rem 1.4rem 1.5rem; }
  .ch-card-cat { font-size: 0.68rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: var(--card-accent, var(--red)); margin-bottom: 0.5rem; }
  .ch-card h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.2rem; color: var(--ink-white); margin-bottom: 0.7rem; }
  .ch-card p.ch-desc { font-size: 0.85rem; color: var(--muted-2); line-height: 1.6; margin-bottom: 1rem; }
  .ch-skills { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: 1.1rem; }
  .ch-skill-tag { font-size: 0.7rem; color: var(--muted); background: rgba(255,255,255,0.04); border: 1px solid var(--border); padding: 0.22rem 0.6rem; border-radius: 999px; }
  .ch-card-meta { display: flex; gap: 1.2rem; font-size: 0.78rem; color: var(--muted-2); margin-bottom: 1.2rem; }
  .ch-card-meta span { display: inline-flex; align-items: center; gap: 0.4rem; }
  .ch-card-meta .difficulty-dot { width: 8px; height: 8px; border-radius: 50%; }
  .ch-lock-btn {
    width: 100%; display: flex; align-items: center; justify-content: center; gap: 0.55rem;
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); color: var(--muted-2);
    font-family: inherit; font-size: 0.85rem; font-weight: 600; padding: 0.8rem; border-radius: var(--radius-sm);
    cursor: not-allowed;
  }
  .ch-lock-btn i { font-size: 0.85rem; transition: transform 0.3s ease; }
  .ch-card:hover .ch-lock-btn i { transform: translateY(-1px) rotate(-6deg); }

  /* ---------- How it will work ---------- */
  .ch-steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .ch-step { background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.3rem 1.2rem; text-align: left; }
  .ch-step-num { font-family: 'Space Mono', monospace; font-size: 0.72rem; color: var(--muted-2); margin-bottom: 0.8rem; }
  .ch-step-icon { width: 40px; height: 40px; border-radius: 11px; background: rgba(232,41,27,0.14); color: var(--red); display: flex; align-items: center; justify-content: center; font-size: 1rem; margin-bottom: 0.9rem; }
  .ch-step h4 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.95rem; color: var(--ink-white); margin-bottom: 0.4rem; }
  .ch-step p { font-size: 0.8rem; color: var(--muted-2); line-height: 1.5; }

  /* ---------- Motivation section ---------- */
  .ch-motivation { text-align: center; }
  .ch-motivation p.lede { font-size: 0.92rem; color: var(--muted-2); line-height: 1.7; max-width: 640px; margin: 0 auto 2rem; }
  .ch-motivation-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.9rem; }
  .ch-mot-tile { background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.5rem 1.2rem; }
  .ch-mot-tile i { font-size: 1.3rem; color: var(--amber); margin-bottom: 0.8rem; display: block; }
  .ch-mot-tile .label { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.85rem; color: var(--ink-white); text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 0.4rem; }
  .ch-mot-tile .tag { display: inline-block; font-size: 0.68rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: var(--gold); }

  /* ---------- Final CTA ---------- */
  .ch-final {
    max-width: 1080px; margin: 4rem auto 0; padding: 2.6rem 2.2rem; text-align: center; border-radius: var(--radius);
    background: linear-gradient(135deg, rgba(232,41,27,0.14), rgba(242,168,56,0.06));
    border: 1px solid var(--red);
  }
  .ch-final h2 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.6rem; margin-bottom: 0.8rem; display: inline-block;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 60%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .ch-final p { font-size: 0.9rem; color: var(--muted-2); line-height: 1.65; max-width: 520px; margin: 0 auto; }
  .ch-final .stay-tuned { font-size: 0.9rem; color: var(--gold); font-weight: 600; margin: 1rem 0 1.6rem; }

  footer.site-footer { margin-top: 3.5rem; padding-top: 2.2rem; border-top: 1px solid var(--border); }
  .footer-grid { display: grid; grid-template-columns: 1.4fr 1fr 1fr 1fr; gap: 1.5rem; margin-bottom: 2rem; }
  .footer-brand-col .foot-logo { display: flex; align-items: center; gap: 8px; margin-bottom: 1rem; }
  .footer-brand-col p { font-size: 0.85rem; color: var(--muted-2); line-height: 1.6; max-width: 320px; margin-bottom: 1.1rem; }
  .footer-socials { display: flex; gap: 0.6rem; }
  .footer-socials a { width: 38px; height: 38px; border-radius: 9px; font-size: 1rem; background: rgba(255,255,255,0.04); border: 1px solid var(--border); display: flex; align-items: center; justify-content: center; color: var(--muted); text-decoration: none; transition: color 0.5s ease, border-color 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease; }
  .footer-socials a:hover, .footer-socials a:focus-visible { color: var(--red); border-color: var(--red); box-shadow: 0 6px 16px rgba(0,0,0,0.3), 0 0 14px rgba(232,41,27,0.3); transform: translateY(-3px); }
  .footer-col h4 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--red); margin-bottom: 0.6rem; position: relative; padding-bottom: 0.6rem; }
  .footer-col h4::after { content: ""; position: absolute; left: 0; bottom: 0; width: 22px; height: 2px; background: var(--red); }
  .footer-col { display: flex; flex-direction: column; gap: 0.5rem; }
  .footer-col a { font-size: 0.83rem; color: var(--muted-2); text-decoration: none; display: inline-block; transition: color 0.2s ease, transform 0.2s ease; }
  .footer-col a:hover, .footer-col a:focus-visible { color: var(--gold); transform: translateX(5px); }
  .footer-bottom { border-top: 1px solid var(--border); padding-top: 1.25rem; font-size: 0.78rem; color: var(--muted-2); }
  .content-pad footer.site-footer { max-width: 1080px; margin-left: auto; margin-right: auto; }

  @media (max-width: 760px) { .footer-grid { grid-template-columns: 1fr 1fr; } .footer-brand-col { grid-column: 1 / -1; } }
  @media (max-width: 700px) {
    aside.sidebar { transform: translateX(-100%); } aside.sidebar.open { transform: translateX(0); }
    .sb-close { display: block; } .sb-overlay.open { display: block; }
    .main-shell { margin-left: 0; } .menu-btn { display: inline-flex; align-items: center; justify-content: center; }
  }
  @media (max-width: 980px) {
    .top-links { display: none; }
    .ch-card-grid { grid-template-columns: 1fr; }
    .ch-steps { grid-template-columns: 1fr 1fr; }
    .ch-motivation-grid { grid-template-columns: 1fr; }
  }
  @media (max-width: 700px) {
    .content-pad { padding: 0 1.1rem; }
    .ch-hero { padding: 2.6rem 1.1rem 2.2rem; }
    .ch-hero h1 { font-size: 1.8rem; }
    .ch-steps { grid-template-columns: 1fr; }
    .ch-float-skills { display: none; }
  }
  @media (max-width: 420px) { .search-box { min-width: 0; } }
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
      <a href="challenges.php" class="sb-link active"><i class="fa-solid fa-bolt ic"></i>Challenges</a>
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



<div class="main-shell">

    <div class="topbar">
    <button class="menu-btn" id="menu-btn" aria-label="Open menu" aria-expanded="false" aria-controls="sidebar">
      <svg width="18" height="18" viewBox="0 0 20 20" fill="none"><path d="M3 5h14M3 10h14M3 15h14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
    </button>

    <form class="search-box" id="search-form" role="search" onsubmit="return false;">
      <svg width="16" height="16" viewBox="0 0 20 20" fill="none"><circle cx="9" cy="9" r="6" stroke="currentColor" stroke-width="1.4"/><path d="M17 17l-4-4" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>
      <input type="text" id="search-input" placeholder="Search courses, topics" autocomplete="off">
    </form>

    <div class="top-links">
      <a href="resources.php"><i class="fa-solid fa-book"></i> Resources</a>
      <a href="about.php"><i class="fa-solid fa-circle-info"></i> About</a>
      <a href="index.php#contact" class="top-contact-link"><i class="fa-solid fa-envelope"></i> Contact</a>
    </div>

    <button id="theme-toggle" class="theme-toggle" aria-label="Toggle dark mode">
      <i class="fa-solid fa-moon"></i>
    </button>
  </div>

<div class="ch-hero-inner">
      <div class="ch-badge"><span class="pulse-dot"></span> DELMX Community • Challenges</div>
      <h1>Ready to Challenge Yourself?</h1>
      <p class="ch-hero-lede">Real problems. Real skills. Real progress.</p>
      <p class="ch-hero-sub">DELMX Challenges are being prepared to push your Data Engineering and Machine Learning skills beyond the lessons.</p>
      <div class="ch-hero-status"><i class="fa-solid fa-hourglass-half"></i> Not available yet — but something exciting is coming.</div>
    </div>
    <div class="ch-float-skills" aria-hidden="true">
      <span class="ch-skill-chip" style="top:0px; left:0px; animation-delay:0s; --chip-accent:#F2A838;">Python</span>
      <span class="ch-skill-chip" style="top:0px; left:320px; animation-delay:0.8s; --chip-accent:#2FBF9F;">ETL</span>
      <span class="ch-skill-chip" style="top:0px; left:600px; animation-delay:1.6s; --chip-accent:#4C8EF7;">SQL</span>
      <span class="ch-skill-chip" style="top:45px; left:150px; animation-delay:2.4s; --chip-accent:#A466E8;">Pandas</span>
      <span class="ch-skill-chip" style="top:45px; left:430px; animation-delay:3.2s; --chip-accent:#E8291B;">Machine Learning</span>
    </div>
  </section>

  <div class="content-pad">

    <!-- ========== Challenges Are Coming ========== -->
    <section class="ch-block reveal">
      <?php if (empty($preview_challenges)): ?>
        <div class="ch-soon-panel">
          <span class="ch-soon-badge"><span class="dot"></span> Coming Soon</span>
          <div class="ch-soon-icon"><i class="fa-solid fa-bullseye"></i></div>
          <h2>Challenges Are Coming</h2>
          <p>Get ready to test your skills, push your limits, and prove what you can do. New challenges are on the way — stay tuned.</p>
          <span class="ch-soon-quote">Stay sharp. Your next challenge is closer than you think.</span>
        </div>
      <?php else: ?>
        <div class="ch-block-head">
          <h2>Challenges Are Coming</h2>
          <p>Forget passive learning. Soon, you'll face real-world problems, limited resources, and challenges designed to make you think, build, debug, and solve.</p>
          <div class="accent-line">Your next challenge won't ask you to memorize. It will ask you to build.</div>
        </div>
      <?php endif; ?>
    </section>

    <!-- ========== Challenge preview cards ========== -->
    <?php if (!empty($preview_challenges)): ?>
    <section class="ch-block">
      <div class="ch-card-grid">
        <?php foreach ($preview_challenges as $i => $ch):
          $couleur = trackColor($ch['category']);
          $diff_couleur = $difficulty_colors[$ch['difficulty']] ?? '#F2A838';
        ?>
        <div class="ch-card reveal" style="--card-accent:<?= htmlspecialchars($couleur) ?>; transition-delay:<?= $i * 0.1 ?>s">
          <div class="ch-card-art">
            <div class="ch-card-num">0<?= $i + 1 ?></div>
            <span class="ch-not-available"><i class="fa-solid fa-lock"></i> Not Available Yet</span>
            <?php if ($ch['category'] === 'Data Engineering'): ?>
              <svg viewBox="0 0 400 170" preserveAspectRatio="xMidYMid slice" style="color:<?= htmlspecialchars($couleur) ?>" aria-hidden="true">
                <g fill="none" stroke="currentColor" stroke-width="1.4" opacity="0.85">
                  <rect x="30" y="35" width="70" height="100" rx="6"/>
                  <line x1="30" y1="58" x2="100" y2="58"/>
                  <line x1="30" y1="81" x2="100" y2="81"/>
                  <line x1="30" y1="104" x2="100" y2="104"/>
                </g>
                <g fill="currentColor" opacity="0.85">
                  <circle cx="40" cy="46" r="2"/><circle cx="40" cy="69" r="2"/><circle cx="40" cy="92" r="2"/><circle cx="40" cy="115" r="2"/>
                </g>
                <g stroke="currentColor" stroke-width="1.4" stroke-dasharray="4 5" opacity="0.6" fill="none">
                  <path d="M100,85 L280,85"/>
                </g>
                <g fill="currentColor" opacity="0.9">
                  <circle cx="150" cy="85" r="3"/><circle cx="200" cy="85" r="3"/><circle cx="250" cy="85" r="3"/>
                </g>
                <g fill="none" stroke="currentColor" stroke-width="1.4" opacity="0.85">
                  <ellipse cx="330" cy="55" rx="35" ry="12"/>
                  <path d="M295,55 L295,115 A35,12 0 0 0 365,115 L365,55"/>
                  <ellipse cx="330" cy="85" rx="35" ry="12" opacity="0.5"/>
                </g>
              </svg>
            <?php elseif ($ch['category'] === 'Machine Learning'): ?>
              <svg viewBox="0 0 400 170" preserveAspectRatio="xMidYMid slice" style="color:<?= htmlspecialchars($couleur) ?>" aria-hidden="true">
                <g stroke="currentColor" stroke-width="1" opacity="0.5">
                  <path d="M70,40 L200,35"/><path d="M70,40 L200,72"/><path d="M70,40 L200,110"/><path d="M70,40 L200,145"/>
                  <path d="M70,85 L200,35"/><path d="M70,85 L200,72"/><path d="M70,85 L200,110"/><path d="M70,85 L200,145"/>
                  <path d="M70,130 L200,35"/><path d="M70,130 L200,72"/><path d="M70,130 L200,110"/><path d="M70,130 L200,145"/>
                  <path d="M200,35 L330,60"/><path d="M200,72 L330,60"/><path d="M200,110 L330,60"/><path d="M200,145 L330,60"/>
                  <path d="M200,35 L330,110"/><path d="M200,72 L330,110"/><path d="M200,110 L330,110"/><path d="M200,145 L330,110"/>
                </g>
                <g fill="currentColor">
                  <circle cx="70" cy="40" r="5" opacity="0.9"/><circle cx="70" cy="85" r="5" opacity="0.9"/><circle cx="70" cy="130" r="5" opacity="0.9"/>
                  <circle cx="200" cy="35" r="5" opacity="0.9"/><circle cx="200" cy="72" r="5" opacity="0.9"/><circle cx="200" cy="110" r="5" opacity="0.9"/><circle cx="200" cy="145" r="5" opacity="0.9"/>
                  <circle cx="330" cy="60" r="6" opacity="0.95"/><circle cx="330" cy="110" r="6" opacity="0.95"/>
                </g>
              </svg>
            <?php else: ?>
              <svg viewBox="0 0 400 170" preserveAspectRatio="xMidYMid slice" style="color:<?= htmlspecialchars($couleur) ?>" aria-hidden="true">
                <g fill="none" stroke="currentColor" stroke-width="1.4" opacity="0.8">
                  <path d="M110,60 a22,22 0 0 1 42,-10 a26,26 0 0 1 46,6 a20,20 0 0 1 -4,40 h-80 a18,18 0 0 1 -4,-36z"/>
                </g>
                <g fill="none" stroke="currentColor" stroke-width="1.6" opacity="0.9">
                  <circle cx="290" cy="95" r="22"/>
                  <circle cx="290" cy="95" r="7" fill="currentColor" opacity="0.9" stroke="none"/>
                  <path d="M290,66 L290,58 M290,124 L290,132 M261,95 L253,95 M319,95 L327,95 M270,75 L264,69 M310,75 L316,69 M270,115 L264,121 M310,115 L316,121"/>
                </g>
                <g fill="none" stroke="currentColor" stroke-width="1.4" stroke-dasharray="4 5" opacity="0.6">
                  <path d="M150,100 Q210,140 268,108"/>
                  <path d="M268,82 Q210,50 155,72"/>
                </g>
                <g fill="currentColor" opacity="0.85">
                  <circle cx="200" cy="128" r="3"/><circle cx="200" cy="60" r="3"/>
                </g>
              </svg>
            <?php endif; ?>
          </div>
          <div class="ch-card-body">
            <div class="ch-card-cat"><?= htmlspecialchars(strtoupper($ch['category'])) ?></div>
            <h3><?= htmlspecialchars($ch['title']) ?></h3>
            <p class="ch-desc"><?= htmlspecialchars($ch['description']) ?></p>
            <div class="ch-skills">
              <?php foreach ($ch['skills'] as $skill): ?><span class="ch-skill-tag"><?= htmlspecialchars($skill) ?></span><?php endforeach; ?>
            </div>
            <div class="ch-card-meta">
              <span><span class="difficulty-dot" style="background:<?= htmlspecialchars($diff_couleur) ?>"></span> <?= htmlspecialchars($ch['difficulty']) ?></span>
              <span><i class="fa-regular fa-clock"></i> <?= htmlspecialchars($ch['duration']) ?></span>
            </div>
            <button type="button" class="ch-lock-btn" disabled><i class="fa-solid fa-lock"></i> Challenge Locked</button>
          </div>
        </div>
        <?php endforeach; ?>
      </div>
    </section>
    <?php endif; ?>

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
        <div class="footer-col"><h4>Quick Links</h4><a href="overview.php">Community</a><a href="about.php">About</a></div>
        <div class="footer-col"><h4>Resources</h4><a href="resources.php">Write-ups</a></div>
        <div class="footer-col"><h4>Path</h4><a href="path.php">Explore</a></div>
      </div>
      <div class="footer-bottom">© 2026 DELMX. All rights reserved.</div>
    </footer>

  </div>
</div>

<script>
(function () {
  // ---- Sticky topbar: subtle shadow once the page has scrolled ----
  var topbar = document.querySelector('.topbar');
  if (topbar) {
    window.addEventListener('scroll', function () {
      topbar.classList.toggle('scrolled', window.scrollY > 8);
    }, { passive: true });
  }

  var sidebar = document.getElementById('sidebar');
  var scrollSauvegarde = sessionStorage.getItem('sidebarScrollTop');
  if (scrollSauvegarde !== null) { sidebar.scrollTop = parseInt(scrollSauvegarde, 10); }
  sidebar.addEventListener('scroll', function () {
    sessionStorage.setItem('sidebarScrollTop', sidebar.scrollTop);
  });

  var overlay = document.getElementById('sb-overlay');
  var menuBtn = document.getElementById('menu-btn');
  var closeBtn = document.getElementById('sb-close');
  function openMenu() { sidebar.classList.add('open'); overlay.classList.add('open'); menuBtn.setAttribute('aria-expanded', 'true'); }
  function closeMenu() { sidebar.classList.remove('open'); overlay.classList.remove('open'); menuBtn.setAttribute('aria-expanded', 'false'); }
  menuBtn.addEventListener('click', openMenu);
  closeBtn.addEventListener('click', closeMenu);
  overlay.addEventListener('click', closeMenu);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeMenu(); });

  var topSearchInput = document.getElementById('search-input');
  if (topSearchInput) {
    document.getElementById('search-form').addEventListener('submit', function (e) {
      e.preventDefault();
      var q = topSearchInput.value.trim();
      if (q) window.location.href = 'courses.php?q=' + encodeURIComponent(q);
    });
  }

  // ---- Apparition au défilement — léger, performance-friendly ----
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
    }, { threshold: 0.15 });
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
</script>

</body>
</html>