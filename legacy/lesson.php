<?php
session_start();

// ─── Require authentication ───────────────────────────────────────────────
require_once __DIR__ . '/config/database.php';
require_once __DIR__ . '/includes/auth.php';
require_authentication();

require_once __DIR__ . '/course-data.php';
require_once __DIR__ . '/quiz-data.php';

$eleve_connecte = true;
$eleve_nom = $_SESSION['eleve_nom'];
$eleve_id  = $_SESSION['eleve_id'] ?? null;

$course_id = isset($_GET['course']) ? preg_replace('/[^a-z0-9\-]/', '', strtolower((string) $_GET['course'])) : '';
$item_id   = isset($_GET['id']) ? preg_replace('/[^a-z0-9\-]/', '', strtolower((string) $_GET['id'])) : '';

$course = $course_id !== '' ? getCourseMeta($course_id) : null;
$curriculum = $course ? getCourseCurriculum($course_id) : [];
$item = ($course && $item_id !== '') ? findItemInCurriculum($curriculum, $item_id) : null;

if (!$course || !$item) {
    header('Location: courses.php');
    exit();
}

$pdo = null; // TODO: require config/db.php once ready.
$state = getUserCourseState($pdo, $eleve_id, $course_id);
$completedIds = $state['completed_items'];
$isDone = in_array($item_id, $completedIds, true);

$flatItems = flattenCurriculum($curriculum);
$currentIndex = null;
foreach ($flatItems as $i => $fi) { if ($fi['id'] === $item_id) { $currentIndex = $i; break; } }
$prevItem = ($currentIndex !== null && $currentIndex > 0) ? $flatItems[$currentIndex - 1] : null;
$nextItem = ($currentIndex !== null && $currentIndex < count($flatItems) - 1) ? $flatItems[$currentIndex + 1] : null;

$isQuiz = $item['type'] === 'quiz';
$content = $isQuiz ? null : getLessonContent($item_id);

$totalItems = count($flatItems);
$lessonNumInModule = $currentIndex !== null ? ($currentIndex + 1) : 1;
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title><?= htmlspecialchars($item['title']) ?> — <?= htmlspecialchars($course['title']) ?> — DELMX</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@500;700;800&family=Inter:wght@400;500;600&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
<style>
  :root {
    --bg-1: #160705; --bg-2: #0D0605; --sidebar-bg: #120807;
    --ink: #F5E9E5; --ink-white: #F4F6FB; --muted: #B08076; --muted-2: #8A6157; --border: #4A2C24;
    --red: #E8291B; --amber: #F2A838; --gold: #F4C542; --purple: #A466E8; --blue: #4C8EF7; --teal: #2FBF9F;
    --radius: 12px; --radius-sm: 8px; --sidebar-w: 214px; --course-nav-w: 320px;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html { scrollbar-width: none; -ms-overflow-style: none; } html::-webkit-scrollbar { display: none; }
  body { font-family: 'Inter', sans-serif; color: var(--ink); background-color: var(--bg-2); min-height: 100vh; overflow-x: hidden; }
  a { color: inherit; }

  /* ---------- Site sidebar (shared) ---------- */
  aside.sidebar { position: fixed; left: 0; top: 0; bottom: 0; width: var(--sidebar-w); background: var(--sidebar-bg); border-right: 1px solid var(--border); padding: 1rem 0.8rem 1.5rem; z-index: 30; overflow-y: auto; overflow-x: hidden; scrollbar-width: none; -ms-overflow-style: none; display: flex; flex-direction: column; transition: transform 0.25s ease; }
  .sb-logo { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 3rem; }
  .sb-close { display: none; background: none; border: none; color: var(--muted); cursor: pointer; padding: 4px; }
  nav.sb-nav { flex: 1; } .sb-group { margin-bottom: 1.5rem; }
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
  .main-shell { position: relative; z-index: 1; margin-left: var(--sidebar-w); margin-right: var(--course-nav-w); padding: 1.2rem 2rem 4rem; }
  .topbar { display: flex; align-items: center; gap: 1rem; margin-bottom: 1.4rem; flex-wrap: wrap; position: sticky; top: 0; z-index: 25; background: var(--bg-2); padding: 0.9rem 0; margin-top: -0.9rem; border-bottom: 1px solid transparent; transition: box-shadow 0.25s ease, border-color 0.25s ease; }
  .topbar.scrolled { box-shadow: 0 8px 20px rgba(0,0,0,0.35); border-bottom-color: var(--border); }
  .menu-btn, .course-nav-btn { display: none; background: transparent; border: 1px solid var(--border); color: var(--ink); border-radius: var(--radius-sm); padding: 0.5rem 0.7rem; cursor: pointer; font-size: 0.82rem; align-items: center; gap: 0.4rem; }
  .btn-ghost { background: transparent; border: 1px solid var(--border); color: var(--ink); font-size: 0.82rem; font-family: inherit; padding: 0.5rem 1.05rem; border-radius: var(--radius-sm); cursor: pointer; text-decoration: none; transition: border-color 0.5s ease, transform 0.5s ease; }
  .btn-ghost:hover { border-color: var(--red); transform: translateY(-2px); }
  .btn-primary { background: var(--red); color: #1A0906; border: none; font-weight: 700; font-size: 0.88rem; padding: 0.8rem 1.4rem; border-radius: var(--radius-sm); cursor: pointer; font-family: inherit; text-decoration: none; display: inline-flex; align-items: center; justify-content: center; gap: 0.5rem; transition: background 0.5s ease, transform 0.5s ease; }
  .btn-primary:hover { background: #F5321F; transform: translateY(-2px); }
  .btn-primary:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }
  a:focus-visible, button:focus-visible { outline: 2px solid var(--amber); outline-offset: 2px; }

  /* ---------- Breadcrumb + lesson header ---------- */
  .lesson-breadcrumb { font-size: 0.8rem; color: var(--muted-2); margin-bottom: 1rem; }
  .lesson-breadcrumb a { color: var(--muted-2); text-decoration: none; } .lesson-breadcrumb a:hover { color: var(--gold); }
  .lesson-breadcrumb .sep { margin: 0 0.35rem; } .lesson-breadcrumb .current { color: var(--ink); }
  .lesson-head { margin-bottom: 2rem; padding-bottom: 1.4rem; border-bottom: 1px solid var(--border); }
  .lesson-head h1 { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.6rem; color: var(--ink-white); margin-bottom: 0.6rem; }
  .lesson-meta { display: flex; align-items: center; gap: 1rem; font-size: 0.82rem; color: var(--muted-2); flex-wrap: wrap; }
  .lesson-meta span { display: inline-flex; align-items: center; gap: 0.4rem; }
  .lesson-meta i { color: var(--amber); }
  .lesson-done-badge { color: var(--teal) !important; } .lesson-done-badge i { color: var(--teal) !important; }

  /* ---------- Content blocks ---------- */
  .lesson-body { max-width: 720px; }
  .lb-paragraph { font-size: 0.96rem; line-height: 1.8; color: var(--ink); margin-bottom: 1.3rem; }
  .lb-heading { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.2rem; color: var(--ink-white); margin: 2rem 0 1rem; }
  .lb-list { margin: 0 0 1.3rem 1.2rem; }
  .lb-list li { font-size: 0.94rem; line-height: 1.8; color: var(--ink); margin-bottom: 0.4rem; }
  .lb-callout { display: flex; gap: 0.75rem; padding: 1rem 1.2rem; border-radius: var(--radius-sm); margin-bottom: 1.4rem; font-size: 0.88rem; line-height: 1.6; }
  .lb-callout i { flex-shrink: 0; margin-top: 0.15rem; }
  .lb-callout.tip { background: rgba(47,191,159,0.08); border: 1px solid rgba(47,191,159,0.3); color: var(--ink); }
  .lb-callout.tip i { color: var(--teal); }
  .lb-callout.warning { background: rgba(242,168,56,0.08); border: 1px solid rgba(242,168,56,0.3); color: var(--ink); }
  .lb-callout.warning i { color: var(--amber); }
  .lb-code { position: relative; background: #120807; border: 1px solid var(--border); border-radius: var(--radius-sm); margin-bottom: 1.4rem; overflow: hidden; }
  .lb-code-head { display: flex; align-items: center; justify-content: space-between; padding: 0.6rem 1rem; border-bottom: 1px solid var(--border); }
  .lb-code-lang { font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted-2); font-family: 'Space Mono', monospace; }
  .lb-copy-btn { background: none; border: 1px solid var(--border); color: var(--muted); font-size: 0.72rem; padding: 0.3rem 0.6rem; border-radius: 6px; cursor: pointer; display: inline-flex; align-items: center; gap: 0.35rem; font-family: inherit; }
  .lb-copy-btn:hover { color: var(--gold); border-color: var(--gold); }
  .lb-code pre { padding: 1rem 1.2rem; overflow-x: auto; font-family: 'Space Mono', monospace; font-size: 0.84rem; line-height: 1.7; color: var(--ink); }
  .lb-table { width: 100%; border-collapse: collapse; margin-bottom: 1.4rem; font-size: 0.88rem; }
  .lb-table th, .lb-table td { text-align: left; padding: 0.65rem 0.9rem; border-bottom: 1px solid var(--border); }
  .lb-table th { color: var(--amber); font-weight: 600; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.04em; }
  .lb-table td { color: var(--ink); }

  .lb-exercise { background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.4rem; margin-bottom: 1.6rem; }
  .lb-exercise-eyebrow { font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--purple); font-weight: 700; margin-bottom: 0.4rem; }
  .lb-exercise h4 { font-family: 'Syne', sans-serif; font-size: 1.02rem; color: var(--ink-white); margin-bottom: 0.6rem; }
  .lb-exercise-desc { font-size: 0.88rem; color: var(--muted-2); margin-bottom: 0.9rem; line-height: 1.6; }
  .lb-exercise-instr { font-size: 0.88rem; color: var(--ink); background: rgba(255,255,255,0.03); border-left: 3px solid var(--purple); padding: 0.7rem 1rem; margin-bottom: 1rem; border-radius: 0 6px 6px 0; }
  .lb-exercise textarea { width: 100%; min-height: 100px; background: #120807; border: 1px solid var(--border); border-radius: var(--radius-sm); color: var(--ink); font-family: 'Space Mono', monospace; font-size: 0.85rem; padding: 0.8rem; resize: vertical; margin-bottom: 0.8rem; }
  .lb-exercise textarea:focus { outline: none; border-color: var(--purple); }
  .lb-exercise-actions { display: flex; gap: 0.6rem; flex-wrap: wrap; margin-bottom: 0.8rem; }
  .lb-exercise-actions .btn-primary { padding: 0.6rem 1.1rem; font-size: 0.83rem; }
  .lb-exercise-feedback { display: none; align-items: center; gap: 0.55rem; font-size: 0.85rem; font-weight: 600; padding: 0.7rem 1rem; border-radius: var(--radius-sm); margin-bottom: 0.6rem; }
  .lb-exercise-feedback.visible { display: flex; }
  .lb-exercise-feedback.is-correct { background: rgba(47,191,159,0.1); border: 1px solid rgba(47,191,159,0.35); color: var(--teal); }
  .lb-exercise-feedback.is-incorrect { background: rgba(242,168,56,0.08); border: 1px solid rgba(242,168,56,0.3); color: var(--amber); }
  .lb-exercise-hint, .lb-exercise-solution { font-size: 0.85rem; color: var(--ink); background: rgba(244,197,66,0.06); border: 1px solid rgba(244,197,66,0.25); border-radius: var(--radius-sm); padding: 0.8rem 1rem; margin-top: 0.6rem; display: none; }
  .lb-exercise-hint.visible, .lb-exercise-solution.visible { display: block; }
  .lb-exercise-solution pre { margin-top: 0.5rem; font-family: 'Space Mono', monospace; font-size: 0.82rem; color: var(--gold); }

  .lb-summary { background: rgba(232,41,27,0.05); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.3rem 1.5rem; margin: 2rem 0 1rem; }
  .lb-summary h4 { font-family: 'Syne', sans-serif; font-size: 1rem; color: var(--ink-white); margin-bottom: 0.8rem; display: flex; align-items: center; gap: 0.5rem; }
  .lb-summary h4 i { color: var(--gold); }
  .lb-summary ul { margin-left: 1.2rem; }
  .lb-summary li { font-size: 0.88rem; color: var(--ink); line-height: 1.7; }

  .coming-soon-panel { text-align: center; padding: 3.5rem 2rem; background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); }
  .coming-soon-panel i { font-size: 1.8rem; color: var(--amber); margin-bottom: 1rem; }
  .coming-soon-panel h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.15rem; color: var(--ink-white); margin-bottom: 0.5rem; }
  .coming-soon-panel p { color: var(--muted-2); font-size: 0.88rem; }

  .quiz-launch-panel { position: relative; overflow: hidden; text-align: center; padding: 3.2rem 2.4rem; background: linear-gradient(135deg, rgba(244,197,66,0.08), rgba(255,255,255,0.02)); border: 1px solid rgba(244,197,66,0.3); border-radius: var(--radius); }
  .quiz-launch-panel::after { content: ""; position: absolute; top: -35%; left: 50%; transform: translateX(-50%); width: 280px; height: 280px; background: radial-gradient(circle, rgba(244,197,66,0.16), transparent 70%); pointer-events: none; }
  .quiz-launch-icon { position: relative; z-index: 1; width: 56px; height: 56px; margin: 0 auto 1.3rem; border-radius: 16px; background: linear-gradient(145deg, #FFE08A, var(--gold)); color: #3A2A00; display: flex; align-items: center; justify-content: center; font-size: 1.4rem; box-shadow: 0 8px 20px rgba(244,197,66,0.35); }
  .quiz-launch-panel h3 { position: relative; z-index: 1; font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.2rem; color: var(--ink-white); margin-bottom: 0.6rem; }
  .quiz-launch-panel p { position: relative; z-index: 1; color: var(--muted-2); font-size: 0.9rem; line-height: 1.6; max-width: 380px; margin: 0 auto 1.6rem; }
  .quiz-launch-panel .btn-primary { position: relative; z-index: 1; background: var(--gold); color: #3A2A00; }
  .quiz-launch-panel .btn-primary:hover { background: #FFDD6E; }
  .quiz-launch-panel .btn-primary i { color: inherit; margin: 0; font-size: inherit; }

  /* ---------- Bottom nav / complete ---------- */
  .lesson-actions { display: flex; align-items: center; justify-content: space-between; gap: 1rem; margin-top: 2.5rem; padding-top: 1.6rem; border-top: 1px solid var(--border); flex-wrap: wrap; }
  .lesson-nav-btn { display: inline-flex; align-items: center; gap: 0.5rem; font-size: 0.85rem; color: var(--muted); text-decoration: none; padding: 0.6rem 1rem; border: 1px solid var(--border); border-radius: var(--radius-sm); transition: color 0.5s ease, border-color 0.5s ease; }
  .lesson-nav-btn:hover { color: var(--gold); border-color: var(--gold); }
  .lesson-nav-btn.disabled { opacity: 0.4; pointer-events: none; }
  #mark-complete-btn.is-done { background: var(--teal); color: #072620; }
  #mark-complete-btn.is-done:hover { background: #38D6AC; }

  /* ---------- Course nav sidebar (right) ---------- */
  .course-nav-sidebar { position: fixed; top: 0; right: 0; bottom: 0; width: var(--course-nav-w); background: var(--sidebar-bg); border-left: 1px solid var(--border); padding: 1.4rem 1.2rem; overflow-y: auto; z-index: 28; transition: transform 0.25s ease; scrollbar-width: none; -ms-overflow-style: none; }
  .course-nav-sidebar::-webkit-scrollbar { display: none; }
  .cns-course-title { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.02rem; color: var(--ink-white); margin-bottom: 0.6rem; }
  .cns-progress-bar { height: 6px; border-radius: 999px; background: var(--border); overflow: hidden; margin-bottom: 0.45rem; }
  .cns-progress-fill { height: 100%; background: var(--red); border-radius: 999px; }
  .cns-progress-label { font-size: 0.78rem; color: var(--muted-2); margin-bottom: 1.5rem; }
  .cn-module { background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius-sm); margin-bottom: 0.7rem; overflow: hidden; }
  .cn-module-head { width: 100%; display: flex; align-items: center; gap: 0.7rem; padding: 0.85rem 0.9rem; background: none; border: none; cursor: pointer; text-align: left; font-family: inherit; color: inherit; }
  .cn-module-num { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 0.8rem; color: var(--red); flex-shrink: 0; }
  .cn-module-title { flex: 1; font-size: 0.88rem; font-weight: 600; color: var(--ink-white); line-height: 1.3; }
  .cn-module-count { font-size: 0.72rem; color: var(--muted-2); font-family: 'Space Mono', monospace; }
  .cn-chevron { color: var(--muted-2); font-size: 0.74rem; transition: transform 0.25s ease; }
  .cn-module.is-open .cn-chevron { transform: rotate(180deg); }
  .cn-module-body { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 0.25s ease; }
  .cn-module.is-open .cn-module-body { grid-template-rows: 1fr; }
  .cn-module-body > div { overflow: hidden; }
  .cn-item { display: flex; align-items: center; gap: 0.6rem; padding: 0.65rem 0.9rem 0.65rem 1.7rem; border-top: 1px solid var(--border); text-decoration: none; color: var(--muted); font-size: 0.84rem; transition: background 0.2s ease; }
  .cn-item:hover { background: rgba(255,255,255,0.03); color: var(--ink); }
  .cn-item.is-done .cn-item-icon { color: var(--teal); }
  .cn-item.is-current { background: rgba(232,41,27,0.12); color: var(--red); font-weight: 600; }
  .cn-item-icon { width: 15px; text-align: center; flex-shrink: 0; font-size: 0.8rem; }
  .cn-item-title { flex: 1; line-height: 1.4; }

  @media (max-width: 1180px) {
    .main-shell { margin-right: 0; }
    .course-nav-sidebar { transform: translateX(100%); }
    .course-nav-sidebar.open { transform: translateX(0); }
    .course-nav-btn { display: inline-flex; }
    .cns-overlay.open { display: block; }
  }
  .cns-overlay { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.55); z-index: 27; }
  @media (max-width: 980px) {
    .main-shell { margin-left: 0; }
    aside.sidebar { transform: translateX(-100%); } aside.sidebar.open { transform: translateX(0); }
    .sb-close { display: block; } .sb-overlay.open { display: block; }
    .menu-btn { display: inline-flex; }
  }
  @media (max-width: 700px) {
    .lesson-actions { flex-direction: column; align-items: stretch; }
    .lesson-nav-btn { justify-content: center; }
  }
</style>
</head>
<body>

<div class="sb-overlay" id="sb-overlay"></div>
<div class="cns-overlay" id="cns-overlay"></div>

<aside class="sidebar" id="sidebar">
  <div class="sb-logo">
    <a href="index.php" aria-label="DELMX home">
      <span style="display:inline-flex;align-items:center;gap:10px;"><img src="assets/delmx-logo.png" alt="DELMX logo" width="28" height="28" style="display:block;"><span style="font-family:'Syne', sans-serif;font-weight:800;font-size:1.15rem;letter-spacing:0.5px;"><span style="color:#F4F6FB;">DEL</span><span style="color:transparent;-webkit-text-stroke:1px #F4F6FB;">M</span><span style="color:transparent;-webkit-text-stroke:1px #E8291B;">X</span></span></span>
    </a>
    <button class="sb-close" id="sb-close" aria-label="Close menu">
      <svg width="18" height="18" viewBox="0 0 20 20" fill="none"><path d="M5 5l10 10M15 5L5 15" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
    </button>
  </div>
  <nav class="sb-nav">
    <div class="sb-group"><a href="index.php" class="sb-link"><i class="fa-solid fa-house ic"></i>Home</a></div>
    <div class="sb-group">
      <div class="sb-label">Learn</div>
      <a href="path.php" class="sb-link"><i class="fa-solid fa-route ic"></i>Path</a>
      <a href="courses.php" class="sb-link active"><i class="fa-solid fa-book-open ic"></i>Courses</a>
      <a href="quizzes.php" class="sb-link"><i class="fa-solid fa-circle-check ic"></i>Quizzes</a>
      <a href="assessments.php" class="sb-link"><i class="fa-solid fa-medal ic"></i>Assessments</a>
    </div>
    <div class="sb-group">
      <div class="sb-label">Progress</div>
      <a href="profile.php#dashboard" class="sb-link"><i class="fa-solid fa-chart-column ic"></i>Dashboard</a>
      <a href="my-learning.php" class="sb-link"><i class="fa-solid fa-graduation-cap ic"></i>My Learning</a>
      <a href="certificates.php" class="sb-link"><i class="fa-solid fa-award ic"></i>Certificates</a>
      <a href="profile.php#achievements" class="sb-link"><i class="fa-solid fa-medal ic"></i>Achievements</a>
    </div>
    <div class="sb-group">
      <div class="sb-label">Community</div>
      <a href="overview.php" class="sb-link"><i class="fa-solid fa-users ic"></i>Overview</a>
      <a href="challenges.php" class="sb-link"><i class="fa-solid fa-bullseye ic"></i>Challenges</a>
      <a href="leaderboard.php" class="sb-link"><i class="fa-solid fa-ranking-star ic"></i>Leaderboard</a>
      <a href="events.php" class="sb-link"><i class="fa-solid fa-calendar-days ic"></i>Events</a>
    </div>
  </nav>
</aside>

<div class="main-shell">
  <div class="topbar">
    <button class="menu-btn" id="menu-btn" aria-label="Open menu" aria-expanded="false" aria-controls="sidebar">
      <svg width="18" height="18" viewBox="0 0 20 20" fill="none"><path d="M3 5h14M3 10h14M3 15h14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
    </button>
    <a href="course.php?id=<?= urlencode($course_id) ?>" class="btn-ghost"><i class="fa-solid fa-arrow-left"></i> Course Overview</a>
    <button class="course-nav-btn" id="cns-btn" aria-label="Open course navigation"><i class="fa-solid fa-list"></i> Curriculum</button>
    <?php if ($eleve_connecte): ?>
    <?php endif; ?>
  </div>

  <div class="lesson-breadcrumb">
    <a href="courses.php">Courses</a> <span class="sep">→</span>
    <a href="course.php?id=<?= urlencode($course_id) ?>"><?= htmlspecialchars($course['title']) ?></a> <span class="sep">→</span>
    <?php if ($currentIndex !== null): ?><span><?= htmlspecialchars($flatItems[$currentIndex]['module_title']) ?></span> <span class="sep">→</span><?php endif; ?>
    <span class="current"><?= htmlspecialchars($item['title']) ?></span>
  </div>

  <div class="lesson-head">
    <h1><?= htmlspecialchars($item['title']) ?></h1>
    <div class="lesson-meta">
      <span><i class="fa-solid fa-book-open"></i> <?= htmlspecialchars($course['title']) ?></span>
      <?php if ($currentIndex !== null): ?><span><i class="fa-solid fa-list-ol"></i> Item <?= $currentIndex + 1 ?> of <?= $totalItems ?></span><?php endif; ?>
      <?php if ($isDone): ?><span class="lesson-done-badge"><i class="fa-solid fa-circle-check"></i> Completed</span><?php endif; ?>
    </div>
  </div>

  <div class="lesson-body">
    <?php if ($isQuiz): ?>
      <?php $quiz_preview = getQuizContent($item_id); ?>
      <div class="quiz-launch-panel">
        <div class="quiz-launch-icon"><i class="fa-solid fa-circle-question"></i></div>
        <h3><?= htmlspecialchars($quiz_preview['title'] ?? $item['title']) ?></h3>
        <p><?= $quiz_preview ? count($quiz_preview['questions']) . ' questions.' : "This module's quiz uses DELMX's quiz system." ?></p>
        <a href="<?= $quiz_preview ? 'quiz.php?id=' . urlencode($item_id) : 'quizzes.php' ?>" class="btn-primary">Start Quiz <i class="fa-solid fa-arrow-right"></i></a>
      </div>
    <?php elseif ($content === null): ?>
      <div class="coming-soon-panel">
        <i class="fa-solid fa-pen-to-square"></i>
        <h3>Lesson content coming soon</h3>
        <p>We're still writing this one. The rest of the course is ready to explore in the meantime.</p>
      </div>
    <?php else: ?>
      <?php foreach ($content as $block): ?>
        <?php switch ($block['type']):
          case 'paragraph': ?>
            <p class="lb-paragraph"><?= htmlspecialchars($block['text']) ?></p>
          <?php break; case 'heading': ?>
            <h2 class="lb-heading"><?= htmlspecialchars($block['text']) ?></h2>
          <?php break; case 'list': ?>
            <ul class="lb-list"><?php foreach ($block['items'] as $li): ?><li><?= htmlspecialchars($li) ?></li><?php endforeach; ?></ul>
          <?php break; case 'tip': ?>
            <div class="lb-callout tip"><i class="fa-solid fa-lightbulb"></i><div><?= htmlspecialchars($block['text']) ?></div></div>
          <?php break; case 'warning': ?>
            <div class="lb-callout warning"><i class="fa-solid fa-triangle-exclamation"></i><div><?= htmlspecialchars($block['text']) ?></div></div>
          <?php break; case 'code': ?>
            <div class="lb-code">
              <div class="lb-code-head">
                <span class="lb-code-lang"><?= htmlspecialchars($block['lang']) ?></span>
                <button type="button" class="lb-copy-btn" data-copy="<?= htmlspecialchars($block['code']) ?>"><i class="fa-regular fa-copy"></i> Copy</button>
              </div>
              <pre><?= htmlspecialchars($block['code']) ?></pre>
            </div>
          <?php break; case 'table': ?>
            <table class="lb-table">
              <thead><tr><?php foreach ($block['headers'] as $h): ?><th><?= htmlspecialchars($h) ?></th><?php endforeach; ?></tr></thead>
              <tbody><?php foreach ($block['rows'] as $row): ?><tr><?php foreach ($row as $cell): ?><td><?= htmlspecialchars($cell) ?></td><?php endforeach; ?></tr><?php endforeach; ?></tbody>
            </table>
          <?php break; case 'exercise': ?>
            <div class="lb-exercise" data-exercise-id="<?= htmlspecialchars($block['id']) ?>" data-solution="<?= htmlspecialchars($block['solution']) ?>">
              <div class="lb-exercise-eyebrow">Exercise</div>
              <h4><?= htmlspecialchars($block['title']) ?></h4>
              <p class="lb-exercise-desc"><?= htmlspecialchars($block['description']) ?></p>
              <div class="lb-exercise-instr"><?= htmlspecialchars($block['instructions']) ?></div>
              <textarea spellcheck="false" placeholder="Write your code here…"><?= htmlspecialchars($block['starter_code']) ?></textarea>
              <div class="lb-exercise-actions">
                <button type="button" class="btn-primary lb-run-btn"><i class="fa-solid fa-play"></i> Run Code</button>
                <button type="button" class="btn-ghost lb-hint-btn"><i class="fa-solid fa-lightbulb"></i> Hint</button>
                <button type="button" class="btn-ghost lb-solution-btn"><i class="fa-solid fa-eye"></i> Reveal Solution</button>
              </div>
              <div class="lb-exercise-feedback"></div>
              <div class="lb-exercise-hint"><?= htmlspecialchars($block['hint']) ?></div>
              <div class="lb-exercise-solution"><strong>Solution:</strong><pre><?= htmlspecialchars($block['solution']) ?></pre></div>
            </div>
          <?php break; case 'summary': ?>
            <div class="lb-summary">
              <h4><i class="fa-solid fa-star"></i> Key Takeaways</h4>
              <ul><?php foreach ($block['items'] as $li): ?><li><?= htmlspecialchars($li) ?></li><?php endforeach; ?></ul>
            </div>
          <?php break; endswitch; ?>
      <?php endforeach; ?>
    <?php endif; ?>

    <div class="lesson-actions">
      <?php if ($prevItem): ?>
        <a href="lesson.php?course=<?= urlencode($course_id) ?>&id=<?= urlencode($prevItem['id']) ?>" class="lesson-nav-btn"><i class="fa-solid fa-arrow-left"></i> <?= htmlspecialchars($prevItem['title']) ?></a>
      <?php else: ?>
        <span class="lesson-nav-btn disabled"><i class="fa-solid fa-arrow-left"></i> Previous</span>
      <?php endif; ?>

      <?php if (!$isQuiz): ?>
        <button type="button" id="mark-complete-btn" class="btn-primary <?= $isDone ? 'is-done' : '' ?>" data-item-id="<?= htmlspecialchars($item_id) ?>">
          <i class="fa-solid <?= $isDone ? 'fa-circle-check' : 'fa-check' ?>"></i> <?= $isDone ? 'Completed' : 'Mark as Complete' ?>
        </button>
      <?php endif; ?>

      <?php if ($nextItem): ?>
        <a href="lesson.php?course=<?= urlencode($course_id) ?>&id=<?= urlencode($nextItem['id']) ?>" class="lesson-nav-btn"><?= htmlspecialchars($nextItem['title']) ?> <i class="fa-solid fa-arrow-right"></i></a>
      <?php else: ?>
        <a href="course.php?id=<?= urlencode($course_id) ?>" class="lesson-nav-btn"><i class="fa-solid fa-flag-checkered"></i> Finish Course</a>
      <?php endif; ?>
    </div>
  </div>
</div>

<aside class="course-nav-sidebar" id="course-nav-sidebar">
  <div class="cns-course-title"><?= htmlspecialchars($course['title']) ?></div>
  <?php $pct = $totalItems > 0 ? (int) round(count($completedIds) / $totalItems * 100) : 0; ?>
  <div class="cns-progress-bar"><div class="cns-progress-fill" style="width:<?= $pct ?>%"></div></div>
  <div class="cns-progress-label"><?= count($completedIds) ?>/<?= $totalItems ?> completed</div>
  <?php renderCourseNavList($curriculum, $completedIds, $item_id, $course_id); ?>
</aside>

<script>
(function () {
  var topbar = document.querySelector('.topbar');
  if (topbar) {
    window.addEventListener('scroll', function () { topbar.classList.toggle('scrolled', window.scrollY > 8); }, { passive: true });
  }

  var sidebar = document.getElementById('sidebar');
  var overlay = document.getElementById('sb-overlay');
  var menuBtn = document.getElementById('menu-btn');
  var closeBtn = document.getElementById('sb-close');
  function openMenu() { sidebar.classList.add('open'); overlay.classList.add('open'); menuBtn.setAttribute('aria-expanded', 'true'); }
  function closeMenu() { sidebar.classList.remove('open'); overlay.classList.remove('open'); menuBtn.setAttribute('aria-expanded', 'false'); }
  menuBtn.addEventListener('click', openMenu);
  closeBtn.addEventListener('click', closeMenu);
  overlay.addEventListener('click', closeMenu);

  // ---- Keep the left sidebar's scroll position across page loads ----
  var savedSidebarScroll = sessionStorage.getItem('sidebarScrollTop');
  if (savedSidebarScroll !== null) { sidebar.scrollTop = parseInt(savedSidebarScroll, 10); }
  sidebar.addEventListener('scroll', function () {
    sessionStorage.setItem('sidebarScrollTop', sidebar.scrollTop);
  });

  // ---- Course nav drawer (mobile) ----
  var cns = document.getElementById('course-nav-sidebar');
  var cnsOverlay = document.getElementById('cns-overlay');
  var cnsBtn = document.getElementById('cns-btn');
  if (cnsBtn) {
    cnsBtn.addEventListener('click', function () { cns.classList.add('open'); cnsOverlay.classList.add('open'); });
    cnsOverlay.addEventListener('click', function () { cns.classList.remove('open'); cnsOverlay.classList.remove('open'); });
  }

  // ---- Keep the course curriculum panel's scroll position across lessons ----
  var cnsScrollKey = 'courseNavScrollTop:<?= htmlspecialchars($course_id) ?>';
  var savedCnsScroll = sessionStorage.getItem(cnsScrollKey);
  if (savedCnsScroll !== null) { cns.scrollTop = parseInt(savedCnsScroll, 10); }
  cns.addEventListener('scroll', function () {
    sessionStorage.setItem(cnsScrollKey, cns.scrollTop);
  });

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    closeMenu();
    cns.classList.remove('open'); cnsOverlay.classList.remove('open');
  });

  // ---- Curriculum module accordion (right sidebar) ----
  document.querySelectorAll('.cn-module-head').forEach(function (btn) {
    btn.addEventListener('click', function () { btn.closest('.cn-module').classList.toggle('is-open'); });
  });

  // ---- Copy Code buttons ----
  document.querySelectorAll('.lb-copy-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      navigator.clipboard.writeText(btn.dataset.copy).then(function () {
        var original = btn.innerHTML;
        btn.innerHTML = '<i class="fa-solid fa-check"></i> Copied';
        setTimeout(function () { btn.innerHTML = original; }, 1500);
      });
    });
  });

  // ---- Exercise: Run Code ----
  // NOTE: DELMX has no live code-execution engine yet, so this is an honest
  // comparison against the reference solution (normalized: trimmed,
  // lowercased, whitespace collapsed) rather than a fake "ran your code"
  // simulation. It's ready to be swapped for a real sandboxed runner later
  // without changing this component's markup or the check's call site.
  function normalizeCode(str) {
    return str.trim().toLowerCase().replace(/\s+/g, ' ');
  }
  document.querySelectorAll('.lb-run-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var exercise = btn.closest('.lb-exercise');
      var textarea = exercise.querySelector('textarea');
      var feedback = exercise.querySelector('.lb-exercise-feedback');
      var solution = exercise.dataset.solution || '';

      var submitted = normalizeCode(textarea.value);
      var expected = normalizeCode(solution);
      var isCorrect = submitted !== '' && submitted === expected;

      feedback.classList.add('visible');
      feedback.classList.toggle('is-correct', isCorrect);
      feedback.classList.toggle('is-incorrect', !isCorrect);
      feedback.innerHTML = isCorrect
        ? '<i class="fa-solid fa-circle-check"></i> Correct! Nice work.'
        : '<i class="fa-solid fa-circle-exclamation"></i> Not quite — check the hint, or reveal the solution to see the correction.';
    });
  });

  // ---- Exercise hint / reveal solution ----
  document.querySelectorAll('.lb-hint-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      btn.closest('.lb-exercise').querySelector('.lb-exercise-hint').classList.toggle('visible');
    });
  });
  document.querySelectorAll('.lb-solution-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      btn.closest('.lb-exercise').querySelector('.lb-exercise-solution').classList.toggle('visible');
    });
  });

  // ---- Mark as Complete ----
  // TODO (DB): POST to a small endpoint that inserts into user_activity_log
  // and updates user_course_progress; for now this only reflects locally in
  // the UI, since no database is connected yet (matches the site-wide
  // null-safe pattern used everywhere else).
  var completeBtn = document.getElementById('mark-complete-btn');
  if (completeBtn) {
    completeBtn.addEventListener('click', function () {
      if (completeBtn.classList.contains('is-done')) return;
      completeBtn.classList.add('is-done');
      completeBtn.innerHTML = '<i class="fa-solid fa-circle-check"></i> Completed';
    });
  }
})();
</script>

</body>
</html>