<?php
session_start();
require_once __DIR__ . '/config/database.php';
require_once __DIR__ . '/includes/auth.php';
require_authentication();

// ─────────────────────────────────────────────────────────────────────────
// Types d'événements à venir — présentés en avant-première, aucune date ni
// événement réel n'est inventé.
// TODO structure DB future :
//   events(event_id, title, type_id, description, event_date, status)
//   event_types(type_id, label, icon, color)
// Tant que la BDD n'est pas connectée, cette page reste une préview honnête :
// aucun événement listé, seulement les types d'événements prévus.
// ─────────────────────────────────────────────────────────────────────────
const EVENT_STATUSES = ['locked', 'scheduled', 'live', 'past'];

function getUpcomingEvents(?PDO $pdo): array {
    if ($pdo) {
        // TODO: SELECT ... FROM events WHERE status IN ('scheduled','live') ORDER BY event_date ASC
        return [];
    }
    return []; // Aucun événement réel n'existe encore.
}

$event_types = [
    ['icon' => 'fa-chalkboard-user', 'title' => 'Workshops', 'color' => '#4C8EF7',
     'desc' => 'Guided sessions on real Data Engineering and Machine Learning topics, led by the DELMX team.'],
    ['icon' => 'fa-code',            'title' => 'Coding Sessions', 'color' => '#E8291B',
     'desc' => 'Live, hands-on sessions where the community codes together and solves real problems.'],
    ['icon' => 'fa-users',           'title' => 'Study Groups', 'color' => '#A466E8',
     'desc' => 'Small groups learning the same material together, sharing progress and helping each other.'],
    ['icon' => 'fa-champagne-glasses', 'title' => 'Community Events', 'color' => '#2FBF9F',
     'desc' => 'Open gatherings for the DELMX community to connect, share progress, and celebrate milestones.'],
];

$how_it_works = [
    ['num' => '01', 'icon' => 'fa-bell',            'title' => 'Get Notified',  'text' => 'Once events launch, you\'ll see them here and across DELMX Community.'],
    ['num' => '02', 'icon' => 'fa-calendar-check',  'title' => 'Reserve a Spot', 'text' => 'Join the events that match what you\'re learning right now.'],
    ['num' => '03', 'icon' => 'fa-people-group',    'title' => 'Show Up',        'text' => 'Learn live with the DELMX Community, not alone.'],
    ['num' => '04', 'icon' => 'fa-users',           'title' => 'Stay Connected',            'text' => 'Keep learning with the community after each session.'],
];

$upcoming_events = getUpcomingEvents($pdo);
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Events — DELMX Community</title>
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
  .reveal { opacity: 0; transform: translateY(16px); transition: opacity 0.6s ease, transform 0.6s ease; }
  .reveal.in-view { opacity: 1; transform: translateY(0); }

  /* ---------- Hero ---------- */
  .ev-hero { position: relative; overflow: hidden; margin-top: 1.4rem; padding: 3.4rem 2rem 3rem; text-align: center; border-bottom: 1px solid var(--border); }
  .ev-hero-bg { position: absolute; inset: 0; z-index: 0; pointer-events: none; opacity: 0.3; }
  .ev-hero-bg line { stroke: var(--border); stroke-width: 1; }
  .ev-hero-bg circle { fill: var(--purple); opacity: 0.4; }
  .ev-hero-inner { position: relative; z-index: 2; max-width: 680px; margin: 0 auto; }
  .ev-badge {
    display: inline-flex; align-items: center; gap: 0.4rem; font-size: 0.7rem; font-weight: 700; letter-spacing: 0.1em;
    text-transform: uppercase; color: var(--purple); background: rgba(164,102,232,0.1); border: 1px solid rgba(164,102,232,0.3);
    padding: 0.4rem 0.9rem; border-radius: 999px; margin-bottom: 1.3rem;
  }
  .ev-badge .dot { width: 6px; height: 6px; border-radius: 50%; background: var(--purple); }
  .ev-hero h1 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 2.4rem; line-height: 1.15; margin-bottom: 1.1rem;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 55%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .ev-hero-sub { font-size: 0.92rem; color: var(--muted-2); line-height: 1.65; max-width: 560px; margin: 0 auto 1.6rem; }
  .ev-hero-status { display: inline-flex; align-items: center; gap: 0.5rem; font-size: 0.85rem; color: var(--gold); font-weight: 600; }
  .ev-hero-status i { font-size: 0.8rem; }

  /* ---------- Section shell ---------- */
  section.ev-block { max-width: 1080px; margin: 3.6rem auto 0; }
  .ev-block-head { text-align: center; max-width: 620px; margin: 0 auto 2rem; }
  .ev-block-head h2 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.6rem; margin-bottom: 0.7rem; display: inline-block;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 60%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .ev-block-head p { font-size: 0.9rem; color: var(--muted-2); line-height: 1.65; }

  /* ---------- No events yet (honest empty state) ---------- */
  .ev-empty { max-width: 680px; margin: 0 auto; text-align: center; padding: 2.2rem 1.6rem; background: rgba(255,255,255,0.025); border: 1px dashed var(--border); border-radius: var(--radius); }
  .ev-empty .ev-empty-icon { width: 50px; height: 50px; border-radius: 50%; margin: 0 auto 1rem; background: rgba(242,168,56,0.14); color: var(--amber); display: flex; align-items: center; justify-content: center; font-size: 1.2rem; }
  .ev-empty h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1rem; color: var(--ink-white); margin-bottom: 0.5rem; }
  .ev-empty p { font-size: 0.85rem; color: var(--muted-2); max-width: 460px; margin: 0 auto; line-height: 1.55; }

  /* ---------- Event type cards ---------- */
  .ev-type-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .ev-type-card {
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.3rem 1.2rem;
    transition: transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease, background 0.5s ease;
  }
  .ev-type-card:hover {
    background: rgba(255,255,255,0.05); transform: translateY(-3px);
    box-shadow: 0 10px 22px rgba(0,0,0,0.35), 0 0 16px color-mix(in srgb, var(--card-accent, var(--purple)) 28%, transparent);
    border-color: color-mix(in srgb, var(--card-accent, var(--purple)) 50%, var(--border));
  }
  .ev-type-icon {
    width: 42px; height: 42px; border-radius: 11px; margin-bottom: 1rem;
    background: color-mix(in srgb, var(--card-accent, var(--purple)) 16%, transparent); color: var(--card-accent, var(--purple));
    display: flex; align-items: center; justify-content: center; font-size: 1.05rem;
    transition: background 0.5s ease, filter 0.5s ease;
  }
  .ev-type-card:hover .ev-type-icon { background: color-mix(in srgb, var(--card-accent, var(--purple)) 28%, transparent); filter: brightness(1.2); }
  .ev-type-card h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1rem; color: var(--ink-white); margin-bottom: 0.5rem; }
  .ev-type-card p { font-size: 0.82rem; color: var(--muted-2); line-height: 1.55; }

  /* ---------- How it will work ---------- */
  .ev-steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .ev-step { background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.3rem 1.2rem; text-align: left; }
  .ev-step-num { font-family: 'Space Mono', monospace; font-size: 0.72rem; color: var(--muted-2); margin-bottom: 0.8rem; }
  .ev-step-icon { width: 40px; height: 40px; border-radius: 11px; background: rgba(242,168,56,0.14); color: var(--amber); display: flex; align-items: center; justify-content: center; font-size: 1rem; margin-bottom: 0.9rem; }
  .ev-step h4 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.95rem; color: var(--ink-white); margin-bottom: 0.4rem; }
  .ev-step p { font-size: 0.8rem; color: var(--muted-2); line-height: 1.5; }

  /* ---------- Final CTA ---------- */
  .ev-final {
    max-width: 1080px; margin: 4rem auto 0; padding: 2.6rem 2.2rem; text-align: center; border-radius: var(--radius);
    background: linear-gradient(135deg, rgba(232,41,27,0.14), rgba(242,168,56,0.06));
    border: 1px solid var(--red);
  }
  .ev-final h2 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.6rem; margin-bottom: 0.8rem; display: inline-block;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 60%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .ev-final p { font-size: 0.9rem; color: var(--muted-2); line-height: 1.65; max-width: 520px; margin: 0 auto 1.6rem; }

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
  @media (max-width: 980px) { .top-links { display: none; } .ev-type-grid { grid-template-columns: 1fr 1fr; } .ev-steps { grid-template-columns: 1fr 1fr; } }
  @media (max-width: 700px) {
    .content-pad { padding: 0 1.1rem; }
    .ev-hero { padding: 2.6rem 1.1rem 2.2rem; }
    .ev-hero h1 { font-size: 1.8rem; }
    .ev-type-grid { grid-template-columns: 1fr; }
    .ev-steps { grid-template-columns: 1fr; }
  }
  @media (max-width: 420px) { .search-box { min-width: 0; } }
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
      <a href="overview.php" class="sb-link"><i class="fa-solid fa-users ic"></i>Overview</a>
      <a href="challenges.php" class="sb-link"><i class="fa-solid fa-bolt ic"></i>Challenges</a>
      <a href="leaderboard.php" class="sb-link"><i class="fa-solid fa-arrow-trend-up ic"></i>Leaderboard</a>
      <a href="events.php" class="sb-link active"><i class="fa-solid fa-calendar ic"></i>Events</a>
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
// Types d'événements à venir — présentés en avant-première, aucune date ni
// événement réel n'est inventé.
// TODO structure DB future :
//   events(event_id, title, type_id, description, event_date, status)
//   event_types(type_id, label, icon, color)
// Tant que la BDD n'est pas connectée, cette page reste une préview honnête :
// aucun événement listé, seulement les types d'événements prévus.
// ─────────────────────────────────────────────────────────────────────────
const EVENT_STATUSES = ['locked', 'scheduled', 'live', 'past'];

function getUpcomingEvents(?PDO $pdo): array {
    if ($pdo) {
        // TODO: SELECT ... FROM events WHERE status IN ('scheduled','live') ORDER BY event_date ASC
        return [];
    }
    return []; // Aucun événement réel n'existe encore.
}

$event_types = [
    ['icon' => 'fa-chalkboard-user', 'title' => 'Workshops', 'color' => '#4C8EF7',
     'desc' => 'Guided sessions on real Data Engineering and Machine Learning topics, led by the DELMX team.'],
    ['icon' => 'fa-code',            'title' => 'Coding Sessions', 'color' => '#E8291B',
     'desc' => 'Live, hands-on sessions where the community codes together and solves real problems.'],
    ['icon' => 'fa-users',           'title' => 'Study Groups', 'color' => '#A466E8',
     'desc' => 'Small groups learning the same material together, sharing progress and helping each other.'],
    ['icon' => 'fa-champagne-glasses', 'title' => 'Community Events', 'color' => '#2FBF9F',
     'desc' => 'Open gatherings for the DELMX community to connect, share progress, and celebrate milestones.'],
];

$how_it_works = [
    ['num' => '01', 'icon' => 'fa-bell',            'title' => 'Get Notified',  'text' => 'Once events launch, you\'ll see them here and across DELMX Community.'],
    ['num' => '02', 'icon' => 'fa-calendar-check',  'title' => 'Reserve a Spot', 'text' => 'Join the events that match what you\'re learning right now.'],
    ['num' => '03', 'icon' => 'fa-people-group',    'title' => 'Show Up',        'text' => 'Learn live with the DELMX Community, not alone.'],
    ['num' => '04', 'icon' => 'fa-users',           'title' => 'Stay Connected',            'text' => 'Keep learning with the community after each session.'],
];

$upcoming_events = getUpcomingEvents($pdo);
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Events — DELMX Community</title>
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
  .sb-close { display: none; background: none; border: none; color: var(--muted); cursor: pointer; padding: 4px; }
  nav.sb-nav { flex: 1; }
  .sb-group { margin-bottom: 1.5rem; }
  .sb-label { font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted-2); padding: 0 0.5rem; margin-bottom: 0.7rem; }
  .sb-link { display: flex; align-items: center; gap: 0.5rem; padding: 0.56rem 0.6rem; border-radius: var(--radius-sm); font-size: 0.88rem; color: var(--muted); text-decoration: none; line-height: 1.3; }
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

  .main-shell { position: relative; z-index: 1; margin-left: var(--sidebar-w); padding: 0 0 3.5rem; }
  .topbar {
    display: flex; align-items: center; gap: 1.25rem; flex-wrap: wrap;
    position: sticky; top: 0; z-index: 25; background: var(--bg-2);
    padding: 1.5rem 2rem 0.9rem; margin: 0;
    transition: box-shadow 0.25s ease, border-color 0.25s ease;
    border-bottom: 1px solid transparent;
  }
  .topbar.scrolled { box-shadow: 0 8px 20px rgba(0,0,0,0.35); border-bottom-color: var(--border); }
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
  .reveal { opacity: 0; transform: translateY(16px); transition: opacity 0.6s ease, transform 0.6s ease; }
  .reveal.in-view { opacity: 1; transform: translateY(0); }

  /* ---------- Hero ---------- */
  .ev-hero { position: relative; overflow: hidden; margin-top: 1.4rem; padding: 3.4rem 2rem 3rem; text-align: center; border-bottom: 1px solid var(--border); }
  .ev-hero-bg { position: absolute; inset: 0; z-index: 0; pointer-events: none; opacity: 0.3; }
  .ev-hero-bg line { stroke: var(--border); stroke-width: 1; }
  .ev-hero-bg circle { fill: var(--purple); opacity: 0.4; }
  .ev-hero-inner { position: relative; z-index: 2; max-width: 680px; margin: 0 auto; }
  .ev-badge {
    display: inline-flex; align-items: center; gap: 0.4rem; font-size: 0.7rem; font-weight: 700; letter-spacing: 0.1em;
    text-transform: uppercase; color: var(--purple); background: rgba(164,102,232,0.1); border: 1px solid rgba(164,102,232,0.3);
    padding: 0.4rem 0.9rem; border-radius: 999px; margin-bottom: 1.3rem;
  }
  .ev-badge .dot { width: 6px; height: 6px; border-radius: 50%; background: var(--purple); }
  .ev-hero h1 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 2.4rem; line-height: 1.15; margin-bottom: 1.1rem;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 55%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .ev-hero-sub { font-size: 0.92rem; color: var(--muted-2); line-height: 1.65; max-width: 560px; margin: 0 auto 1.6rem; }
  .ev-hero-status { display: inline-flex; align-items: center; gap: 0.5rem; font-size: 0.85rem; color: var(--gold); font-weight: 600; }
  .ev-hero-status i { font-size: 0.8rem; }

  /* ---------- Section shell ---------- */
  section.ev-block { max-width: 1080px; margin: 3.6rem auto 0; }
  .ev-block-head { text-align: center; max-width: 620px; margin: 0 auto 2rem; }
  .ev-block-head h2 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.6rem; margin-bottom: 0.7rem; display: inline-block;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 60%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .ev-block-head p { font-size: 0.9rem; color: var(--muted-2); line-height: 1.65; }

  /* ---------- No events yet (honest empty state) ---------- */
  .ev-empty { max-width: 680px; margin: 0 auto; text-align: center; padding: 2.2rem 1.6rem; background: rgba(255,255,255,0.025); border: 1px dashed var(--border); border-radius: var(--radius); }
  .ev-empty .ev-empty-icon { width: 50px; height: 50px; border-radius: 50%; margin: 0 auto 1rem; background: rgba(242,168,56,0.14); color: var(--amber); display: flex; align-items: center; justify-content: center; font-size: 1.2rem; }
  .ev-empty h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1rem; color: var(--ink-white); margin-bottom: 0.5rem; }
  .ev-empty p { font-size: 0.85rem; color: var(--muted-2); max-width: 460px; margin: 0 auto; line-height: 1.55; }

  /* ---------- Event type cards ---------- */
  .ev-type-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .ev-type-card {
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.3rem 1.2rem;
    transition: transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease, background 0.5s ease;
  }
  .ev-type-card:hover {
    background: rgba(255,255,255,0.05); transform: translateY(-3px);
    box-shadow: 0 10px 22px rgba(0,0,0,0.35), 0 0 16px color-mix(in srgb, var(--card-accent, var(--purple)) 28%, transparent);
    border-color: color-mix(in srgb, var(--card-accent, var(--purple)) 50%, var(--border));
  }
  .ev-type-icon {
    width: 42px; height: 42px; border-radius: 11px; margin-bottom: 1rem;
    background: color-mix(in srgb, var(--card-accent, var(--purple)) 16%, transparent); color: var(--card-accent, var(--purple));
    display: flex; align-items: center; justify-content: center; font-size: 1.05rem;
    transition: background 0.5s ease, filter 0.5s ease;
  }
  .ev-type-card:hover .ev-type-icon { background: color-mix(in srgb, var(--card-accent, var(--purple)) 28%, transparent); filter: brightness(1.2); }
  .ev-type-card h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1rem; color: var(--ink-white); margin-bottom: 0.5rem; }
  .ev-type-card p { font-size: 0.82rem; color: var(--muted-2); line-height: 1.55; }

  /* ---------- How it will work ---------- */
  .ev-steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .ev-step { background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.3rem 1.2rem; text-align: left; }
  .ev-step-num { font-family: 'Space Mono', monospace; font-size: 0.72rem; color: var(--muted-2); margin-bottom: 0.8rem; }
  .ev-step-icon { width: 40px; height: 40px; border-radius: 11px; background: rgba(242,168,56,0.14); color: var(--amber); display: flex; align-items: center; justify-content: center; font-size: 1rem; margin-bottom: 0.9rem; }
  .ev-step h4 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.95rem; color: var(--ink-white); margin-bottom: 0.4rem; }
  .ev-step p { font-size: 0.8rem; color: var(--muted-2); line-height: 1.5; }

  /* ---------- Final CTA ---------- */
  .ev-final {
    max-width: 1080px; margin: 4rem auto 0; padding: 2.6rem 2.2rem; text-align: center; border-radius: var(--radius);
    background: linear-gradient(135deg, rgba(232,41,27,0.14), rgba(242,168,56,0.06));
    border: 1px solid var(--red);
  }
  .ev-final h2 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.6rem; margin-bottom: 0.8rem; display: inline-block;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 60%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .ev-final p { font-size: 0.9rem; color: var(--muted-2); line-height: 1.65; max-width: 520px; margin: 0 auto 1.6rem; }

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
  @media (max-width: 980px) { .top-links { display: none; } .ev-type-grid { grid-template-columns: 1fr 1fr; } .ev-steps { grid-template-columns: 1fr 1fr; } }
  @media (max-width: 700px) {
    .content-pad { padding: 0 1.1rem; }
    .ev-hero { padding: 2.6rem 1.1rem 2.2rem; }
    .ev-hero h1 { font-size: 1.8rem; }
    .ev-type-grid { grid-template-columns: 1fr; }
    .ev-steps { grid-template-columns: 1fr; }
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
  <section class="ev-hero">
    <svg class="ev-hero-bg" width="100%" height="100%" viewBox="0 0 1000 340" preserveAspectRatio="none" aria-hidden="true">
      <line x1="0" y1="70" x2="1000" y2="70"/><line x1="0" y1="150" x2="1000" y2="150"/><line x1="0" y1="230" x2="1000" y2="230"/>
      <line x1="150" y1="0" x2="150" y2="340"/><line x1="380" y1="0" x2="380" y2="340"/><line x1="620" y1="0" x2="620" y2="340"/><line x1="850" y1="0" x2="850" y2="340"/>
      <circle cx="150" cy="70" r="3"/><circle cx="380" cy="150" r="3"/><circle cx="620" cy="230" r="3"/><circle cx="850" cy="70" r="3"/>
    </svg>
    <div class="ev-hero-inner">
      <div class="ev-badge"><span class="dot"></span> DELMX Community • Events</div>
      <h1>Learning Is Better Together</h1>
      <p class="ev-hero-sub">DELMX Events are being prepared — live workshops, coding sessions, and study groups where the community learns and builds together.</p>
      <div class="ev-hero-status"><i class="fa-solid fa-hourglass-half"></i> No events scheduled yet — but they're on the way.</div>
    </div>
  </section>

  <div class="content-pad">

    <!-- ========== No events yet ========== -->
    <section class="ev-block reveal">
      <div class="ev-empty">
        <div class="ev-empty-icon"><i class="fa-solid fa-calendar-days"></i></div>
        <h3>No events scheduled yet</h3>
        <p>DELMX Events haven't launched. Once they do, upcoming sessions will show up right here.</p>
      </div>
    </section>

    <!-- ========== What Events Will Look Like ========== -->
    <section class="ev-block reveal">
      <div class="ev-block-head">
        <h2>What Events Will Look Like</h2>
        <p>Four kinds of sessions, all built around learning with other people instead of alone.</p>
      </div>
      <div class="ev-type-grid">
        <?php foreach ($event_types as $i => $type): ?>
        <div class="ev-type-card reveal" style="--card-accent:<?= htmlspecialchars($type['color']) ?>; transition-delay:<?= $i * 0.1 ?>s">
          <div class="ev-type-icon"><i class="fa-solid <?= htmlspecialchars($type['icon']) ?>"></i></div>
          <h3><?= htmlspecialchars($type['title']) ?></h3>
          <p><?= htmlspecialchars($type['desc']) ?></p>
        </div>
        <?php endforeach; ?>
      </div>
    </section>

    <!-- ========== How It Will Work ========== -->
    <section class="ev-block reveal">
      <div class="ev-block-head"><h2>How It Will Work</h2></div>
      <div class="ev-steps">
        <?php foreach ($how_it_works as $i => $step): ?>
        <div class="ev-step reveal" style="transition-delay:<?= $i * 0.1 ?>s">
          <div class="ev-step-num"><?= htmlspecialchars($step['num']) ?></div>
          <div class="ev-step-icon"><i class="fa-solid <?= htmlspecialchars($step['icon']) ?>"></i></div>
          <h4><?= htmlspecialchars($step['title']) ?></h4>
          <p><?= htmlspecialchars($step['text']) ?></p>
        </div>
        <?php endforeach; ?>
      </div>
    </section>

    <!-- ========== Final CTA ========== -->
    <section class="ev-final reveal">
      <h2>Stay Close to the Community.</h2>
      <p>While Events are in the works, the rest of DELMX Community is already open — jump into a discussion or take on a challenge.</p>
      <a href="overview.php" class="btn-primary">Explore DELMX Community</a>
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
</script>

</body>
</html>