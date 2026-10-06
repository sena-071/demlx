<?php
session_start();

// ─── Require authentication ───────────────────────────────────────────────
require_once __DIR__ . '/config/database.php';
require_once __DIR__ . '/includes/auth.php';
require_authentication();

// TODO: require_once 'db.php'; — aucune connexion réelle pour le moment.
// Cette page n'est PAS connectée à une base de données : toutes les données
// ci-dessous sont des données de démonstration pour l'interface, clairement
// structurées pour être remplacées par de vraies requêtes PHP/MySQL plus tard.
if (!isset($pdo)) { $pdo = null; }

const CATEGORIES = ['Data Engineering', 'Machine Learning', 'MLOps', 'SQL', 'Python', 'General'];
const PERIODS = ['week' => 'This Week', 'month' => 'This Month', 'all' => 'All Time'];

function categoryColor(string $categorie): string {
    $map = [
        'General' => '#E8291B', 'Python' => '#F2A838', 'SQL' => '#4C8EF7',
        'Data Engineering' => '#4C8EF7', 'Machine Learning' => '#A466E8', 'MLOps' => '#2FBF9F',
    ];
    return $map[$categorie] ?? '#E8291B';
}

// ─────────────────────────────────────────────────────────────────────────
// Achievement Level — indépendant du Rank.
// Le Rank dépend de la position relative d'un utilisateur parmi les autres ;
// l'Achievement Level dépend uniquement de son XP total, contre des paliers
// fixes. Un utilisateur peut être Rank #1 en étant "Explorer" si personne
// n'a encore atteint un tier supérieur.
// Cette table est la SOURCE OF TRUTH pour tout le site : Leaderboard, Top 3,
// profile.php?achievements, et tout futur affichage de niveau doivent tous
// appeler getAchievementLevel() plutôt que de dupliquer cette logique.
// TODO: dès que les points sont calculés en base, ces seuils restent les
// mêmes — seule la source du XP change (table `challenge_completions`).
// ─────────────────────────────────────────────────────────────────────────
const ACHIEVEMENT_TIERS = [
    ['key' => 'novice',     'label' => 'Novice',     'min_xp' => 0,   'color' => '#8A6157', 'icon' => 'fa-seedling',      'desc' => 'Just getting started'],
    ['key' => 'apprentice', 'label' => 'Apprentice', 'min_xp' => 30,  'color' => '#4C8EF7', 'icon' => 'fa-book',          'desc' => 'Building the fundamentals'],
    ['key' => 'explorer',   'label' => 'Explorer',   'min_xp' => 80,  'color' => '#2FBF9F', 'icon' => 'fa-compass',       'desc' => 'Exploring new skills'],
    ['key' => 'builder',    'label' => 'Builder',    'min_xp' => 150, 'color' => '#A466E8', 'icon' => 'fa-hammer',        'desc' => 'Turning knowledge into practice'],
    ['key' => 'engineer',   'label' => 'Engineer',   'min_xp' => 300, 'color' => '#F2A838', 'icon' => 'fa-gear',          'desc' => 'Solving real technical challenges'],
    ['key' => 'elite',      'label' => 'Elite',      'min_xp' => 500, 'color' => '#F4C542', 'icon' => 'fa-crown',         'desc' => 'Mastering challenges and building with confidence'],
];

/**
 * Achievement Level correspondant à un montant de XP donné — fonction
 * centrale unique, à réutiliser partout où un niveau doit s'afficher.
 */
function getAchievementLevel(int $xp): array {
    $tier = ACHIEVEMENT_TIERS[0];
    foreach (ACHIEVEMENT_TIERS as $t) {
        if ($xp >= $t['min_xp']) { $tier = $t; }
    }
    return $tier;
}

/** Le palier suivant, ou null si déjà au sommet. */
function getNextTier(array $tierActuel): ?array {
    $idx = array_search($tierActuel['key'], array_column(ACHIEVEMENT_TIERS, 'key'), true);
    return ACHIEVEMENT_TIERS[$idx + 1] ?? null;
}

/** "1st", "2nd", "3rd", "4th"... — utilisé pour les libellés du podium. */
function ordinalLabel(int $n): string {
    if (in_array($n % 100, [11, 12, 13], true)) return $n . 'th';
    return $n . match ($n % 10) { 1 => 'st', 2 => 'nd', 3 => 'rd', default => 'th' };
}

/** Icône + couleur pour une tendance de classement (delta positif = monte). */
function trendIndicator(int $delta): array {
    if ($delta > 0) return ['icon' => 'fa-arrow-trend-up',   'color' => 'var(--teal)',    'text' => '+' . $delta];
    if ($delta < 0) return ['icon' => 'fa-arrow-trend-down', 'color' => 'var(--red)',     'text' => (string) $delta];
    return ['icon' => 'fa-minus', 'color' => 'var(--muted-2)', 'text' => '—'];
}

/**
 * Classement communautaire — Global Leaderboard, basé sur le XP total.
 * Les utilisateurs sont comparables même s'ils ont résolu des Challenges de
 * catégories différentes ; la catégorie affichée est simplement leur piste
 * la plus active.
 *
 * TODO structure DB future :
 *   users(user_id, username), challenge_completions(user_id, challenge_id,
 *   category_id, points, completed_at)
 *   Rank réel = ORDER BY SUM(points) DESC ; Achievement = calculé depuis XP ;
 *   'trend' = comparaison du rang actuel vs. un instantané précédent (ex:
 *   snapshot hebdomadaire) ; 'last_active' = MAX(completed_at).
 *
 * AUCUNE base de données n'est connectée ici : ce jeu de données est fictif,
 * uniquement pour habiller l'interface, et ne doit jamais être présenté
 * comme un classement réel une fois branché à de vraies données.
 */
function getLeaderboard(?PDO $pdo, string $period, string $category): array {
    if ($pdo) {
        // TODO: SELECT user_id, username, top_category, SUM(points) AS points,
        //       COUNT(*) AS completed, MAX(completed_at) AS last_active
        //       FROM challenge_completions ... WHERE completed_at >= :depuis [AND category_id = :cat]
        //       GROUP BY user_id ORDER BY points DESC
        return [];
    }
    $tous = [
        ['name' => 'Ahmed',   'category' => 'Data Engineering', 'points' => 420, 'completed' => 14, 'last_active' => '2h ago',  'trend' => 1,  'last_challenge' => 'Data Pipeline Crisis'],
        ['name' => 'Sara',    'category' => 'Machine Learning', 'points' => 380, 'completed' => 12, 'last_active' => '5h ago',  'trend' => -1, 'last_challenge' => 'The Prediction Challenge'],
        ['name' => 'Mohamed', 'category' => 'SQL',              'points' => 315, 'completed' => 10, 'last_active' => '1d ago',  'trend' => 2,  'last_challenge' => 'SQL Challenge #07'],
        ['name' => 'Lina',    'category' => 'MLOps',            'points' => 290, 'completed' => 9,  'last_active' => '3h ago',  'trend' => 0,  'last_challenge' => 'Model Monitoring Setup'],
        ['name' => 'Omar',    'category' => 'Data Engineering', 'points' => 260, 'completed' => 8,  'last_active' => '1d ago',  'trend' => -1, 'last_challenge' => 'Data Engineering Challenge #09'],
        ['name' => 'Habiba',  'category' => 'Python',           'points' => 210, 'completed' => 7,  'last_active' => '6h ago',  'trend' => 3,  'last_challenge' => 'Python Challenge #12'],
        ['name' => 'Karim',   'category' => 'Python',           'points' => 180, 'completed' => 6,  'last_active' => '2d ago',  'trend' => 0,  'last_challenge' => 'Python Challenge #12'],
        ['name' => 'Youssef', 'category' => 'SQL',              'points' => 150, 'completed' => 5,  'last_active' => '4h ago',  'trend' => 1,  'last_challenge' => 'SQL Challenge #07'],
        ['name' => 'Nour',    'category' => 'Machine Learning', 'points' => 130, 'completed' => 5,  'last_active' => '3d ago',  'trend' => -2, 'last_challenge' => 'The Prediction Challenge'],
        ['name' => 'Fatima',  'category' => 'Data Engineering', 'points' => 110, 'completed' => 4,  'last_active' => '1d ago',  'trend' => 1,  'last_challenge' => 'Data Pipeline Crisis'],
        ['name' => 'Rachid',  'category' => 'MLOps',            'points' => 95,  'completed' => 3,  'last_active' => '5d ago',  'trend' => 0,  'last_challenge' => 'Model Monitoring Setup'],
        ['name' => 'Amina',   'category' => 'General',          'points' => 70,  'completed' => 3,  'last_active' => '2d ago',  'trend' => -1, 'last_challenge' => null],
        ['name' => 'Zineb',   'category' => 'General',          'points' => 25,  'completed' => 1,  'last_active' => '6d ago',  'trend' => 0,  'last_challenge' => null],
    ];

    if ($category !== 'All') {
        $tous = array_values(array_filter($tous, fn($u) => $u['category'] === $category));
    }
    // TODO: 'month' / 'week' filtreront réellement une fois les dates de complétion disponibles.
    usort($tous, fn($a, $b) => $b['points'] <=> $a['points']);
    foreach ($tous as $i => &$u) { $u['rank'] = $i + 1; }
    unset($u);
    return $tous;
}

/**
 * Position + XP de l'utilisateur connecté, plus le mouvement de rang et
 * l'écart de XP jusqu'à la position suivante. Retourne null tant qu'aucune
 * vraie progression n'existe (pas de PDO / pas d'eleve_id) — jamais de
 * chiffres inventés pour l'utilisateur lui-même.
 * TODO structure DB future : rank/points calculés pour cet eleve_id, et
 * xp_to_next = points du classé juste au-dessus - points de l'utilisateur.
 */
function getUserRank(?PDO $pdo, ?int $eleve_id): ?array {
    if (!$pdo || !$eleve_id) return null;
    return null; // TODO: SELECT rank, points, rank_change, xp_to_next réels une fois la BDD connectée.
}

// TODO: remettre les filtres période/catégorie (via $_GET) une fois que de
// vraies données horodatées existeront ; pour l'instant un seul classement.
$classement = getLeaderboard($pdo, 'all', 'All');
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Leaderboard — DELMX Community</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@500;700;800&family=Inter:wght@400;500;600&family=Space+Mono:wght@700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
<style>
  :root {
    --bg-1: #160705; --bg-2: #0D0605; --sidebar-bg: #120807;
    --ink: #F5E9E5; --ink-white: #F4F6FB; --muted: #B08076; --muted-2: #8A6157; --border: #4A2C24;
    --red: #E8291B; --amber: #F2A838; --gold: #F4C542; --purple: #A466E8; --blue: #4C8EF7; --teal: #2FBF9F;
    --radius: 14px; --radius-sm: 9px; --sidebar-w: 214px; --control-h: 2.6rem;
    --glass-bg: rgba(255,255,255,0.035); --glass-border: rgba(255,255,255,0.08);
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html { scrollbar-width: none; -ms-overflow-style: none; scroll-behavior: smooth; }
  html::-webkit-scrollbar { display: none; }
  body {
    font-family: 'Inter', sans-serif; color: var(--ink); background-color: var(--bg-2); min-height: 100vh; overflow-x: hidden;
  }
  a { color: inherit; }

  /* ---------- Glass card base — reusable ---------- */
  .glass-card {
    background: var(--glass-bg); border: 1px solid var(--glass-border); border-radius: var(--radius); -webkit- }
  .glass-hoverable { transition: transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease, background 0.5s ease; }
  .glass-hoverable:hover {
    background: rgba(255,255,255,0.055); transform: translateY(-3px);
    box-shadow: 0 14px 30px rgba(0,0,0,0.35), 0 0 20px color-mix(in srgb, var(--card-accent, var(--gold)) 20%, transparent);
    border-color: color-mix(in srgb, var(--card-accent, var(--gold)) 45%, var(--glass-border));
  }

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

  .pg-breadcrumb { font-size: 0.74rem; color: var(--muted-2); margin-bottom: 0.5rem; }
  .pg-breadcrumb a { text-decoration: none; color: var(--muted-2); }
  .pg-breadcrumb a:hover { color: var(--gold); }
  .pg-breadcrumb .sep { margin: 0 0.35rem; color: var(--border); }
  .pg-breadcrumb .current { color: var(--amber); }
  .pg-head { margin-bottom: 0.4rem; max-width: 640px; }
  .pg-head h1 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.85rem; margin-bottom: 0.5rem; display: inline-block;
    background: linear-gradient(90deg, var(--ink-white), var(--gold) 55%, var(--purple));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .pg-head p { color: var(--muted-2); font-size: 0.9rem; line-height: 1.6; }
  .pg-head p.lede { color: var(--ink); font-weight: 600; font-size: 0.95rem; margin-bottom: 0.2rem; }

  /* ---------- Reusable: Achievement level — plain text + icon, no badge box ---------- */
  .lb-tier-badge {
    display: inline-flex; align-items: center; gap: 0.35rem; font-size: 0.78rem; font-weight: 700;
    color: var(--tier-color, var(--gold)); white-space: nowrap;
  }
  .lb-tier-badge i { font-size: 0.75rem; }

  /* ---------- Reusable: Trend indicator ---------- */
  .lb-trend { display: inline-flex; align-items: center; gap: 0.3rem; font-family: 'Space Mono', monospace; font-size: 0.72rem; font-weight: 700; }
  .lb-trend i { font-size: 0.7rem; }

  section.lb-block { max-width: 920px; margin-top: 2.6rem; }
  .lb-empty { text-align: center; padding: 1.9rem 1.4rem; }
  .lb-empty .lb-empty-icon { width: 46px; height: 46px; border-radius: 50%; margin: 0 auto 0.9rem; background: rgba(244,197,66,0.12); color: var(--gold); display: flex; align-items: center; justify-content: center; font-size: 1.05rem; }
  .lb-empty h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.98rem; color: var(--ink-white); margin-bottom: 0.4rem; }
  .lb-empty p { font-size: 0.82rem; color: var(--muted-2); margin-bottom: 1.1rem; }

  /* ---------- Achievement Path ---------- */
  .lb-path-card { padding: 1.6rem 1.7rem; }
  .lb-path-head { margin-bottom: 1.4rem; }
  .lb-path-head h2 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.05rem; color: var(--ink-white); margin-bottom: 0.35rem; }
  .lb-path-head p { font-size: 0.82rem; color: var(--muted-2); }
  .lb-path { display: flex; align-items: flex-start; position: relative; }
  .lb-path::before {
    content: ""; position: absolute; top: 22px; left: 10%; right: 10%; height: 2px;
    background: linear-gradient(90deg, var(--muted-2), var(--blue), var(--purple), var(--amber), var(--gold));
    opacity: 0.35; z-index: 0;
  }
  .lb-path-step { flex: 1; text-align: center; position: relative; z-index: 1; }
  .lb-path-icon {
    width: 44px; height: 44px; border-radius: 50%; margin: 0 auto 0.7rem;
    background: var(--bg-1); border: 2px solid var(--tier-color, var(--border));
    color: var(--tier-color, var(--muted-2)); display: flex; align-items: center; justify-content: center; font-size: 1rem;
  }
  .lb-path-label { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.76rem; color: var(--ink); }
  .lb-path-xp { font-family: 'Space Mono', monospace; font-size: 0.65rem; color: var(--muted-2); margin-top: 0.2rem; }

  /* ---------- Podium ---------- */
  .lb-block-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 1.2rem; }
  .lb-block-head h2 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.1rem; color: var(--ink-white); }
  .lb-block-head span { font-size: 0.8rem; color: var(--muted-2); }

  .lb-podium { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 0.8rem; align-items: end; }
  .lb-podium-card { padding: 1.4rem 1rem; text-align: center; position: relative; }
  .lb-podium-card.rank-1 { padding-top: 1.9rem; padding-bottom: 1.8rem; border-color: color-mix(in srgb, var(--gold) 40%, var(--glass-border)); box-shadow: 0 0 26px rgba(244,197,66,0.14); order: 2; }
  .lb-podium-card.rank-2 { order: 1; }
  .lb-podium-card.rank-3 { order: 3; }
  .lb-medal {
    position: absolute; top: -5px; left: -5px; z-index: 2;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    width: 28px; height: 28px; border-radius: 50%;
    background: var(--rank-color, var(--gold)); color: #1A0906;
    font-family: 'Space Mono', monospace; font-weight: 800; font-size: 0.52rem; line-height: 1;
    box-shadow: 0 3px 9px rgba(0,0,0,0.4);
  }
  .lb-medal i { font-size: 0.52rem; margin-bottom: 1px; }
  .lb-podium-card.rank-1 .lb-medal { width: 32px; height: 32px; font-size: 0.56rem; box-shadow: 0 3px 9px rgba(0,0,0,0.4), 0 0 13px rgba(244,197,66,0.55); }
  .lb-podium-avatar-wrap { position: relative; width: 68px; margin: 0 auto 0.7rem; }
  .lb-podium-card.rank-1 .lb-podium-avatar-wrap { width: 78px; }
  .lb-podium-avatar { width: 68px; height: 68px; border-radius: 50%; background: linear-gradient(145deg, #FF9466, var(--red)); display: flex; align-items: center; justify-content: center; font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.4rem; color: #1A0906; }
  .lb-podium-card.rank-1 .lb-podium-avatar { width: 78px; height: 78px; font-size: 1.6rem; box-shadow: 0 0 0 3px var(--gold), 0 0 20px rgba(244,197,66,0.45); }
  .lb-podium-card h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.98rem; color: var(--ink-white); margin-bottom: 0.5rem; }
  .lb-podium-card .lb-title-text { display: block; margin-bottom: 0.7rem; font-size: 0.82rem; }
  .lb-podium-points { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.3rem; color: var(--gold); }
  .lb-podium-points span { display: block; font-family: 'Inter', sans-serif; font-weight: 400; font-size: 0.66rem; color: var(--muted-2); text-transform: uppercase; letter-spacing: 0.05em; margin-top: 0.2rem; }

  /* ---------- Full list ---------- */
  .lb-list-card { padding: 0.4rem 1.3rem; }
  .lb-cols {
    display: grid; grid-template-columns: 50px 1.5fr 1fr 0.55fr 0.65fr 0.55fr;
    align-items: center; gap: 0.9rem;
  }
  .lb-col-head {
    padding: 0.7rem 0; border-bottom: 1px solid var(--glass-border);
    font-size: 0.66rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted-2);
    white-space: nowrap;
  }
  .lb-col-head i { margin-right: 0.3rem; opacity: 0.7; }
  .lb-col-head.num { text-align: right; }
  .lb-col-head.mid { text-align: center; }
  .lb-row { padding: 0.85rem 0; border-bottom: 1px solid var(--glass-border); border-radius: 6px; transition: background 0.3s ease; }
  .lb-row:last-child { border-bottom: none; }
  .lb-row.is-you { background: rgba(244,197,66,0.055); margin: 0 -0.6rem; padding-left: 0.6rem; padding-right: 0.6rem; }
  .lb-rank { font-family: 'Space Mono', monospace; font-weight: 700; font-size: 0.9rem; color: var(--muted-2); white-space: nowrap; }
  .lb-user-cell { display: flex; align-items: center; gap: 0.7rem; min-width: 0; }
  .lb-avatar { width: 34px; height: 34px; border-radius: 50%; flex-shrink: 0; background: linear-gradient(145deg, #FF9466, var(--red)); display: flex; align-items: center; justify-content: center; font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.8rem; color: #1A0906; }
  .lb-name { font-size: 0.87rem; color: var(--ink); font-weight: 600; }
  .lb-you-tag { font-size: 0.62rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: var(--gold); margin-left: 0.4rem; }
  .lb-title-text { font-size: 0.8rem; font-weight: 600; }
  .lb-cell-challenges { font-family: 'Space Mono', monospace; font-size: 0.9rem; font-weight: 700; color: var(--ink); text-align: center; }
  .lb-points { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.9rem; color: var(--gold); white-space: nowrap; text-align: right; }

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

  @media (max-width: 760px) { .footer-grid { grid-template-columns: 1fr 1fr; } .footer-brand-col { grid-column: 1 / -1; } }
  @media (max-width: 700px) {
    aside.sidebar { transform: translateX(-100%); } aside.sidebar.open { transform: translateX(0); }
    .sb-close { display: block; } .sb-overlay.open { display: block; }
    .main-shell { margin-left: 0; } .menu-btn { display: inline-flex; align-items: center; justify-content: center; }
  }
  @media (max-width: 980px) {
    .top-links { display: none; }
    .lb-cols { grid-template-columns: 40px 1.3fr 0.85fr 0.55fr 0.65fr; }
    .lb-col-head:last-child, .lb-cols > *:last-child { display: none; } /* Change */
  }
  @media (max-width: 760px) {
    .lb-path-label { font-size: 0.66rem; }
    .lb-path-xp { display: none; }
  }
  @media (max-width: 700px) {
    .lb-podium { grid-template-columns: 1fr; }
    .lb-podium-card.rank-1, .lb-podium-card.rank-2, .lb-podium-card.rank-3 { order: 0; }
    .lb-cols { grid-template-columns: 34px 1.4fr 0.7fr; }
    .lb-col-head:nth-child(3), .lb-cols > *:nth-child(3) { display: none; } /* Level */
    .lb-path-icon { width: 34px; height: 34px; font-size: 0.8rem; }
    .lb-path::before { top: 17px; }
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
      <a href="challenges.php" class="sb-link"><i class="fa-solid fa-bolt ic"></i>Challenges</a>
      <a href="leaderboard.php" class="sb-link active"><i class="fa-solid fa-arrow-trend-up ic"></i>Leaderboard</a>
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

<div class="pg-breadcrumb"><a href="overview.php">Community</a> <span class="sep">→</span> <span class="current">Leaderboard</span></div>
  <div class="pg-head">
    <h1>The Rank Board</h1>
    <p class="lede">Learn. Build. Compete. Rise.</p>
    <p>Earn XP through Community Challenges and climb the ranks.</p>
  </div>

  <!-- ========== Achievement Path ========== -->
  <section class="lb-block">
    <div class="glass-card lb-path-card">
      <div class="lb-path-head">
        <h2>Your Path to Elite</h2>
        <p>Rank is your position among others. Achievement Level is about your own XP — and it only goes up.</p>
      </div>
      <div class="lb-path">
        <?php foreach (ACHIEVEMENT_TIERS as $tier): ?>
        <div class="lb-path-step">
          <div class="lb-path-icon" style="--tier-color:<?= htmlspecialchars($tier['color']) ?>"><i class="fa-solid <?= htmlspecialchars($tier['icon']) ?>"></i></div>
          <div class="lb-path-label"><?= htmlspecialchars($tier['label']) ?></div>
          <div class="lb-path-xp"><?= (int) $tier['min_xp'] ?>+ XP</div>
        </div>
        <?php endforeach; ?>
      </div>
    </div>
  </section>

  <?php if (empty($classement)): ?>
    <section class="lb-block">
      <div class="glass-card lb-empty">
        <div class="lb-empty-icon"><i class="fa-solid fa-mountain"></i></div>
        <h3>Your climb starts here.</h3>
        <p>Complete your first Community Challenge, earn XP, and start climbing the ranks.</p>
        <a href="challenges.php" class="btn-primary">Explore Challenges →</a>
      </div>
    </section>
  <?php else:
    $podium = array_slice($classement, 0, 3);
    $reste  = array_slice($classement, 3);
    $rank_colors = [1 => 'var(--gold)', 2 => '#D5D9E0', 3 => '#C98A4B'];
  ?>

    <!-- ========== Top 3 — separate podium, Level + XP only ========== -->
    <?php if (!empty($podium)): ?>
    <section class="lb-block">
      <div class="lb-block-head"><h2>Top 3</h2></div>
      <div class="lb-podium">
        <?php foreach ($podium as $p):
          $rc = $rank_colors[$p['rank']] ?? 'var(--gold)';
          $niveau = getAchievementLevel((int) $p['points']);
        ?>
        <div class="glass-card glass-hoverable lb-podium-card rank-<?= (int) $p['rank'] ?>" style="--rank-color:<?= $rc ?>; --card-accent:<?= $rc ?>">
          <div class="lb-podium-avatar-wrap">
            <span class="lb-medal"><?php if ((int) $p['rank'] === 1): ?><i class="fa-solid fa-crown"></i><?php endif; ?><?= htmlspecialchars(ordinalLabel((int) $p['rank'])) ?></span>
            <div class="lb-podium-avatar"><?= htmlspecialchars(mb_strtoupper(mb_substr($p['name'], 0, 1))) ?></div>
          </div>
          <h3><?= htmlspecialchars($p['name']) ?></h3>
          <span class="lb-title-text" style="color:<?= htmlspecialchars($niveau['color']) ?>"><i class="fa-solid <?= htmlspecialchars($niveau['icon']) ?>"></i> <?= htmlspecialchars($niveau['label']) ?></span>
          <div class="lb-podium-points"><?= number_format((int) $p['points']) ?><span>XP earned</span></div>
        </div>
        <?php endforeach; ?>
      </div>
    </section>
    <?php endif; ?>

    <!-- ========== Full Rankings ========== -->
    <?php if (!empty($reste)): ?>
    <section class="lb-block">
      <div class="lb-block-head"><h2>Full Rankings</h2><span><?= count($classement) ?> ranked</span></div>
      <div class="glass-card lb-list-card">
        <div class="lb-cols">
          <div class="lb-col-head">Rank</div>
          <div class="lb-col-head">Learner</div>
          <div class="lb-col-head">Level</div>
          <div class="lb-col-head mid">Challenges</div>
          <div class="lb-col-head num">XP</div>
          <div class="lb-col-head num">Change</div>
        </div>
        <?php foreach ($reste as $u):
          $rang = (int) $u['rank'];
          $niveau = getAchievementLevel((int) $u['points']);
          $trend = trendIndicator((int) $u['trend']);
          $estMoi = $u['name'] === $eleve_nom; // TODO: comparer user_id === eleve_id une fois la BDD connectée.
        ?>
        <div class="lb-cols lb-row <?= $estMoi ? 'is-you' : '' ?>">
          <div class="lb-rank">#<?= $rang ?></div>
          <div class="lb-user-cell">
            <div class="lb-avatar"><?= htmlspecialchars(mb_strtoupper(mb_substr($u['name'], 0, 1))) ?></div>
            <div class="lb-name"><?= htmlspecialchars($u['name']) ?><?= $estMoi ? ' <span class="lb-you-tag">You</span>' : '' ?></div>
          </div>
          <span class="lb-title-text" style="color:<?= htmlspecialchars($niveau['color']) ?>"><i class="fa-solid <?= htmlspecialchars($niveau['icon']) ?>"></i> <?= htmlspecialchars($niveau['label']) ?></span>
          <div class="lb-cell-challenges"><?= (int) $u['completed'] ?></div>
          <div class="lb-points"><?= number_format((int) $u['points']) ?> XP</div>
          <span class="lb-trend" style="color:<?= $trend['color'] ?>; justify-self:end;"><i class="fa-solid <?= $trend['icon'] ?>"></i> <?= htmlspecialchars($trend['text']) ?></span>
        </div>
        <?php endforeach; ?>
      </div>
    </section>
    <?php endif; ?>

  <?php endif; ?>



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

  var topSearchInput = document.getElementById('search-input');
  if (topSearchInput) {
    document.getElementById('search-form').addEventListener('submit', function (e) {
      e.preventDefault();
      var q = topSearchInput.value.trim();
      if (q) window.location.href = 'courses.php?q=' + encodeURIComponent(q);
    });
  }

  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeMenu(); });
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