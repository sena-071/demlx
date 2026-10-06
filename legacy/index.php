<?php
session_start();

require_once __DIR__ . '/config/database.php';

if (!isset($pdo) || !($pdo instanceof PDO)) {
    http_response_code(500);
    exit('Database connection is not available.');
}

$eleve_connecte = false;
$eleve_id = null;
$eleve_username = null;
$eleve_email = null;
$profile_image = null;

// DEBUG: Check session
error_log('SESSION content: ' . json_encode($_SESSION));
error_log('user_id in session: ' . (isset($_SESSION['user_id']) ? $_SESSION['user_id'] : 'NOT SET'));

// Temporary debug message (remove after testing)
if (isset($_SESSION['user_id'])) {
    error_log('✅ Session user_id found: ' . $_SESSION['user_id']);
} else {
    error_log('❌ Session user_id NOT found - cookies may be disabled or session not working');
}

// The application uses user_id as the authenticated user's session key.
if (isset($_SESSION['user_id']) && ctype_digit((string) $_SESSION['user_id'])) {
    $eleve_id = (int) $_SESSION['user_id'];
}

// Load the current user from the database instead of trusting display data stored in the session.
if ($eleve_id !== null) {
    try {
        $stmt = $pdo->prepare(
            'SELECT id, username, email, profile_image
             FROM eleves
             WHERE id = :user_id AND is_active = 1
             LIMIT 1'
        );
        $stmt->execute(['user_id' => $eleve_id]);
        $user = $stmt->fetch(PDO::FETCH_ASSOC);
        
        if ($user) {
            $eleve_connecte = true;
            $eleve_id = (int) $user['id'];
            $eleve_username = $user['username'];
            $eleve_email = $user['email'];
            $profile_image = $user['profile_image'];
        } else {
            $eleve_id = null;
            unset($_SESSION['user_id']);
        }
    } catch (Exception $e) {
        $eleve_id = null;
        unset($_SESSION['user_id']);
    }
} else {
}

/* ---------------------------------------------------------------
   Dashboard statistics
   --------------------------------------------------------------- */
$stats = [];

try {
    if ($eleve_connecte) {
        $stmt = $pdo->prepare(
            'SELECT COUNT(DISTINCT course_id)
             FROM user_course_progress
             WHERE user_id = :user_id AND completed_at IS NOT NULL'
        );
        $stmt->execute(['user_id' => $eleve_id]);
        $coursesValue = (int) $stmt->fetchColumn();

        $stmt = $pdo->prepare(
            'SELECT COUNT(*)
             FROM user_quiz_attempts
             WHERE user_id = :user_id AND status = :status'
        );
        $stmt->execute(['user_id' => $eleve_id, 'status' => 'completed']);
        $quizzesValue = (int) $stmt->fetchColumn();

        $stmt = $pdo->prepare(
            'SELECT COUNT(DISTINCT DATE(created_at))
             FROM user_activity_log
             WHERE user_id = :user_id'
        );
        $stmt->execute(['user_id' => $eleve_id]);
        $daysValue = (int) $stmt->fetchColumn();
    } else {
        // Public homepage: show real platform totals instead of hard-coded numbers.
        $coursesValue = (int) $pdo->query(
            'SELECT COUNT(*) FROM courses WHERE is_published = 1'
        )->fetchColumn();

        $quizzesValue = (int) $pdo->query(
            "SELECT COUNT(*) FROM user_quiz_attempts WHERE status = 'completed'"
        )->fetchColumn();

        $daysValue = (int) $pdo->query(
            'SELECT COUNT(DISTINCT DATE(created_at)) FROM user_activity_log'
        )->fetchColumn();
    }
} catch (PDOException $e) {
    // Keep the page usable if optional progress/activity data is unavailable.
    $coursesValue = 0;
    $quizzesValue = 0;
    $daysValue = 0;
}

$stats = [
    ['valeur' => $coursesValue, 'label' => $eleve_connecte ? 'Courses completed' : 'Published courses', 'couleur' => '#F2A838', 'icone' => 'fa-book-open'],
    ['valeur' => $quizzesValue, 'label' => $eleve_connecte ? 'Quizzes solved' : 'Quizzes solved', 'couleur' => '#E8291B', 'icone' => 'fa-trophy'],
    ['valeur' => $daysValue, 'label' => $eleve_connecte ? 'Days learning' : 'Learning days', 'couleur' => '#4C8EF7', 'icone' => 'fa-calendar-days'],
];

/* ---------------------------------------------------------------
   Learning paths: read directly from stages table.
   --------------------------------------------------------------- */
$etapes = [];
try {
    $stmt = $pdo->query(
        'SELECT id, name, slug, description, icon, color, display_order
         FROM stages
         WHERE is_active = 1
         ORDER BY display_order ASC, id ASC'
    );
    $etapes = $stmt->fetchAll(PDO::FETCH_ASSOC);
} catch (PDOException $e) {
    $etapes = [];
}

function safeStageColor(?string $color): string
{
    return (is_string($color) && preg_match('/^#[0-9A-Fa-f]{3,8}$/', $color))
        ? $color
        : '#E8291B';
}

function safeStageIcon(?string $icon): string
{
    return (is_string($icon) && preg_match('/^fa-[a-z0-9-]+$/i', $icon))
        ? $icon
        : 'fa-layer-group';
}

/* ---------------------------------------------------------------
   Real database counts for the public feature cards.
   --------------------------------------------------------------- */
$challengeCount = 0;
$assessmentCount = 0;
$learnerCount = 0;
$publishedQuizCount = 0;

try {
    $challengeCount = (int) $pdo->query(
        'SELECT COUNT(*) FROM challenges WHERE is_published = 1'
    )->fetchColumn();

    $assessmentCount = (int) $pdo->query(
        'SELECT COUNT(*) FROM assessments WHERE is_published = 1'
    )->fetchColumn();

    $learnerCount = (int) $pdo->query(
        "SELECT COUNT(*) FROM eleves WHERE role = 'student' AND is_active = 1"
    )->fetchColumn();

    $publishedQuizCount = (int) $pdo->query(
        'SELECT COUNT(*) FROM quizzes WHERE is_published = 1'
    )->fetchColumn();
} catch (PDOException $e) {
    // Tables may be empty during initial installation; zero is a valid state.
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>DELMX From zero to data engineering &amp; machine learning</title>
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



  /* ---------- Main shell ---------- */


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

  .btn-primary {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 9px;
    width: 100%;
    max-width: 340px;
    padding: 14px;
    background: transparent;
    border: 1.5px solid var(--red);
    border-radius: 6px;
    color: var(--red);
    font-family: inherit;
    font-size: 0.9rem;
    font-weight: 500;
    letter-spacing: 0.5px;
    cursor: pointer;
    transition: all 0.3s ease;
    margin-top: 0;
    position: relative;
    overflow: hidden;
    text-decoration: none;
  }
  .btn-primary:before {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.2) 0%, transparent 60%);
    opacity: 0;
    transition: opacity 0.3s ease;
  }
  .btn-primary:hover { background: var(--red); color: white; border-color: var(--red); box-shadow: 0 0 30px rgba(232,41,27,0.45), 0 4px 20px rgba(0,0,0,0.68); transform: translateY(-2px); }
  .btn-primary:hover:before { opacity: 1; }
  .btn-yellow {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 9px;
    width: 100%;
    max-width: 340px;
    padding: 14px;
    background: transparent;
    border: 1.5px solid #F4C542;
    border-radius: 6px;
    color: #F4C542;
    font-family: inherit;
    font-size: 0.9rem;
    font-weight: 500;
    letter-spacing: 0.5px;
    cursor: pointer;
    transition: all 0.3s ease;
    margin-top: 0;
    position: relative;
    overflow: hidden;
  }
  .btn-yellow:before {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.2) 0%, transparent 60%);
    opacity: 0;
    transition: opacity 0.3s ease;
  }
  .btn-yellow:hover { background: #F4C542; color: #1A0906; border-color: #F4C542; box-shadow: 0 0 15px rgba(244,197,66,0.25); }
  .btn-yellow:hover:before { opacity: 1; }
  .sponsor-btn:hover { transform: translateY(-3px); box-shadow: 0 0 25px rgba(244,197,66,0.4), 0 8px 20px rgba(0,0,0,0.3); }

  .btn-primary:focus-visible, .btn-ghost:focus-visible, a:focus-visible, .sb-link:focus-visible { outline: 2px solid var(--amber); outline-offset: 2px; }
  #search-input:focus { outline: none; }
  .search-box { transition: border-color 0.2s ease, box-shadow 0.2s ease; }
  .search-box:focus-within { border-color: var(--red); box-shadow: 0 0 18px rgba(232,41,27,0.3); }

  /* ---------- Hero ---------- */
  .hero { display: grid; grid-template-columns: 1.25fr 1fr; gap: 1.5rem; align-items: center; margin-bottom: 2.5rem; }
  .hero h1 { font-family: 'Syne', sans-serif; font-weight: 800; line-height: 1.16; }
  .hero h1 .line-1 { font-size: 2.8rem; color: var(--ink-white); display: block; }
  .hero h1 .line-2 {
    font-size: 2.4rem; display: block;
    background: linear-gradient(90deg, var(--red), var(--amber));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .hero p.lede { color: var(--muted-2); font-size: 0.95rem; line-height: 1.65; max-width: 440px; margin: 1.1rem 0 1.5rem; }
  .hero p.hero-tagline { font-family: 'Inter', sans-serif; color: var(--red); font-weight: 800; font-size: 0.85rem; letter-spacing: 0.12em; text-transform: uppercase; margin: 1.5rem 0 1rem; line-height: 1.4; }
  .hero p.hero-description { font-family: 'Inter', sans-serif; color: var(--muted); font-size: 0.9rem; line-height: 1.6; max-width: 480px; margin: 0 0 1.5rem; }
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
    .reveal { opacity: 0; transform: translateY(14px); transition: opacity 0.5s ease, transform 0.5s ease; }
    .reveal.in-view { opacity: 1; transform: translateY(0); }
  }
  @keyframes pulse1 { 0%,100% { opacity: .04; transform: scale(1); } 50% { opacity: .1; transform: scale(1.06); } }
  @keyframes pulse2 { 0%,100% { opacity: .06; transform: scale(1); } 50% { opacity: .14; transform: scale(1.05); } }
  @keyframes corepulse { 0%,100% { opacity: 1; transform: scale(1); } 50% { opacity: .85; transform: scale(1.08); } }
  @keyframes bob { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-4px); } }
  @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
  @keyframes spinRev { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }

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
    font-family: 'Syne', sans-serif;
    font-size: 1.5rem;
    font-weight: 800;
    background: linear-gradient(90deg, #F4F6FB 0%, #F4F6FB 20%, #F4C542 50%, #E8291B 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;;
    letter-spacing: -0.02em;
    line-height: 1.2;
  }
  .view-all { font-size: 0.83rem; color: var(--red); text-decoration: none; white-space: nowrap; }
  .view-all:hover { text-decoration: underline; }

  .path-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.9rem; }
  .path-card {
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 1.15rem; border-top: 3px solid var(--card-accent, var(--red));
    transition: opacity 0.5s ease, transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease;
  }
  .path-card:hover {
    border-color: color-mix(in srgb, var(--card-accent, var(--red)) 60%, var(--border));
  }
  .path-card.filtered-out { display: none; }
  .path-card .top-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.7rem; }
  .path-card .num { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.85rem; color: var(--card-accent, var(--red)); }
  .path-card .card-icon { width: 40px; height: 40px; border-radius: 8px; background: transparent; color: var(--card-accent, var(--red)); display: flex; align-items: center; justify-content: center; font-size: 1.1rem; }
  .path-card h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.98rem; color: var(--ink-white); margin-bottom: 0.35rem; }
  .path-card p { font-size: 0.8rem; color: var(--muted-2); line-height: 1.5; margin-bottom: 0.8rem; }


  /* ---------- Lesson steps ---------- */
  .block-head { margin-bottom: 1.5rem; max-width: 480px; }
  .block-head p { color: var(--muted-2); font-size: 0.9rem; line-height: 1.6; }
  .steps-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.9rem; }
  .step {
    background: rgba(255,255,255,0.025); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 1.1rem; text-align: center;
    transition: transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease;
  }
  .step:hover { transform: translateY(-4px); box-shadow: 0 10px 22px rgba(0,0,0,0.35), 0 0 16px rgba(232,41,27,0.25); border-color: var(--red); }
  .step .step-icon { width: 34px; height: 34px; margin: 0 auto 0.75rem; border-radius: 50%; background: transparent; color: var(--red); display: flex; align-items: center; justify-content: center; font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.85rem; }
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
  }

  /* ---------- Sponsoring ---------- */
  .sponsor-card {
    display: flex; align-items: center; gap: 2rem; flex-wrap: wrap;
    flex-direction: column; text-align: center;
    position: relative; overflow: hidden;
    background: linear-gradient(135deg, rgba(244,197,66,0.08), rgba(255,255,255,0.02) 55%);
    border: 1.5px solid rgba(244,197,66,0.4); border-radius: var(--radius);
    padding: 2.5rem 2.8rem;
    box-shadow: 0 1px 0 rgba(255,255,255,0.03) inset, 0 0 20px rgba(244,197,66,0.12);
    transition: transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease;
  }
  .sponsor-card:hover {
    border-color: #F4C542;
  }
  .sponsor-card::after {
    content: ""; position: absolute; top: -40%; right: -8%; width: 240px; height: 240px;
    background: radial-gradient(circle, rgba(244,197,66,0.12), transparent 70%);
    pointer-events: none;
  }
  .sponsor-icon {
    width: 60px; height: 60px; border-radius: 14px; flex-shrink: 0; position: relative; z-index: 1;
    background: transparent; color: #F4C542;
    display: flex; align-items: center; justify-content: center; font-size: 1.8rem;
    box-shadow: none;
  }
  .sponsor-text { flex: 1; min-width: 240px; position: relative; z-index: 1; }
  .sponsor-text .eyebrow { margin-bottom: 0.4rem; color: var(--gold); font-weight: 800; font-size: 0.75rem; }
  .sponsor-text h2 { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.25rem; line-height: 1.35; color: var(--ink-white); }
  .sponsor-cta { flex-shrink: 0; width: auto; white-space: nowrap; position: relative; z-index: 1; padding-left: 2.5rem !important; padding-right: 2.5rem !important; }
  @media (max-width: 700px) {
    .sponsor-card { flex-direction: column; text-align: center; padding: 2rem 1.6rem; }
    .sponsor-cta { width: 100%; }
  }
  /* ---------- Community Section ---------- */
  section[aria-labelledby="sponsor-heading"] {
    border: 1.5px solid #F4C542;
    border-radius: 12px;
    padding: 2rem 1.5rem;
    margin-top: 2.5rem !important;
  }

  /* ---------- Contact ---------- */
  section.contact-block { margin-top: 3.5rem; }
  .contact-block .block-head { text-align: center; margin: 0 auto 2rem; max-width: 520px; }
  .contact-block .eyebrow { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 0.95rem; letter-spacing: 0.14em; }
  .contact-grid { display: grid; grid-template-columns: 1.3fr 1fr; gap: 1.1rem; }
  .contact-col { display: flex; flex-direction: column; gap: 0.9rem; }

  .info-card {
    display: flex; align-items: flex-start; gap: 0.9rem;
    background: rgba(255,255,255,0.03); border: 1px solid var(--border);
    border-radius: var(--radius); padding: 1.1rem;
    transition: transform 0.4s ease, box-shadow 0.4s ease, border-color 0.4s ease;
  }
  .info-card:hover { border-color: var(--red); transform: translateX(10px); }
  .info-card .info-icon {
    width: 36px; height: 36px; border-radius: 9px; flex-shrink: 0; font-size: 0.95rem;
    background: transparent; color: var(--red);
    display: flex; align-items: center; justify-content: center;
  }
  .info-card h4 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.92rem; color: var(--ink-white); margin-bottom: 0.25rem; }
  .info-card p { font-size: 0.83rem; color: var(--muted-2); }

  .follow-card { background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.1rem; }
  .follow-card h4 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.92rem; color: var(--ink-white); margin-bottom: 0.8rem; }
  .follow-icons { display: flex; gap: 0.6rem; }
  .follow-icons a {
    width: 46px; height: 46px; border-radius: 11px; font-size: 1.15rem;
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
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 9px;
    padding: 14px;
    width: 100%;
    background: transparent;
    color: var(--red);
    border: 1.5px solid var(--red);
    border-radius: 6px;
    font-weight: 500;
    font-size: 0.9rem;
    letter-spacing: 0.5px;
    cursor: pointer;
    font-family: inherit;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
  }
  .btn-send:before {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.2) 0%, transparent 60%);
    opacity: 0;
    transition: opacity 0.3s ease;
  }
  .btn-send:hover { background: var(--red); color: white; border-color: var(--red); box-shadow: 0 0 30px rgba(232,41,27,0.45), 0 4px 20px rgba(0,0,0,0.68); transform: translateY(-2px); }
  .btn-send:hover:before { opacity: 1; }
  .btn-send:focus-visible { outline: 2px solid var(--amber); outline-offset: 2px; }

  @media (max-width: 760px) {
    .contact-grid { grid-template-columns: 1fr; }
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
      <a href="#contact" class="top-contact-link"><i class="fa-solid fa-envelope"></i> Contact</a>
    </div>

    <button id="theme-toggle" class="theme-toggle" aria-label="Toggle dark mode">
      <i class="fa-solid fa-moon"></i>
    </button>
  </div>

  <main class="hero">
    <div>
      <h1>
        <span class="line-1">FROM ZERO TO</span>
        <span class="line-2">DATA ENGINEERING</span>
        <span class="line-2">&amp; MACHINE LEARNING</span>
      </h1>
      <p class="hero-tagline">MASTER DATA, BUILD INTELLIGENCE, SHAPE THE FUTURE.</p>
      <p class="hero-description">From data pipelines to predictive models, gain hands-on skills through real-world challenges. Learn the tools and techniques that power modern AI, step by step.</p>
      <div class="cta-row">
        <a href="path.php" class="btn-primary">Start learning</a>
      </div>
    </div>

    <div class="graphic-wrap">
      <svg width="400" height="400" viewBox="0 0 280 280" role="img" aria-label="Network of data nodes converging into a trained model">
        <defs>
          <radialGradient id="haloG1" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stop-color="#E8291B" stop-opacity="0.9"/>
            <stop offset="100%" stop-color="#E8291B" stop-opacity="0"/>
          </radialGradient>
          <radialGradient id="haloG2" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stop-color="#F2A838" stop-opacity="0.9"/>
            <stop offset="100%" stop-color="#F2A838" stop-opacity="0"/>
          </radialGradient>
          <radialGradient id="coreG" cx="38%" cy="32%" r="72%">
            <stop offset="0%" stop-color="#FFFFFF"/>
            <stop offset="55%" stop-color="#F4F6FB"/>
            <stop offset="100%" stop-color="#C9D3E8"/>
          </radialGradient>
          <radialGradient id="ndG" cx="35%" cy="30%" r="75%">
            <stop offset="0%" stop-color="#FFC199"/>
            <stop offset="45%" stop-color="#FF7A47"/>
            <stop offset="100%" stop-color="#D8210F"/>
          </radialGradient>
          <radialGradient id="ballFill" cx="38%" cy="30%" r="75%">
            <stop offset="0%" stop-color="#3A1D16" stop-opacity="0.55"/>
            <stop offset="65%" stop-color="#1A0F0C" stop-opacity="0.4"/>
            <stop offset="100%" stop-color="#0D0605" stop-opacity="0.15"/>
          </radialGradient>
          <linearGradient id="ballRim" x1="20%" y1="0%" x2="80%" y2="100%">
            <stop offset="0%" stop-color="#FFC199" stop-opacity="0.9"/>
            <stop offset="45%" stop-color="#E8291B" stop-opacity="0.35"/>
            <stop offset="100%" stop-color="#4A2C24" stop-opacity="0.6"/>
          </linearGradient>
          <radialGradient id="ballShine" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.55"/>
            <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
          </radialGradient>
          <filter id="softGlow" x="-80%" y="-80%" width="260%" height="260%">
            <feGaussianBlur stdDeviation="2.6" result="blur"/>
            <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
          </filter>
          <filter id="shadowBlur" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="6"/>
          </filter>
          <filter id="coreGlow" x="-140%" y="-140%" width="380%" height="380%">
            <feGaussianBlur stdDeviation="6" result="blur"/>
            <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
          </filter>
        </defs>

        <circle class="halo1" cx="150" cy="150" r="120" fill="url(#haloG1)"/>
        <circle class="halo2" cx="150" cy="150" r="85" fill="url(#haloG2)"/>

        <ellipse cx="150" cy="252" rx="76" ry="12" fill="#000000" opacity="0.4" filter="url(#shadowBlur)"/>

        <circle cx="150" cy="150" r="128" fill="url(#ballFill)"/>
        <circle cx="150" cy="150" r="128" fill="none" stroke="url(#ballRim)" stroke-width="1.4"/>
        <ellipse cx="112" cy="98" rx="46" ry="30" fill="url(#ballShine)" opacity="0.8"/>

        <ellipse class="orbit-x" cx="150" cy="150" rx="122" ry="48" fill="none" stroke="#4A2C24" stroke-width="1" opacity="0.55"/>
        <ellipse class="orbit-y" cx="150" cy="150" rx="48" ry="122" fill="none" stroke="#4A2C24" stroke-width="1" opacity="0.4"/>

        <g filter="url(#softGlow)">
          <line x1="150" y1="150" x2="150" y2="72" stroke="#E8291B" stroke-width="1" opacity="0.5"/>
          <line x1="150" y1="150" x2="150" y2="228" stroke="#E8291B" stroke-width="1" opacity="0.5"/>
          <line x1="150" y1="150" x2="98" y2="121" stroke="#E8291B" stroke-width="1" opacity="0.55"/>
          <line x1="150" y1="150" x2="202" y2="121" stroke="#E8291B" stroke-width="1" opacity="0.55"/>
          <line x1="150" y1="150" x2="98" y2="179" stroke="#E8291B" stroke-width="1" opacity="0.55"/>
          <line x1="150" y1="150" x2="202" y2="179" stroke="#E8291B" stroke-width="1" opacity="0.55"/>
          <line x1="150" y1="72" x2="98" y2="121" stroke="#F2A838" stroke-width="0.6" opacity="0.35"/>
          <line x1="150" y1="72" x2="202" y2="121" stroke="#F2A838" stroke-width="0.6" opacity="0.35"/>
          <line x1="98" y1="121" x2="98" y2="179" stroke="#F2A838" stroke-width="0.6" opacity="0.35"/>
          <line x1="202" y1="121" x2="202" y2="179" stroke="#F2A838" stroke-width="0.6" opacity="0.35"/>
          <line x1="98" y1="179" x2="150" y2="228" stroke="#F2A838" stroke-width="0.6" opacity="0.35"/>
          <line x1="202" y1="179" x2="150" y2="228" stroke="#F2A838" stroke-width="0.6" opacity="0.35"/>

          <circle class="node-a" cx="150" cy="72" r="8" fill="rgba(244,197,66,0.1)" stroke="#F4C542" stroke-width="2.5"/>
          <circle class="node-b" cx="98" cy="121" r="11" fill="url(#ndG)" stroke="#FF9466" stroke-width="0.75" stroke-opacity="0.6"/>
          <circle class="node-a" cx="202" cy="121" r="11" fill="url(#ndG)" stroke="#FF9466" stroke-width="0.75" stroke-opacity="0.6"/>
          <circle class="node-b" cx="98" cy="179" r="11" fill="url(#ndG)" stroke="#FF9466" stroke-width="0.75" stroke-opacity="0.6"/>
          <circle class="node-a" cx="202" cy="179" r="11" fill="url(#ndG)" stroke="#FF9466" stroke-width="0.75" stroke-opacity="0.6"/>
          <circle class="node-b" cx="150" cy="228" r="8" fill="rgba(244,197,66,0.1)" stroke="#F4C542" stroke-width="2.5"/>

          <circle class="core-ring" cx="150" cy="150" r="25" fill="none" stroke="#F4C542" stroke-width="1" opacity="0.4"/>
          <circle class="core-node" cx="150" cy="150" r="19" fill="url(#coreG)" filter="url(#coreGlow)"/>
        </g>
      </svg>
    </div>
  </main>


  <section class="block" aria-labelledby="path-heading">
    <div class="block-head-row">
      <div>
        <h2 id="path-heading" class="fancy-heading">Your path, step by step</h2>
      </div>
      <a href="path.php" class="view-all">View all paths </a>
    </div>
    <div class="path-grid" id="path-grid">
      <?php if ($etapes): ?>
        <?php foreach ($etapes as $index => $e):
          $stageName = (string) ($e['name'] ?? 'Learning Path');
          $stageDescription = (string) ($e['description'] ?? '');
          $stageColor = safeStageColor($e['color'] ?? null);
          $stageIcon = safeStageIcon($e['icon'] ?? null);
          $stageSlug = (string) ($e['slug'] ?? '');
        ?>
        <a href="path.php<?= $stageSlug !== '' ? '?stage=' . rawurlencode($stageSlug) : '' ?>"
           class="path-card reveal"
           style="--card-accent:<?= htmlspecialchars($stageColor, ENT_QUOTES, 'UTF-8') ?>;text-decoration:none;display:block"
           data-search="<?= htmlspecialchars(mb_strtolower($stageName . ' ' . $stageDescription), ENT_QUOTES, 'UTF-8') ?>">
          <div class="top-row">
            <span class="num"><?= htmlspecialchars(sprintf('%02d', $index + 1), ENT_QUOTES, 'UTF-8') ?></span>
            <div class="card-icon"><i class="fa-solid <?= htmlspecialchars($stageIcon, ENT_QUOTES, 'UTF-8') ?>"></i></div>
          </div>
          <h3><?= htmlspecialchars($stageName, ENT_QUOTES, 'UTF-8') ?></h3>
          <p><?= htmlspecialchars($stageDescription, ENT_QUOTES, 'UTF-8') ?></p>
        </a>
        <?php endforeach; ?>
      <?php else: ?>
        <div class="path-card" style="--card-accent:#E8291B">
          <div class="top-row"><span class="num"></span><div class="card-icon"><i class="fa-solid fa-layer-group"></i></div></div>
          <h3>No learning paths yet</h3>
          <p>Learning paths will appear here when they are published.</p>
        </div>
      <?php endif; ?>
    </div>
    <p id="search-status" aria-live="polite"></p>
  </section>

  <section class="block" aria-labelledby="assessment-heading">
    <div class="block-head">
      <div class="eyebrow">Challenges & Assessments</div>
      <h2 id="assessment-heading">Test your skills, compete, and grow</h2>
      <p>Weekly challenges push your limits. Stage-level assessments validate your mastery.</p>
    </div>
    <div class="path-grid">
      <a href="challenges.php" class="path-card reveal" style="--card-accent:#E8291B;text-decoration:none;display:block">
        <div class="top-row"><div class="card-icon"><i class="fa-solid fa-bullseye"></i></div></div>
        <h3>Challenges</h3>
        <p>Published challenges available for learners to solve and compete in.</p>
      </a>
      <a href="assessments.php" class="path-card reveal" style="--card-accent:#E8291B;text-decoration:none;display:block">
        <div class="top-row"><div class="card-icon"><i class="fa-solid fa-medal"></i></div></div>
        <h3>Assessments</h3>
        <p>Stage-level evaluations available to validate your skills.</p>
      </a>
      <a href="leaderboard.php" class="path-card reveal" style="--card-accent:#E8291B;text-decoration:none;display:block">
        <div class="top-row"><div class="card-icon"><i class="fa-solid fa-ranking-star"></i></div></div>
        <h3>Leaderboard</h3>
        <p>See the active learner community and compare your achievements.</p>
      </a>
      <a href="quizzes.php" class="path-card reveal" style="--card-accent:#E8291B;text-decoration:none;display:block">
        <div class="top-row"><div class="card-icon"><i class="fa-solid fa-circle-question"></i></div></div>
        <h3>Quizzes</h3>
        <p>Published quizzes available to practice and test your knowledge after every Module.</p>
      </a>
    </div>
  </section>

  <section class="block" aria-labelledby="lesson-heading">
    <div class="block-head">
      <div class="eyebrow">How a lesson works</div>
      <h2 id="lesson-heading">Learn by doing. Instant coding.</h2>
      <p>Every lesson follows the same shape, so you always know what's next.</p>
    </div>
    <div class="steps-row">
      <div class="step reveal"><div class="step-icon">1</div><h4>Explanation</h4><p>A short, plain-language walkthrough of the idea.</p></div>
      <div class="step reveal"><div class="step-icon">2</div><h4>Example</h4><p>See the idea used in real code.</p></div>
      <div class="step reveal"><div class="step-icon">3</div><h4>Practice</h4><p>Write and run your own code, transform your knowledge into actions</p></div>
      <div class="step reveal"><div class="step-icon">4</div><h4>Question</h4><p>A quick check before you move on.</p></div>
    </div>
  </section>

  <div style="padding:4rem 0">
    <div style="height:2px;background:#FF8C00;width:50px;margin:0 auto 1.5rem;"></div>
    <div style="height:1px;background:#4A2C24;width:100%;"></div>
  </div>

  <section class="block" aria-labelledby="sponsor-heading" style="text-align:center">
    <div style="margin:0 auto 1.5rem">
      <div style="font-size:2rem;color:#F4C542;margin-bottom:0.8rem"><i class="fa-solid fa-handshake"></i></div>
      <div class="eyebrow" style="color:#F4C542;font-weight:800;font-size:0.8rem;margin-bottom:0.5rem">Sponsoring</div>
      <h2 id="sponsor-heading" style="font-family:'Syne',sans-serif;font-weight:800;font-size:1.4rem;color:#F4F6FB;margin-bottom:0.8rem">Support the next generation of tech talent.</h2>
    </div>
    <a href="#contact" class="btn-yellow sponsor-btn" style="width:auto;display:inline-block;padding:0.9rem 2.5rem;margin-top:1rem;text-decoration:none">Sponsor DELMX</a>
  </section>

  <section id="contact" class="block contact-block" aria-labelledby="contact-heading">
    <div class="block-head">
      <div class="eyebrow">Contact</div>
      <h2 id="contact-heading">Get in touch</h2>
      <p>Got a question or an idea? We'd love to hear from you.</p>
    </div>

    <div class="contact-grid">
      <form class="contact-form" method="POST" action="contact.php">
        <input type="text" name="nom" placeholder="Your Name" required>
        <input type="email" name="email" placeholder="Your Email" required>
        <textarea name="message" placeholder="Your Message" required></textarea>
        <button type="submit" class="btn-send">
          <svg width="15" height="15" viewBox="0 0 20 20" fill="none"><path d="M2 10l16-7-6 16-3-6-7-3z" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/></svg>
          Send Message
        </button>
      </form>

      <div class="contact-col">
        <div class="info-card">
          <div class="info-icon"><i class="fa-solid fa-envelope"></i></div>
          <div><h4>Email</h4><p>delmx@gmail.com</p></div>
        </div>
        <div class="info-card">
          <div class="info-icon"><i class="fa-solid fa-location-dot"></i></div>
          <div><h4>Location</h4><p>Nouakchott, Mauritania</p></div>
        </div>
        <div class="follow-card">
          <h4>Follow us</h4>
          <div class="follow-icons">
            <a href="#" aria-label="Facebook"><i class="fa-brands fa-facebook-f"></i></a>
            <a href="https://www.instagram.com/del_xm" aria-label="Instagram"><i class="fa-brands fa-instagram"></i></a>
            <a href="https://www.discord.com/delmx" aria-label="Discord"><i class="fa-brands fa-discord"></i></a>
            <a href="https://https://chat.whatsapp.com/GYqNXTueSXpHZP3HRpheb4" aria-label="WhatsApp"><i class="fa-brands fa-whatsapp"></i></a>
            <a href="https://www.tiktok.com/delmx_" aria-label="TikTok"><i class="fa-brands fa-tiktok"></i></a>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="block" style="text-align:center">
    <h2 class="fancy-heading" style="font-size:1.9rem;margin-bottom:1.2rem">Ready to start building?</h2>
    <a href="path.php" class="btn-primary" style="width:auto;display:inline-block;padding:0.9rem 2rem">Start Learning </a>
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
  // ---- Sticky topbar: subtle shadow once the page has scrolled ----
  var topbar = document.querySelector('.topbar');
  if (topbar) {
    window.addEventListener('scroll', function () {
      topbar.classList.toggle('scrolled', window.scrollY > 8);
    }, { passive: true });
  }

  // ---- Menu mobile (sidebar en tiroir) ----
  var sidebar = document.getElementById('sidebar');

  // ---- Garder la position de scroll de la sidebar d'une page ÃÂÃÂ  l'autre ----
  var scrollSauvegarde = sessionStorage.getItem('sidebarScrollTop');
  if (sidebar) {
    if (scrollSauvegarde !== null) sidebar.scrollTop = parseInt(scrollSauvegarde, 10);
    sidebar.addEventListener('scroll', function () {
      sessionStorage.setItem('sidebarScrollTop', sidebar.scrollTop);
    });
  }
  var overlay = document.getElementById('sb-overlay');
  var menuBtn = document.getElementById('menu-btn');
  var closeBtn = document.getElementById('sb-close');

  function openMenu() {
    if (!sidebar) return;
    sidebar.classList.add('open');
    if (overlay) overlay.classList.add('open');
    if (menuBtn) menuBtn.setAttribute('aria-expanded', 'true');
  }
  function closeMenu() {
    if (!sidebar) return;
    sidebar.classList.remove('open');
    if (overlay) overlay.classList.remove('open');
    if (menuBtn) menuBtn.setAttribute('aria-expanded', 'false');
  }
  if (menuBtn) menuBtn.addEventListener('click', openMenu);
  if (closeBtn) closeBtn.addEventListener('click', closeMenu);
  if (overlay) overlay.addEventListener('click', closeMenu);
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeMenu();
  });

  // ---- ÃÂÃÂtat actif persistant pour "Contact" dans la barre de navigation ----
  // ---- Recherche en direct sur les cartes du parcours ----
  var input = document.getElementById('search-input');
  var cards = document.querySelectorAll('.path-card');
  var status = document.getElementById('search-status');

  if (input) {
    input.addEventListener('input', function () {
      var q = input.value.trim().toLowerCase();
      var visibles = 0;
      cards.forEach(function (card) {
        var match = q === '' || card.dataset.search.indexOf(q) !== -1;
        card.classList.toggle('filtered-out', !match);
        if (match) visibles++;
      });
      if (status) status.textContent = q === '' ? '' : (visibles + ' of ' + cards.length + ' stages match "' + q + '"');
    });
  }

  // ---- Barres de progression animÃÂÃÂ©es + apparition au dÃÂÃÂ©filement ----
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

  // ---- Theme Toggle (Dark/Light Mode) ----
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
})();
</script>

</body>
</html>