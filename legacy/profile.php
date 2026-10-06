<?php
session_start();

// ─── Require authentication ───────────────────────────────────────────────
require_once __DIR__ . '/config/database.php';
require_once __DIR__ . '/includes/auth.php';
require_authentication();
$eleve_email = $_SESSION['eleve_email'] ?? 'user@delmx.com';
$eleve_bio = $_SESSION['eleve_bio'] ?? '';
$member_since = 'August 2026';

$ranks = [
    ['titre' => 'Novice',     'sous' => 'Just getting started',                            'seuil' => 0,   'icone' => 'fa-seedling', 'couleur' => '#8A6157'],
    ['titre' => 'Apprentice', 'sous' => 'Building the fundamentals',                       'seuil' => 30,  'icone' => 'fa-book',     'couleur' => '#4C8EF7'],
    ['titre' => 'Explorer',   'sous' => 'Exploring new skills',                            'seuil' => 80,  'icone' => 'fa-compass',  'couleur' => '#2FBF9F'],
    ['titre' => 'Builder',    'sous' => 'Turning knowledge into practice',                 'seuil' => 150, 'icone' => 'fa-hammer',   'couleur' => '#A466E8'],
    ['titre' => 'Engineer',   'sous' => 'Solving real technical challenges',               'seuil' => 300, 'icone' => 'fa-gear',     'couleur' => '#F2A838'],
    ['titre' => 'Elite',      'sous' => 'Mastering challenges and building with confidence', 'seuil' => 500, 'icone' => 'fa-crown',    'couleur' => '#F4C542'],
];

$user_xp = 250;
$current_rank = 'Novice';
$current_rank_index = 0;
$next_rank_xp = 30;

foreach ($ranks as $i => $rank) {
    if ($user_xp >= $rank['seuil']) {
        $current_rank = $rank['titre'];
        $current_rank_index = $i;
        if ($i < count($ranks) - 1) {
            $next_rank_xp = $ranks[$i + 1]['seuil'];
        }
    }
}

$learning_streak = 18;
$courses_completed = 6;
$courses_total = 9;
$certificates_earned = 4;
$xp_points = 12450;

$continue_learning = [
    [
        'path' => 'Data Engineering',
        'course' => 'Production Data Lakes & Pipelines with Apache Spark',
        'progress' => 82,
        'lesson' => 'Parquet partition pruning...',
        'last_activity' => '2h ago',
    ],
    [
        'path' => 'Machine Learning',
        'course' => 'Feature Engineering & Model Optimization Scales',
        'progress' => 48,
        'lesson' => 'Handling missing high-di...',
        'last_activity' => '1d ago',
    ],
    [
        'path' => 'MLOps Infrastructure',
        'course' => 'Kubeflow & Enterprise Model Deployment',
        'progress' => 15,
        'lesson' => 'Designing robust canary c...',
        'last_activity' => '3d ago',
    ],
];

$challenges = [
    [
        'type' => 'Weekly Challenge',
        'title' => 'Kubernetes Cluster Failure Drill',
        'desc' => 'Solve a live simulation with node pressure eviction issues inside a multi-region deployment. Write clean migration YAML manifests.',
        'xp' => 850,
        'enrolled' => 2410,
        'time_left' => '2 days',
    ],
];

$profile_pic = $_SESSION['profile_pic'] ?? '';
$profile_completion = 65;
?><!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Profile — DELMX Academy</title>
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
  }
  a { color: inherit; }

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

  .main-shell { margin-left: var(--sidebar-w); padding: 2rem; }

  .topbar {
    display: flex; align-items: center; gap: 1.25rem; margin-bottom: 2rem; flex-wrap: wrap;
    position: sticky; top: 0; z-index: 25; background: var(--bg-2);
    padding: 0.9rem 0; margin-top: -0.9rem;
  }

  .search-box {
    flex: 1; min-width: 220px; max-width: 380px;
    display: flex; align-items: center; gap: 0.6rem;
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

  .top-links { display: flex; gap: 1.3rem; font-size: 0.85rem; margin-left: auto; }
  .top-links a { text-decoration: none; color: var(--muted); transition: color 0.2s ease; }
  .top-links a:hover { color: var(--gold); }

  .profile-header {
    display: flex; gap: 1.5rem; align-items: flex-start;
    background: rgba(255,255,255,0.03);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 2rem;
    margin-bottom: 2rem;
  }

  .profile-avatar-large {
    width: 120px; height: 120px; border-radius: 16px;
    background: linear-gradient(145deg, #FF9466, var(--red));
    display: flex; align-items: center; justify-content: center;
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 2.5rem;
    color: #1A0906; flex-shrink: 0;
    overflow: hidden;
    position: relative;
    cursor: pointer;
  }
  .profile-avatar-large img { width: 100%; height: 100%; object-fit: cover; }
  .profile-avatar-large .upload-overlay {
    position: absolute; inset: 0;
    background: rgba(0,0,0,0.5);
    display: flex; align-items: center; justify-content: center;
    opacity: 0; transition: opacity 0.2s ease;
  }
  .profile-avatar-large:hover .upload-overlay { opacity: 1; }
  .profile-avatar-large .upload-overlay i { color: white; font-size: 1.5rem; }

  .profile-info { flex: 1; }
  .profile-info h1 { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.8rem; margin-bottom: 0.3rem; }
  .profile-subtitle { color: var(--muted); font-size: 0.9rem; margin-bottom: 1rem; }

  .profile-meta {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1rem;
    margin-bottom: 1.5rem;
  }

  .meta-item { display: flex; flex-direction: column; }
  .meta-label { font-size: 0.75rem; color: var(--muted-2); text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 0.3rem; }
  .meta-value { font-size: 0.95rem; color: var(--ink-white); font-weight: 500; }

  .rank-badge {
    display: inline-flex; align-items: center; gap: 0.6rem;
    background: rgba(232,41,27,0.12);
    border: 1px solid rgba(232,41,27,0.3);
    color: var(--red);
    padding: 0.5rem 0.9rem;
    border-radius: 8px;
    font-weight: 600;
    font-size: 0.85rem;
  }

  .stats-grid {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem;
    margin-bottom: 2.5rem;
  }

  .stat-card {
    display: flex; flex-direction: column; gap: 0.8rem;
    background: rgba(255,255,255,0.03);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.2rem;
  }

  .stat-icon {
    width: 40px; height: 40px; border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.1rem;
  }

  .stat-value { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.8rem; }
  .stat-label { font-size: 0.78rem; color: var(--muted-2); }

  .section { margin-bottom: 3rem; }
  .section-title {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: 1.3rem;
    margin-bottom: 1.5rem;
    display: flex; align-items: center; gap: 0.6rem;
  }

  .section-title .icon { width: 24px; height: 24px; display: flex; align-items: center; justify-content: center; }

  .learning-cards {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem;
  }

  .learning-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.3rem;
    transition: all 0.3s ease;
  }

  .learning-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 10px 22px rgba(0,0,0,0.35), 0 0 16px rgba(232,41,27,0.15);
    border-color: rgba(232,41,27,0.4);
  }

  .learning-path-tag {
    display: inline-block;
    background: rgba(232,41,27,0.15);
    color: var(--red);
    font-size: 0.7rem;
    padding: 0.4rem 0.7rem;
    border-radius: 4px;
    margin-bottom: 0.8rem;
    font-weight: 600;
  }

  .learning-card h3 { font-size: 1rem; margin-bottom: 0.5rem; line-height: 1.4; }
  .learning-card .lesson { font-size: 0.8rem; color: var(--muted-2); margin: 0.8rem 0; }
  .learning-card .activity { font-size: 0.75rem; color: var(--muted); margin-bottom: 1rem; }

  .progress-bar {
    width: 100%; height: 6px;
    background: rgba(255,255,255,0.06);
    border-radius: 3px;
    overflow: hidden;
    margin-bottom: 0.5rem;
  }

  .progress-fill {
    height: 100%;
    background: linear-gradient(90deg, var(--red), var(--amber));
  }

  .progress-label {
    display: flex; justify-content: space-between;
    font-size: 0.75rem; color: var(--muted-2);
    margin-bottom: 1rem;
  }

  .btn-resume {
    background: var(--red);
    color: #1A0906;
    border: none;
    padding: 0.5rem 1rem;
    border-radius: 6px;
    font-size: 0.82rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .btn-resume:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(232,41,27,0.3);
  }

  .challenge-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.5rem;
    display: grid; grid-template-columns: 1fr auto;
    gap: 2rem;
    align-items: center;
  }

  .challenge-badge {
    display: inline-block;
    background: rgba(232,41,27,0.15);
    color: var(--red);
    font-size: 0.7rem;
    padding: 0.4rem 0.7rem;
    border-radius: 4px;
    margin-bottom: 0.8rem;
    font-weight: 600;
  }

  .challenge-card h3 { font-size: 1.1rem; margin-bottom: 0.5rem; }
  .challenge-card .desc { font-size: 0.9rem; color: var(--muted-2); margin-bottom: 1rem; line-height: 1.6; }

  .challenge-stats {
    display: flex; gap: 2rem; font-size: 0.85rem;
  }

  .challenge-stats .stat { display: flex; flex-direction: column; }
  .challenge-stats .stat-val { font-weight: 600; color: var(--gold); }
  .challenge-stats .stat-lbl { color: var(--muted-2); font-size: 0.75rem; }

  .btn-join {
    background: var(--gold);
    color: #0D0605;
    border: none;
    padding: 0.7rem 1.5rem;
    border-radius: 8px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .btn-join:hover {
    box-shadow: 0 6px 16px rgba(244,197,66,0.3);
    transform: translateY(-2px);
  }

  .account-section {
    background: rgba(255,255,255,0.03);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.5rem;
  }

  .account-grid {
    display: grid; grid-template-columns: repeat(2, 1fr); gap: 1.5rem;
  }

  .form-group { display: flex; flex-direction: column; }
  .form-group label { font-size: 0.85rem; font-weight: 500; margin-bottom: 0.4rem; color: var(--muted); }
  .form-group input,
  .form-group textarea {
    background: rgba(255,255,255,0.03);
    border: 1px solid var(--border);
    color: var(--ink);
    padding: 0.7rem 0.9rem;
    border-radius: 6px;
    font-family: inherit;
    font-size: 0.9rem;
    transition: all 0.2s ease;
  }

  .form-group input:focus,
  .form-group textarea:focus {
    outline: none;
    border-color: var(--red);
    box-shadow: 0 0 8px rgba(232,41,27,0.2);
    background: rgba(232,41,27,0.05);
  }

  .form-group textarea { resize: vertical; min-height: 80px; }
  .form-group.full { grid-column: 1 / -1; }

  .profile-completion {
    margin-bottom: 1.5rem;
    padding-bottom: 1.5rem;
    border-bottom: 1px solid var(--border);
  }

  .completion-bar {
    width: 100%; height: 8px;
    background: rgba(255,255,255,0.06);
    border-radius: 4px;
    overflow: hidden;
  }

  .completion-fill {
    height: 100%;
    background: linear-gradient(90deg, var(--red), var(--amber));
  }

  .completion-text { font-size: 0.85rem; color: var(--muted-2); margin-top: 0.5rem; }

  .account-actions { display: flex; gap: 0.75rem; margin-top: 1.5rem; }
  .btn-primary {
    background: var(--red); color: #1A0906;
    border: none; padding: 0.7rem 1.5rem;
    border-radius: 6px; font-weight: 600; cursor: pointer;
    transition: all 0.2s ease;
  }
  .btn-primary:hover {
    box-shadow: 0 6px 16px rgba(232,41,27,0.3);
    transform: translateY(-2px);
  }

  .btn-secondary {
    background: transparent; border: 1px solid var(--border); color: var(--ink);
    font-size: 0.82rem; padding: 0.5rem 1rem; border-radius: var(--radius-sm);
    cursor: pointer; font-family: inherit; text-decoration: none;
    transition: all 0.2s ease;
  }
  .btn-secondary:hover { border-color: var(--red); color: var(--red); }

  .modal { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.7); z-index: 40; align-items: center; justify-content: center; }
  .modal.active { display: flex; }
  .modal-content { background: var(--bg-1); border: 1px solid var(--border); border-radius: var(--radius); padding: 2rem; max-width: 400px; }
  .modal-content h3 { margin-bottom: 1.5rem; }
  .modal-content .form-group { margin-bottom: 1rem; }
  .modal-actions { display: flex; gap: 0.75rem; margin-top: 1.5rem; justify-content: flex-end; }

  @media (max-width: 1024px) {
    .stats-grid { grid-template-columns: repeat(2, 1fr); }
    .learning-cards { grid-template-columns: repeat(2, 1fr); }
    .account-grid { grid-template-columns: 1fr; }
  }

  @media (max-width: 768px) {
    .main-shell { margin-left: 0; padding: 1rem; }
    .profile-header { flex-direction: column; align-items: center; }
    .stats-grid { grid-template-columns: repeat(2, 1fr); }
    .learning-cards { grid-template-columns: 1fr; }
    .challenge-card { grid-template-columns: 1fr; gap: 1rem; }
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
      <a href="profile.php" class="sb-link active"><i class="fa-solid fa-user ic"></i>Profile</a>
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

<div class="profile-header">
    <div class="profile-avatar-large" id="avatarUpload" onclick="document.getElementById('pic-upload').click();">
      <?php if ($profile_pic): ?>
        <img src="<?= htmlspecialchars($profile_pic) ?>" alt="Profile picture">
      <?php else: ?>
        <?= htmlspecialchars(mb_strtoupper(mb_substr($eleve_nom, 0, 1))) ?>
      <?php endif; ?>
      <div class="upload-overlay">
        <i class="fa-solid fa-camera"></i>
      </div>
    </div>

    <div class="profile-info">
      <h1>Welcome back, <?= htmlspecialchars($eleve_nom) ?></h1>
      <p class="profile-subtitle">You're in the top 4% of MLOps practitioners this week. Keep the momentum going!</p>

      <div class="profile-meta">
        <div class="meta-item">
          <span class="meta-label">Current Rank</span>
          <span class="meta-value"><?= ucfirst($current_rank) ?></span>
        </div>
        <div class="meta-item">
          <span class="meta-label">Total XP</span>
          <span class="meta-value"><?= number_format($xp_points) ?></span>
        </div>
        <div class="meta-item">
          <span class="meta-label">Member Since</span>
          <span class="meta-value"><?= $member_since ?></span>
        </div>
      </div>

      <div class="rank-badge">
        <i class="fa-solid fa-crown"></i>
        <?= ucfirst($current_rank) ?>
      </div>
    </div>
  </div>

  <div class="stats-grid">
    <div class="stat-card">
      <div class="stat-icon" style="background: rgba(232,41,27,0.15); color: var(--red);"><i class="fa-solid fa-fire"></i></div>
      <div class="stat-value"><?= $learning_streak ?></div>
      <div class="stat-label">Learning Streak<br><small style="color: var(--muted-2);">Top 5% consistency</small></div>
    </div>
    <div class="stat-card">
      <div class="stat-icon" style="background: rgba(244,197,66,0.15); color: var(--gold);"><i class="fa-solid fa-book"></i></div>
      <div class="stat-value"><?= $courses_completed ?>/<?= $courses_total ?></div>
      <div class="stat-label">Courses Completed<br><small style="color: var(--muted-2);"><?= $courses_total - $courses_completed ?> paths in progress</small></div>
    </div>
    <div class="stat-card">
      <div class="stat-icon" style="background: rgba(132,92,118,0.15); color: #A466E8;"><i class="fa-solid fa-award"></i></div>
      <div class="stat-value"><?= $certificates_earned ?></div>
      <div class="stat-label">Certificates Earned<br><small style="color: var(--muted-2);">Shareable on LinkedIn</small></div>
    </div>
    <div class="stat-card">
      <div class="stat-icon" style="background: rgba(242,168,56,0.15); color: var(--amber);"><i class="fa-solid fa-star"></i></div>
      <div class="stat-value"><?= number_format($xp_points) ?></div>
      <div class="stat-label">XP Points<br><small style="color: var(--muted-2);">+350 XP earned today</small></div>
    </div>
  </div>

  <div class="section">
    <div class="section-title">
      <span class="icon"><i class="fa-solid fa-book-open" style="color: var(--red);"></i></span>
      Continue Learning
    </div>
    <div class="learning-cards">
      <?php foreach ($continue_learning as $item): ?>
        <div class="learning-card">
          <div class="learning-path-tag"><?= htmlspecialchars($item['path']) ?></div>
          <h3><?= htmlspecialchars($item['course']) ?></h3>
          <div class="lesson"><i class="fa-solid fa-play" style="margin-right: 0.4rem;"></i><?= htmlspecialchars($item['lesson']) ?></div>
          <div class="activity"><i class="fa-solid fa-clock" style="margin-right: 0.4rem;"></i>Active <?= $item['last_activity'] ?></div>
          <div class="progress-label">
            <span>Course Progress</span>
            <span><?= $item['progress'] ?>%</span>
          </div>
          <div class="progress-bar">
            <div class="progress-fill" style="width: <?= $item['progress'] ?>%"></div>
          </div>
          <button class="btn-resume">Resume</button>
        </div>
      <?php endforeach; ?>
    </div>
  </div>

  <div class="section">
    <div class="section-title">
      <span class="icon"><i class="fa-solid fa-bullseye" style="color: var(--red);"></i></span>
      Weekly Challenge
    </div>
    <?php foreach ($challenges as $ch): ?>
      <div class="challenge-card">
        <div>
          <div class="challenge-badge"><?= htmlspecialchars($ch['type']) ?></div>
          <h3><?= htmlspecialchars($ch['title']) ?></h3>
          <p class="desc"><?= htmlspecialchars($ch['desc']) ?></p>
          <div class="challenge-stats">
            <div class="stat">
              <span class="stat-val"><?= $ch['xp'] ?></span>
              <span class="stat-lbl">XP Reward</span>
            </div>
            <div class="stat">
              <span class="stat-val"><?= number_format($ch['enrolled']) ?></span>
              <span class="stat-lbl">Enrolled</span>
            </div>
          </div>
        </div>
        <div style="display: flex; flex-direction: column; align-items: flex-end; justify-content: space-between;">
          <div style="text-align: right;">
            <div style="font-weight: 600; color: var(--red); margin-bottom: 0.5rem;">Ends in <?= $ch['time_left'] ?></div>
          </div>
          <button class="btn-join">Join Simulation</button>
        </div>
      </div>
    <?php endforeach; ?>
  </div>

  <div class="section">
    <div class="section-title">
      <span class="icon"><i class="fa-solid fa-gear" style="color: var(--muted);"></i></span>
      Account Details
    </div>
    <div class="account-section">
      <div class="profile-completion">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.8rem;">
          <strong>Profile Completion</strong>
          <strong><?= $profile_completion ?>%</strong>
        </div>
        <div class="completion-bar">
          <div class="completion-fill" style="width: <?= $profile_completion ?>%"></div>
        </div>
        <div class="completion-text">Complete your profile to unlock all features and get personalized recommendations.</div>
      </div>
      <div class="account-grid">
        <div class="form-group">
          <label>Full Name</label>
          <input type="text" value="<?= htmlspecialchars($eleve_nom) ?>" readonly>
        </div>
        <div class="form-group">
          <label>Email Address</label>
          <input type="email" value="<?= htmlspecialchars($eleve_email) ?>" readonly>
        </div>
        <div class="form-group full">
          <label>Bio</label>
          <textarea placeholder="Tell the community about yourself..."><?= htmlspecialchars($eleve_bio) ?></textarea>
        </div>
        <div class="form-group">
          <label>Member Since</label>
          <input type="text" value="<?= htmlspecialchars($member_since) ?>" readonly>
        </div>
        <div class="form-group">
          <label>Account Status</label>
          <input type="text" value="Active" readonly style="color: var(--gold);">
        </div>
      </div>
      <div class="account-actions">
        <button class="btn-primary">Save Changes</button>
        <button class="btn-secondary">Change Password</button>
      </div>
    </div>
  </div>

</div>

<div class="modal" id="picModal">
  <div class="modal-content">
    <h3>Upload Profile Picture</h3>
    <form id="picForm" onsubmit="return uploadProfilePic();">
      <input type="file" id="pic-upload" accept="image/jpeg,image/png,image/webp" style="display: none;" onchange="previewPic(event)">
      <div class="form-group">
        <label>Select Image (JPG, PNG, WebP)</label>
        <input type="text" id="pic-filename" placeholder="No file selected" readonly>
      </div>
      <div class="modal-actions">
        <button type="button" class="btn-secondary" onclick="document.getElementById('picModal').classList.remove('active');">Cancel</button>
        <button type="submit" class="btn-primary">Upload</button>
      </div>
    </form>
  </div>
</div>

<script>
document.getElementById('avatarUpload').addEventListener('click', function() {
  document.getElementById('picModal').classList.add('active');
});

function previewPic(e) {
  const file = e.target.files[0];
  if (file) {
    document.getElementById('pic-filename').value = file.name;
  }
}

function uploadProfilePic() {
  alert('Profile picture upload functionality would connect to backend here');
  document.getElementById('picModal').classList.remove('active');
  return false;
}

document.getElementById('search-input').addEventListener('input', function() {
  console.log('Search:', this.value);
});
  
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