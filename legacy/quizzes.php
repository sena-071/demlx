<?php
session_start();

// ─── Require authentication ───────────────────────────────────────────────
require_once __DIR__ . '/config/database.php';
require_once __DIR__ . '/includes/auth.php';
require_authentication();

require_once __DIR__ . '/course-data.php';
require_once __DIR__ . '/quiz-data.php';

/**
 * Quiz catalogué par étape (Data Engineering, Machine Learning, MLOps) —
 * dérivé directement des curriculums de course-data.php + du contenu réel
 * de quiz-data.php, plutôt que d'une liste indépendante : chaque quiz
 * affiché ici correspond exactement à un item "Module Quiz"/"Final Quiz"
 * réellement présent dans le parcours d'un cours sur lesson.php.
 * TODO structure DB future :
 *   quizzes(quiz_id, title, course_id, module_id, question_count, duration_minutes, difficulty)
 *   user_quiz_attempts(user_id, quiz_id, score, completed_at) — pour un vrai statut "Completed".
 * Aucune tentative ni score utilisateur n'est inventé : tant que la BDD n'est
 * pas connectée, chaque quiz reste "Not started" pour tout le monde.
 */
function getQuizzes(?PDO $pdo): array {
    if ($pdo) {
        // TODO: SELECT ... FROM quizzes JOIN courses ... LEFT JOIN user_quiz_attempts ON user_id = :eleve_id
        return [];
    }

    $stage_meta = [
        'Data Engineering' => ['color' => '#E8291B', 'icon' => 'fa-database',
            'desc' => 'Test what you know about collecting, storing, and processing data at scale.'],
        'Machine Learning' => ['color' => '#A466E8', 'icon' => 'fa-brain',
            'desc' => 'Check your understanding of training models and making predictions.'],
        'MLOps' => ['color' => '#4C8EF7', 'icon' => 'fa-cloud',
            'desc' => 'Review deploying, monitoring, and improving models in production.'],
    ];

    $stages = [];
    foreach ($stage_meta as $stage_name => $meta) {
        $stages[$stage_name] = $meta + ['items' => []];
    }

    foreach (getAllCoursesMeta() as $course) {
        $curriculum = getCourseCurriculum($course['id']);
        foreach (flattenCurriculum($curriculum) as $item) {
            if ($item['type'] !== 'quiz') continue;
            $quiz = getQuizContent($item['id']);
            if (!$quiz) continue; // No written content yet -> don't list it (never fake a quiz).

            $stages[$course['stage']]['items'][] = [
                'id'         => $item['id'],
                'title'      => $quiz['title'],
                'course'     => $course['title'],
                'questions'  => count($quiz['questions']),
                'duration'   => (int) ($item['duration_min'] ?? 15),
                'difficulty' => $course['difficulty'],
            ];
        }
    }

    // Drop any stage with no real quizzes yet (e.g. MLOps has no course built out).
    return array_filter($stages, fn($s) => !empty($s['items']));
}

$difficulty_colors = ['Beginner' => '#2FBF9F', 'Intermediate' => '#F2A838', 'Advanced' => '#E8291B'];
$stages = getQuizzes($pdo);
$total_quizzes = array_sum(array_map(fn($s) => count($s['items']), $stages));
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Quizzes — DELMX</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@500;700;800&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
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

  .main-shell { position: relative; z-index: 1; margin-left: var(--sidebar-w); padding: 1.5rem 2rem 3.5rem; }
  .topbar {
    display: flex; align-items: center; gap: 1.25rem; margin-bottom: 2rem; flex-wrap: wrap;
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

  .pg-head { max-width: 640px; margin-bottom: 2.5rem; }
  .pg-head h1 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.9rem; margin-bottom: 0.6rem; display: inline-block;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 60%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .pg-head p { color: var(--muted-2); font-size: 0.95rem; line-height: 1.6; }
  .pg-head .count { display: inline-flex; align-items: center; gap: 0.4rem; font-size: 0.78rem; color: var(--muted-2); margin-top: 0.8rem; }
  .pg-head .count i { color: var(--amber); }

  .stage-section { margin-bottom: 3rem; }
  .stage-head { display: flex; align-items: center; gap: 0.8rem; margin-bottom: 1.2rem; }
  .stage-icon {
    width: 40px; height: 40px; border-radius: 11px; flex-shrink: 0;
    background: color-mix(in srgb, var(--stage-accent) 16%, transparent); color: var(--stage-accent);
    display: flex; align-items: center; justify-content: center; font-size: 1.05rem;
  }
  .stage-head h2 { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.2rem; color: var(--ink-white); }
  .stage-head p { font-size: 0.83rem; color: var(--muted-2); margin-top: 0.15rem; }

  .quiz-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.9rem; }
  .quiz-card {
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.2rem 1.3rem;
    display: flex; flex-direction: column; text-decoration: none; color: inherit;
    transition: border-color 0.5s ease, background 0.5s ease;
  }
  .quiz-card:hover {
    background: rgba(255,255,255,0.03);
    border-color: var(--border);
  }
  .quiz-icon {
    width: 38px; height: 38px; border-radius: 10px; margin-bottom: 0.9rem;
    background: color-mix(in srgb, var(--stage-accent) 16%, transparent); color: var(--stage-accent);
    display: flex; align-items: center; justify-content: center; font-size: 0.95rem;
    transition: background 0.5s ease, filter 0.5s ease;
  }
  .quiz-card:hover .quiz-icon { background: color-mix(in srgb, var(--stage-accent) 16%, transparent); filter: brightness(1); }
  .quiz-card h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1rem; color: var(--ink-white); margin-bottom: 0.4rem; }
  .quiz-course { display: flex; align-items: center; gap: 0.4rem; font-size: 0.76rem; color: var(--stage-accent); margin-bottom: 0.9rem; }
  .quiz-meta { display: flex; align-items: center; gap: 1rem; font-size: 0.78rem; color: var(--muted-2); margin-bottom: 1.1rem; }
  .quiz-meta span { display: inline-flex; align-items: center; gap: 0.4rem; }
  .quiz-status { display: flex; align-items: center; gap: 0.5rem; margin-bottom: 1rem; }
  .difficulty-dot { width: 8px; height: 8px; border-radius: 50%; }
  .quiz-status-text { font-size: 0.78rem; color: var(--muted-2); }
  .quiz-card .btn-ghost { margin-top: auto; justify-content: center; }

  footer.site-footer { margin-top: 3.5rem; padding-top: 2.2rem; border-top: 1px solid var(--border); }
  .footer-grid { display: grid; grid-template-columns: 1.4fr 1fr 1fr 1fr; gap: 1.5rem; margin-bottom: 2rem; }
  .footer-brand-col .foot-logo { display: flex; align-items: center; gap: 8px; margin-bottom: 1rem; }
  .footer-brand-col p { font-size: 0.85rem; color: var(--muted-2); line-height: 1.6; max-width: 320px; margin-bottom: 1.1rem; }
  .footer-socials { display: flex; gap: 0.6rem; }
  .footer-socials a { width: 38px; height: 38px; border-radius: 9px; font-size: 1rem; background: rgba(255,255,255,0.04); border: 1px solid var(--border); display: flex; align-items: center; justify-content: center; color: var(--muted); text-decoration: none; transition: color 0.5s ease, border-color 0.5s ease, box-shadow 0.5s ease, transform 0.5s ease; }
  .footer-socials a:hover, .footer-socials a:focus-visible { color: var(--red); border-color: var(--border); box-shadow: 0 6px 16px rgba(0,0,0,0.3), 0 0 14px rgba(232,41,27,0.3); transform: translateY(-3px); }
  .footer-col h4 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--red); margin-bottom: 0.6rem; position: relative; padding-bottom: 0.6rem; }
  .footer-col h4::after { content: ""; position: absolute; left: 0; bottom: 0; width: 22px; height: 2px; background: var(--red); }
  .footer-col { display: flex; flex-direction: column; gap: 0.5rem; }
  .footer-col a { font-size: 0.83rem; color: var(--muted-2); text-decoration: none; display: inline-block; transition: color 0.2s ease, transform 0.2s ease; }
  .footer-col a:hover, .footer-col a:focus-visible { color: var(--gold); transform: translateX(5px); }
  .footer-bottom { border-top: 1px solid var(--border); padding-top: 1.25rem; font-size: 0.78rem; color: var(--muted-2); }

  @media (max-width: 760px) { .footer-grid { grid-template-columns: 1fr 1fr; } .footer-brand-col { grid-column: 1 / -1; } }
  @media (max-width: 700px) {
    aside.sidebar { transform: translateX(-100%); } aside.sidebar.open { transform: translateX(0); }
    .sb-close { display: block; } .sb-overlay.open { display: block; }
    .main-shell { margin-left: 0; } .menu-btn { display: inline-flex; align-items: center; justify-content: center; }
  }
  @media (max-width: 980px) { .top-links { display: none; } .quiz-grid { grid-template-columns: 1fr 1fr; } }
  @media (max-width: 700px) { .quiz-grid { grid-template-columns: 1fr; } }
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
      <a href="quizzes.php" class="sb-link active"><i class="fa-solid fa-circle-question ic"></i>Quizzes</a>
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

<div class="pg-head">
    <h1>Quizzes</h1>
    <p>Short, focused checks to confirm what's sticking as you go — grouped by the same stages as your courses.</p>
    <div class="count"><i class="fa-solid fa-circle-check"></i> <?= (int) $total_quizzes ?> quizzes available</div>
  </div>

  <?php foreach ($stages as $stage_name => $stage): ?>
  <section class="stage-section" style="--stage-accent:<?= htmlspecialchars($stage['color']) ?>">
    <div class="stage-head">
      <div class="stage-icon"><i class="fa-solid <?= htmlspecialchars($stage['icon']) ?>"></i></div>
      <div>
        <h2><?= htmlspecialchars($stage_name) ?></h2>
        <p><?= htmlspecialchars($stage['desc']) ?></p>
      </div>
    </div>
    <div class="quiz-grid">
      <?php foreach ($stage['items'] as $quiz): $diff_couleur = $difficulty_colors[$quiz['difficulty']] ?? '#F2A838'; ?>
      <a href="quiz.php?id=<?= urlencode($quiz['id']) ?>" class="quiz-card">
        <div class="quiz-icon"><i class="fa-solid <?= htmlspecialchars($stage['icon']) ?>"></i></div>
        <h3><?= htmlspecialchars($quiz['title']) ?></h3>
        <div class="quiz-course"><i class="fa-solid fa-book-open"></i> <?= htmlspecialchars($quiz['course']) ?></div>
        <div class="quiz-meta">
          <span><i class="fa-solid fa-list-ol"></i> <?= (int) $quiz['questions'] ?> questions</span>
          <span><i class="fa-regular fa-clock"></i> ~<?= (int) $quiz['duration'] ?> min</span>
        </div>
        <div class="quiz-status">
          <span class="difficulty-dot" style="background:<?= htmlspecialchars($diff_couleur) ?>"></span>
          <span class="quiz-status-text"><?= htmlspecialchars($quiz['difficulty']) ?> · Not started</span>
        </div>
        <span class="btn-ghost">Start Quiz</span>
      </a>
      <?php endforeach; ?>
    </div>
  </section>
  <?php endforeach; ?>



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