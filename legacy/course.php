<?php
session_start();

// ─── Require authentication ───────────────────────────────────────────────
require_once __DIR__ . '/config/database.php';
require_once __DIR__ . '/includes/auth.php';
require_authentication();

require_once __DIR__ . '/course-data.php';

// ─── Session / utilisateur ─────────────────────────────────────────────────
$eleve_connecte = true;
$eleve_nom = $_SESSION['eleve_nom'];
$eleve_id  = $_SESSION['eleve_id'] ?? null; // TODO: renseigner eleve_id en session au login, une fois la table `eleves` prête.

// ─── Course lookup ──────────────────────────────────────────────────
$course_id = isset($_GET['id']) ? preg_replace('/[^a-z0-9\-]/', '', strtolower((string) $_GET['id'])) : '';
$course = $course_id !== '' ? getCourseMeta($course_id) : null;

if (!$course) {
    header('Location: courses.php');
    exit();
}

$pdo = null; // TODO: require config/db.php once ready; getPDO() there.
$curriculum = getCourseCurriculum($course_id);
$hasCurriculum = !empty($curriculum);
$flatItems = $hasCurriculum ? flattenCurriculum($curriculum) : [];
$totalItems = count($flatItems);
$totalLessons = count(array_filter($flatItems, fn($i) => $i['type'] === 'lesson'));
$totalModules = count($curriculum);

$state = getUserCourseState($pdo, $eleve_id, $course_id);
$completedIds = $state['completed_items'];
$completedCount = count($completedIds);
$progressPct = $totalItems > 0 ? (int) round(($completedCount / $totalItems) * 100) : 0;
$isCompleted = $hasCurriculum && $totalItems > 0 && $completedCount === $totalItems;

$nextItem = $hasCurriculum ? getNextIncompleteItem($curriculum, $completedIds) : null;
$ctaLabel = $isCompleted ? 'Review Course' : ($completedCount > 0 ? 'Continue Learning' : 'Start Learning');
$ctaTarget = $nextItem ? ('lesson.php?course=' . urlencode($course_id) . '&id=' . urlencode($nextItem['id']))
    : ($hasCurriculum ? ('lesson.php?course=' . urlencode($course_id) . '&id=' . urlencode($flatItems[0]['id'])) : null);
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title><?= htmlspecialchars($course['title']) ?> — DELMX</title>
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

  * { box-sizing: border-box; margin: 0; padding: 0; }
  html { scrollbar-width: none; -ms-overflow-style: none; }
  html::-webkit-scrollbar { display: none; }

  body { font-family: 'Inter', sans-serif; color: var(--ink); background-color: var(--bg-2); min-height: 100vh; overflow-x: hidden; }
  a { color: inherit; }

  /* ---------- Sidebar (shared) ---------- */
  aside.sidebar {
    position: fixed; left: 0; top: 0; bottom: 0; width: var(--sidebar-w);
    background: var(--sidebar-bg); border-right: 1px solid var(--border);
    padding: 1rem 0.8rem 1.5rem; z-index: 30;
    overflow-y: auto; overflow-x: hidden; scrollbar-width: none; -ms-overflow-style: none;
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
  .sb-link .ic { width: 16px; font-size: 0.92rem; text-align: center; flex-shrink: 0; }
  @media (max-height: 900px) {
    .sb-group { margin-bottom: 0.4rem; }
    .sb-link { padding: 0.3rem 0.52rem; }
    .sb-logo { margin-bottom: 1.4rem; }
  }
  .sb-overlay { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.55); z-index: 20; }

  /* ---------- Main shell / topbar (shared) ---------- */
  .main-shell { position: relative; z-index: 1; margin-left: var(--sidebar-w); padding: 1.5rem 2rem 4rem; }
  .topbar {
    display: flex; align-items: center; gap: 1.25rem; margin-bottom: 2rem; flex-wrap: wrap;
    position: sticky; top: 0; z-index: 25; background: var(--bg-2);
    padding: 0.9rem 0; margin-top: -0.9rem;
    transition: box-shadow 0.25s ease, border-color 0.25s ease;
    border-bottom: 1px solid transparent;
  }
  .topbar.scrolled { box-shadow: 0 8px 20px rgba(0,0,0,0.35); border-bottom-color: var(--border); }
  .menu-btn { display: none; background: transparent; border: 1px solid var(--border); color: var(--ink); border-radius: var(--radius-sm); padding: 0.5rem; cursor: pointer; transition: border-color 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease; }
  .menu-btn:hover { border-color: var(--red); box-shadow: 0 4px 12px rgba(0,0,0,0.3), 0 0 14px rgba(232,41,27,0.25); transform: translateY(-2px); }
  .search-box { flex: 1; min-width: 220px; max-width: 380px; display: flex; align-items: center; gap: 0.6rem; background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: 999px; padding: 0.55rem 1rem; transition: border-color 0.2s ease, box-shadow 0.2s ease; }
  .search-box:focus-within { border-color: var(--red); box-shadow: 0 0 18px rgba(232,41,27,0.3); }
  .search-box svg { flex-shrink: 0; color: var(--muted-2); }
  #search-input { background: none; border: none; outline: none; color: var(--ink); font-family: inherit; font-size: 0.85rem; width: 100%; }
  #search-input::placeholder { color: var(--muted-2); }
  .top-links { display: flex; gap: 1.3rem; font-size: 0.85rem; margin-left: auto; }
  .top-links a { text-decoration: none; color: var(--muted); transition: color 0.2s ease; }
  .top-links a:hover, .top-links a:focus-visible { color: var(--gold); }
  .btn-ghost { background: transparent; border: 1px solid var(--border); color: var(--ink); font-size: 0.82rem; font-family: inherit; padding: 0.5rem 1.05rem; border-radius: var(--radius-sm); cursor: pointer; text-decoration: none; transition: border-color 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease; }
  .btn-ghost:hover { border-color: var(--red); box-shadow: 0 6px 16px rgba(0,0,0,0.3), 0 0 16px rgba(232,41,27,0.25); transform: translateY(-2px); }
  .btn-primary { background: var(--red); color: #1A0906; border: none; font-weight: 700; font-size: 0.9rem; padding: 0.85rem 1.6rem; border-radius: var(--radius-sm); cursor: pointer; font-family: inherit; text-decoration: none; display: inline-flex; align-items: center; justify-content: center; gap: 0.5rem; transition: background 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease; }
  .btn-primary:hover { background: #F5321F; box-shadow: 0 8px 20px rgba(232,41,27,0.4), 0 0 20px rgba(232,41,27,0.35); transform: translateY(-2px); }
  .btn-primary:focus-visible, .btn-ghost:focus-visible, a:focus-visible, .sb-link:focus-visible { outline: 2px solid var(--amber); outline-offset: 2px; }

  /* ---------- Breadcrumb ---------- */
  .pg-breadcrumb { font-size: 0.82rem; color: var(--muted-2); margin-bottom: 1.2rem; }
  .pg-breadcrumb a { color: var(--muted-2); text-decoration: none; } .pg-breadcrumb a:hover { color: var(--gold); }
  .pg-breadcrumb .sep { margin: 0 0.4rem; }
  .pg-breadcrumb .current { color: var(--ink); }

  /* ---------- Course header ---------- */
  .course-hero { display: grid; grid-template-columns: 1fr 320px; gap: 1.8rem; margin-bottom: 2.6rem; align-items: start; }
  .ch-icon { width: 52px; height: 52px; border-radius: 14px; background: color-mix(in srgb, <?= htmlspecialchars($course['stage_color']) ?> 18%, transparent); color: <?= htmlspecialchars($course['stage_color']) ?>; display: flex; align-items: center; justify-content: center; font-size: 1.4rem; margin-bottom: 1rem; }
  .ch-stage-pill { display: inline-flex; align-items: center; gap: 0.4rem; font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: <?= htmlspecialchars($course['stage_color']) ?>; margin-bottom: 0.7rem; }
  .course-hero h1 { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 2rem; color: var(--ink-white); margin-bottom: 0.9rem; line-height: 1.15; }
  .course-hero .desc { color: var(--muted-2); font-size: 0.95rem; line-height: 1.7; max-width: 640px; margin-bottom: 1.3rem; }
  .meta-pills { display: flex; flex-wrap: wrap; gap: 0.6rem; }
  .meta-pill { display: inline-flex; align-items: center; gap: 0.4rem; font-size: 0.8rem; color: var(--ink); background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: 999px; padding: 0.4rem 0.85rem; }
  .meta-pill i { color: var(--amber); font-size: 0.78rem; }

  .progress-card { background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.4rem; text-align: center; }
  .progress-ring-wrap { position: relative; width: 108px; height: 108px; margin: 0 auto 1rem; }
  .progress-ring-wrap svg { transform: rotate(-90deg); }
  .progress-ring-pct { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-family: 'Space Mono', monospace; font-weight: 700; font-size: 1.3rem; color: var(--ink-white); }
  .progress-card .status-label { font-size: 0.8rem; color: var(--muted-2); margin-bottom: 1.1rem; }
  .progress-card .status-label strong { color: var(--ink); }
  .progress-card .btn-primary { width: 100%; }
  .progress-card .completion-badge { display: flex; align-items: center; justify-content: center; gap: 0.5rem; color: var(--teal); font-weight: 700; font-size: 0.85rem; margin-bottom: 1rem; }

  @media (max-width: 900px) { .course-hero { grid-template-columns: 1fr; } }

  /* ---------- What You'll Learn / Skills ---------- */
  section.block { margin-bottom: 2.6rem; }
  section.block h2 { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.3rem; color: var(--ink-white); margin-bottom: 1.1rem; }
  .learn-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.7rem 1.5rem; }
  .learn-item { display: flex; align-items: flex-start; gap: 0.6rem; font-size: 0.88rem; color: var(--ink); line-height: 1.5; }
  .learn-item i { color: var(--teal); margin-top: 0.2rem; flex-shrink: 0; }
  .tag-row { display: flex; flex-wrap: wrap; gap: 0.55rem; }
  .tag-chip { font-size: 0.8rem; color: var(--ink); background: rgba(255,255,255,0.04); border: 1px solid var(--border); border-radius: 999px; padding: 0.4rem 0.9rem; }
  @media (max-width: 700px) { .learn-grid { grid-template-columns: 1fr; } }

  /* ---------- Curriculum ---------- */
  .curr-summary { font-size: 0.85rem; color: var(--muted-2); margin-bottom: 1.3rem; }
  .curr-module { background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); margin-bottom: 0.8rem; overflow: hidden; }
  .curr-module-head { width: 100%; display: flex; align-items: center; gap: 1rem; padding: 1.1rem 1.3rem; background: none; border: none; cursor: pointer; text-align: left; font-family: inherit; color: inherit; }
  .curr-module-num { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 0.85rem; color: <?= htmlspecialchars($course['stage_color']) ?>; flex-shrink: 0; }
  .curr-module-head h3 { font-size: 0.98rem; font-weight: 600; color: var(--ink-white); flex: 1; }
  .curr-module-progress { font-size: 0.76rem; color: var(--muted-2); font-family: 'Space Mono', monospace; }
  .curr-chevron { color: var(--muted-2); transition: transform 0.25s ease; }
  .curr-module.is-open .curr-chevron { transform: rotate(180deg); }
  .curr-module-body { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 0.25s ease; }
  .curr-module.is-open .curr-module-body { grid-template-rows: 1fr; }
  .curr-module-inner { overflow: hidden; }
  .curr-lesson { display: flex; align-items: center; gap: 0.9rem; padding: 0.8rem 1.3rem 0.8rem 2.5rem; border-top: 1px solid var(--border); text-decoration: none; color: var(--muted); transition: background 0.2s ease; }
  .curr-lesson:hover { background: rgba(255,255,255,0.02); color: var(--ink); }
  .curr-lesson .cl-icon { width: 16px; text-align: center; flex-shrink: 0; }
  .curr-lesson.is-done .cl-icon { color: var(--teal); }
  .curr-lesson.is-locked { color: var(--muted-2); cursor: not-allowed; pointer-events: none; }
  .curr-lesson .cl-title { flex: 1; font-size: 0.86rem; }
  .curr-lesson .cl-type { font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted-2); }
  .curr-lesson .cl-duration { font-size: 0.76rem; color: var(--muted-2); font-family: 'Space Mono', monospace; }

  .coming-soon-panel { text-align: center; padding: 3rem 2rem; background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); }
  .coming-soon-panel i { font-size: 1.8rem; color: var(--amber); margin-bottom: 1rem; }
  .coming-soon-panel h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.15rem; color: var(--ink-white); margin-bottom: 0.5rem; }
  .coming-soon-panel p { color: var(--muted-2); font-size: 0.88rem; }

  /* ---------- Completion banner ---------- */
  .completion-banner { text-align: center; padding: 2.6rem 2rem; background: linear-gradient(135deg, rgba(47,191,159,0.08), rgba(255,255,255,0.02)); border: 1px solid rgba(47,191,159,0.3); border-radius: var(--radius); margin-bottom: 2.6rem; }
  .completion-banner i { font-size: 2rem; color: var(--teal); margin-bottom: 1rem; }
  .completion-banner h2 { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.5rem; color: var(--ink-white); margin-bottom: 0.6rem; }
  .completion-banner p { color: var(--muted-2); font-size: 0.92rem; margin-bottom: 1.5rem; }
  .completion-actions { display: flex; gap: 0.7rem; justify-content: center; flex-wrap: wrap; }

  /* ---------- Footer (shared) ---------- */
  section.contact-block { margin-top: 3.5rem; }
  footer.site-footer { border-top: 1px solid var(--border); margin-top: 3.5rem; padding-top: 2.5rem; }
  .footer-grid { display: grid; grid-template-columns: 1.6fr repeat(3, 1fr); gap: 2rem; margin-bottom: 2rem; }
  .foot-logo { display: flex; align-items: center; gap: 8px; margin-bottom: 0.9rem; }
  .footer-brand-col p { color: var(--muted-2); font-size: 0.85rem; line-height: 1.6; max-width: 260px; margin-bottom: 1.1rem; }
  .footer-socials { display: flex; gap: 0.6rem; }
  .footer-socials a { width: 34px; height: 34px; border-radius: 50%; background: rgba(255,255,255,0.04); border: 1px solid var(--border); color: var(--muted); display: flex; align-items: center; justify-content: center; text-decoration: none; transition: color 0.5s ease, border-color 0.5s ease; }
  .footer-socials a:hover { color: var(--gold); border-color: var(--gold); }
  .footer-col h4 { font-size: 0.82rem; color: var(--ink-white); margin-bottom: 0.9rem; }
  .footer-col a { display: block; font-size: 0.85rem; color: var(--muted-2); text-decoration: none; margin-bottom: 0.6rem; transition: color 0.5s ease, transform 0.5s ease; }
  .footer-col a:hover { color: var(--gold); transform: translateX(4px); }
  .footer-bottom { border-top: 1px solid var(--border); padding: 1.3rem 0; text-align: center; font-size: 0.78rem; color: var(--muted-2); }
  @media (max-width: 760px) { .footer-grid { grid-template-columns: 1fr 1fr; } .footer-brand-col { grid-column: 1 / -1; } }
  @media (max-width: 700px) { .footer-grid { grid-template-columns: 1fr; } }
  @media (max-width: 980px) { .main-shell { margin-left: 0; } aside.sidebar { transform: translateX(-100%); } aside.sidebar.open { transform: translateX(0); } .sb-close { display: block; } .sb-overlay.open { display: block; } .menu-btn { display: inline-flex; align-items: center; justify-content: center; } }
  @media (max-width: 700px) { .top-links { display: none; } }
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
      <a href="index.php" class="sb-link active"><i class="fa-solid fa-house ic"></i>Home</a>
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
    <form class="search-box" id="search-form" role="search" onsubmit="window.location.href='courses.php?q=' + encodeURIComponent(document.getElementById('search-input').value); return false;">
      <svg width="16" height="16" viewBox="0 0 20 20" fill="none"><circle cx="9" cy="9" r="6" stroke="currentColor" stroke-width="1.4"/><path d="M17 17l-4-4" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>
      <input type="text" id="search-input" placeholder="Search courses, topics, projects…" autocomplete="off">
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

  <div class="pg-breadcrumb">
    <a href="courses.php">Courses</a> <span class="sep">→</span>
    <a href="courses.php"><?= htmlspecialchars($course['stage']) ?></a> <span class="sep">→</span>
    <span class="current"><?= htmlspecialchars($course['title']) ?></span>
  </div>

  <?php if ($isCompleted): ?>
  <div class="completion-banner">
    <i class="fa-solid fa-circle-check"></i>
    <h2>Course Completed</h2>
    <p>You've successfully completed <?= htmlspecialchars($course['title']) ?>.</p>
    <div class="completion-actions">
      <a href="lesson.php?course=<?= urlencode($course_id) ?>&id=<?= urlencode($flatItems[0]['id']) ?>" class="btn-ghost">Review Course</a>
      <a href="courses.php" class="btn-primary">Continue to Next Course →</a>
    </div>
  </div>
  <?php endif; ?>

  <div class="course-hero">
    <div>
      <div class="ch-icon"><i class="<?= htmlspecialchars($course['icon']) ?>"></i></div>
      <div class="ch-stage-pill"><i class="fa-solid fa-layer-group"></i> <?= htmlspecialchars($course['stage']) ?></div>
      <h1><?= htmlspecialchars($course['title']) ?></h1>
      <p class="desc"><?= htmlspecialchars($course['description']) ?></p>
      <div class="meta-pills">
        <span class="meta-pill"><i class="fa-solid fa-gauge"></i> <?= htmlspecialchars($course['difficulty']) ?></span>
        <?php if ($hasCurriculum): ?>
          <span class="meta-pill"><i class="fa-solid fa-layer-group"></i> <?= $totalModules ?> modules</span>
          <span class="meta-pill"><i class="fa-solid fa-book-open"></i> <?= $totalLessons ?> lessons</span>
        <?php endif; ?>
      </div>
    </div>

    <div class="progress-card">
      <?php if (!$hasCurriculum): ?>
        <div class="progress-ring-wrap">
          <svg width="108" height="108"><circle cx="54" cy="54" r="46" fill="none" stroke="var(--border)" stroke-width="8"/></svg>
          <div class="progress-ring-pct"><i class="fa-solid fa-hourglass-half" style="font-size:1.1rem;color:var(--muted-2);"></i></div>
        </div>
        <p class="status-label">Content coming soon</p>
        <a href="courses.php" class="btn-ghost" style="width:100%;justify-content:center;">Back to Courses</a>
      <?php else: ?>
        <?php if ($isCompleted): ?>
          <div class="completion-badge"><i class="fa-solid fa-circle-check"></i> Completed</div>
        <?php endif; ?>
        <div class="progress-ring-wrap">
          <svg width="108" height="108">
            <circle cx="54" cy="54" r="46" fill="none" stroke="var(--border)" stroke-width="8"/>
            <circle cx="54" cy="54" r="46" fill="none" stroke="<?= $isCompleted ? 'var(--teal)' : 'var(--red)' ?>" stroke-width="8" stroke-linecap="round"
                    stroke-dasharray="<?= round(2 * 3.14159 * 46) ?>" stroke-dashoffset="<?= round(2 * 3.14159 * 46 * (1 - $progressPct / 100)) ?>"/>
          </svg>
          <div class="progress-ring-pct"><?= $progressPct ?>%</div>
        </div>
        <p class="status-label"><strong><?= $completedCount ?>/<?= $totalItems ?></strong> lessons completed</p>
        <a href="<?= htmlspecialchars($ctaTarget) ?>" class="btn-primary"><?= htmlspecialchars($ctaLabel) ?> <i class="fa-solid fa-arrow-right"></i></a>
      <?php endif; ?>
    </div>
  </div>

  <?php if (!empty($course['learn'])): ?>
  <section class="block">
    <h2>What You'll Learn</h2>
    <div class="learn-grid">
      <?php foreach ($course['learn'] as $point): ?>
        <div class="learn-item"><i class="fa-solid fa-check"></i> <?= htmlspecialchars($point) ?></div>
      <?php endforeach; ?>
    </div>
  </section>
  <?php endif; ?>

  <?php if (!empty($course['skills'])): ?>
  <section class="block">
    <h2>Skills You'll Build</h2>
    <div class="tag-row">
      <?php foreach ($course['skills'] as $skill): ?><span class="tag-chip"><?= htmlspecialchars($skill) ?></span><?php endforeach; ?>
    </div>
  </section>
  <?php endif; ?>

  <?php if (!empty($course['tools'])): ?>
  <section class="block">
    <h2>Tools &amp; Technologies</h2>
    <div class="tag-row">
      <?php foreach ($course['tools'] as $tool): ?><span class="tag-chip"><?= htmlspecialchars($tool) ?></span><?php endforeach; ?>
    </div>
  </section>
  <?php endif; ?>

  <section class="block">
    <h2>Course Curriculum</h2>

    <?php if (!$hasCurriculum): ?>
      <div class="coming-soon-panel">
        <i class="fa-solid fa-layer-group"></i>
        <h3>Course content coming soon</h3>
        <p>We're building out the full curriculum for this course. Check back soon.</p>
      </div>
    <?php else: ?>
      <p class="curr-summary"><?= $totalModules ?> modules · <?= $totalLessons ?> lessons</p>

      <?php foreach ($curriculum as $mi => $module):
        $moduleItems = $module['lessons'];
        $moduleDone = count(array_filter($moduleItems, fn($i) => in_array($i['id'], $completedIds, true)));
        $moduleTotal = count($moduleItems);
        $isFirstModule = $mi === 0;
      ?>
      <div class="curr-module <?= $isFirstModule ? 'is-open' : '' ?>">
        <button type="button" class="curr-module-head">
          <span class="curr-module-num"><?= str_pad((string) ($mi + 1), 2, '0', STR_PAD_LEFT) ?></span>
          <h3><?= htmlspecialchars($module['title']) ?></h3>
          <span class="curr-module-progress"><?= $moduleDone ?>/<?= $moduleTotal ?></span>
          <i class="fa-solid fa-chevron-down curr-chevron"></i>
        </button>
        <div class="curr-module-body">
          <div class="curr-module-inner">
            <?php foreach ($moduleItems as $li => $item):
              $isDone = in_array($item['id'], $completedIds, true);
              $isCurrent = $nextItem && $item['id'] === $nextItem['id'];
              // A lesson is reachable if it's done, it's the next incomplete one, or nothing has started yet and it's the very first item.
              $isLocked = !$isDone && !$isCurrent && $completedCount > 0;
              $icon = $item['type'] === 'quiz' ? 'fa-circle-question' : ($isDone ? 'fa-circle-check' : ($isLocked ? 'fa-lock' : 'fa-circle-play'));
            ?>
              <a href="<?= $isLocked ? '#' : ('lesson.php?course=' . urlencode($course_id) . '&id=' . urlencode($item['id'])) ?>"
                 class="curr-lesson <?= $isDone ? 'is-done' : '' ?> <?= $isLocked ? 'is-locked' : '' ?>">
                <i class="fa-solid <?= $icon ?> cl-icon"></i>
                <span class="cl-title"><?= htmlspecialchars($item['title']) ?></span>
                <span class="cl-type"><?= $item['type'] === 'quiz' ? 'Quiz' : 'Lesson' ?></span>
              </a>
            <?php endforeach; ?>
          </div>
        </div>
      </div>
      <?php endforeach; ?>
    <?php endif; ?>
  </section>

</div>

<script>
(function () {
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

  // Set Courses link as active when on course page
  var coursesLink = document.querySelector('a[href="courses.php"]');
  if (coursesLink) {
    var homeLink = document.querySelector('a[href="index.php"]');
    if (homeLink) homeLink.classList.remove('active');
    coursesLink.classList.add('active');
  }
  var overlay = document.getElementById('sb-overlay');
  var menuBtn = document.getElementById('menu-btn');
  var closeBtn = document.getElementById('sb-close');
  function openMenu() { sidebar.classList.add('open'); overlay.classList.add('open'); menuBtn.setAttribute('aria-expanded', 'true'); }
  function closeMenu() { sidebar.classList.remove('open'); overlay.classList.remove('open'); menuBtn.setAttribute('aria-expanded', 'false'); }
  menuBtn.addEventListener('click', openMenu);
  closeBtn.addEventListener('click', closeMenu);
  overlay.addEventListener('click', closeMenu);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeMenu(); });

  // ---- Curriculum module accordion ----
  document.querySelectorAll('.curr-module-head').forEach(function (btn) {
    btn.addEventListener('click', function () {
      btn.closest('.curr-module').classList.toggle('is-open');
    });
  });
})();
</script>

</body>
</html>