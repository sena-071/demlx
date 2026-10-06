<?php
session_start();

// ─── Require authentication ───────────────────────────────────────────────
require_once __DIR__ . '/config/database.php';
require_once __DIR__ . '/includes/auth.php';
require_authentication();
$eleve_connecte = true;
$eleve_nom = $_SESSION['eleve_nom'];
$eleve_id  = $_SESSION['eleve_id'] ?? null; // TODO: renseigner eleve_id en session au login, une fois la table `eleves` prête.

// ─── Connexion base de données ──────────────────────────────────────────
// TODO: décommentez une fois que db.php existe et expose une connexion PDO ($pdo).
// require_once 'db.php';
if (!isset($pdo)) { $pdo = null; }

// ─────────────────────────────────────────────────────────────────────────
// Sécurité — validation des identifiants avant toute utilisation dans une
// requête ou une URL. Ne jamais faire confiance à un ID (ou une URL) venant
// d'ailleurs que du serveur lui-même.
// ─────────────────────────────────────────────────────────────────────────
function cleanId($valeur): ?int {
    if ($valeur === null || $valeur === '') return null;
    $n = filter_var($valeur, FILTER_VALIDATE_INT, ['options' => ['min_range' => 1]]);
    return $n === false ? null : $n;
}

/** Ramène un pourcentage de progression dans une plage sûre [0, 100]. */
function clampPct($valeur): int {
    $n = (int) round((float) $valeur);
    return max(0, min(100, $n));
}

// ─────────────────────────────────────────────────────────────────────────
// Vocabulaire unifié pour toute la page :
//   Courses · Lessons · Practice Labs · Projects
// Statuts unifiés (cours ET projets) : 'not_started' | 'in_progress' | 'completed'
// ─────────────────────────────────────────────────────────────────────────
const STATUT_LABELS = [
    'not_started' => 'Not Started',
    'in_progress' => 'In Progress',
    'completed'   => 'Completed',
];

/**
 * Catalogue réel des Practice Labs actuellement publiés (fait fixe du site,
 * pas une donnée utilisateur inventée) — reflète le nombre de labs réels
 * TODO: remplacer par un COUNT(*) réel une fois la table `labs` en place.
 */

/** Couleur associée à chaque piste, pour garder une hiérarchie de couleur cohérente. */
function trackColor(?string $categorie): string {
    $map = [
        'Data Engineering' => '#4C8EF7',
        'Machine Learning'  => '#A466E8',
        'MLOps'             => '#2FBF9F',
    ];
    return $map[$categorie] ?? '#E8291B';
}

// ─────────────────────────────────────────────────────────────────────────
// Couche d'accès aux données — PDO + requêtes préparées.
// Tant que les tables réelles n'existent pas / que $pdo est indisponible,
// chaque fonction retourne un état "vide" honnête plutôt que des données
// inventées, pour que la page reste cohérente pour un nouvel utilisateur.
// ─────────────────────────────────────────────────────────────────────────

/**
 * Le cours que l'utilisateur est en train de suivre (repris le plus récemment).
 * C'est LA source unique pour "où en suis-je" — My Courses et What's Next
 * s'appuient dessus plutôt que de répéter la même info indépendamment.
 */
function getContinueLearning(?PDO $pdo, ?int $eleve_id): ?array {
    if (!$pdo || !$eleve_id) return null;
    // TODO: requête réelle une fois les tables `inscriptions` / `cours` / `lecons` prêtes.
    // $stmt = $pdo->prepare("
    //     SELECT c.id, c.titre, c.categorie, c.niveau, c.total_lecons,
    //            i.lecons_terminees, i.derniere_lecon, i.prochaine_lecon, i.derniere_activite
    //     FROM inscriptions i
    //     JOIN cours c ON c.id = i.cours_id
    //     WHERE i.eleve_id = :eleve_id AND i.statut = 'in_progress'
    //     ORDER BY i.derniere_activite DESC
    //     LIMIT 1
    // ");
    // $stmt->execute(['eleve_id' => $eleve_id]);
    // $row = $stmt->fetch(PDO::FETCH_ASSOC);
    // return $row ?: null;
    return null;
}

/**
 * Tous les cours auxquels l'utilisateur est inscrit, avec leur progression.
 * `statut` doit valoir 'not_started' | 'in_progress' | 'completed'.
 */
function getUserCourses(?PDO $pdo, ?int $eleve_id): array {
    if (!$pdo || !$eleve_id) return [];
    // TODO: requête réelle.
    // $stmt = $pdo->prepare("
    //     SELECT c.id, c.titre, c.categorie, c.niveau, c.total_lecons, c.icone,
    //            i.statut, i.lecons_terminees, i.derniere_lecon, i.prochaine_lecon
    //     FROM inscriptions i
    //     JOIN cours c ON c.id = i.cours_id
    //     WHERE i.eleve_id = :eleve_id
    //     ORDER BY i.derniere_activite DESC
    // ");
    // $stmt->execute(['eleve_id' => $eleve_id]);
    // return $stmt->fetchAll(PDO::FETCH_ASSOC);
    return [];
}

/**
 * Progression de l'utilisateur dans les Practice Labs, par piste.
    // }
    return $progres;
}

/**
 * Chiffres de la carte "Learning Overview" — la SEULE source pour ces 4
 * nombres sur la page (rien d'autre plus bas ne les répète).
 * `progres_global_pct` est recalculé depuis les cours réellement inscrits.
 */
function getLearningStats(?PDO $pdo, ?int $eleve_id, array $mes_cours, array $practice, array $mes_projets): array {
    $total_lecons = 0;
    $lecons_faites = 0;
    foreach ($mes_cours as $c) {
        $total_lecons  += (int) ($c['total_lecons'] ?? 0);
        $lecons_faites += (int) ($c['lecons_terminees'] ?? 0);
    }
    return [
        'progres_global_pct'  => $total_lecons > 0 ? clampPct(($lecons_faites / $total_lecons) * 100) : 0,
        'cours_en_cours'      => count(array_filter($mes_cours, fn($c) => $c['statut'] === 'in_progress')),
        'labs_completes'      => array_sum(array_column($practice, 'completees')),
        'projets_completes'   => count(array_filter($mes_projets, fn($p) => $p['statut'] === 'completed')),
    ];
}

/**
 * Activité récente de l'utilisateur (dernières actions), la plus récente en premier.
 * `type` doit être l'un de : completed_lesson | started_lesson | completed_quiz |
 * completed_lab | started_project | completed_project.
 */
function getRecentActivity(?PDO $pdo, ?int $eleve_id, int $limite = 5): array {
    if (!$pdo || !$eleve_id) return [];
    // TODO: requête réelle depuis une table `activites`.
    // $stmt = $pdo->prepare("SELECT type, description, lien, cree_le FROM activites WHERE eleve_id = :id ORDER BY cree_le DESC LIMIT :limite");
    // $stmt->bindValue(':id', $eleve_id, PDO::PARAM_INT);
    // $stmt->bindValue(':limite', $limite, PDO::PARAM_INT);
    // $stmt->execute();
    // return $stmt->fetchAll(PDO::FETCH_ASSOC);
    return [];
}

/**
 * Projets démarrés par l'utilisateur (page Projects), avec leur statut.
 * `statut` doit valoir 'in_progress' | 'completed'.
 */
function getUserProjects(?PDO $pdo, ?int $eleve_id): array {
    if (!$pdo || !$eleve_id) return [];
    // TODO: requête réelle.
    // $stmt = $pdo->prepare("
    //     SELECT p.id, p.titre, p.description, up.statut, up.progres, up.mis_a_jour_le
    //     FROM utilisateur_projets up
    //     JOIN projets p ON p.id = up.projet_id
    //     WHERE up.eleve_id = :eleve_id
    //     ORDER BY up.mis_a_jour_le DESC
    // ");
    // $stmt->execute(['eleve_id' => $eleve_id]);
    // return $stmt->fetchAll(PDO::FETCH_ASSOC);
    return [];
}

/**
 * Les 7 derniers jours + le streak actuel, basés sur une activité
 * d'apprentissage réelle (leçon / lab / quiz / projet complété) —
 * une simple visite du site ne compte pas comme activité.
 */
function getLearningStreakDays(?PDO $pdo, ?int $eleve_id): array {
    $jours = [];
    for ($i = 6; $i >= 0; $i--) {
        $jours[] = [
            'label'      => date('D', strtotime("-{$i} day")),
            'actif'      => false,
            'aujourdhui' => $i === 0,
        ];
    }
    if (!$pdo || !$eleve_id) return ['jours' => $jours, 'streak_actuel' => 0];

    // TODO: marquer actif=true pour chaque jour où l'utilisateur a complété au
    // moins une leçon/lab/quiz/projet, puis streak_actuel = jours actifs
    // consécutifs en remontant depuis aujourd'hui (aujourd'hui pas encore actif
    // ne casse pas le streak d'hier ; un jour manqué avant aujourd'hui le casse).
    return ['jours' => $jours, 'streak_actuel' => 0];
}

/**
 * Prochaine étape recommandée — priorité :
 * 1. continuer la leçon/cours en cours (= la même info que Continue Learning ;
 *    dans ce cas 'meme_que_continuer' est vrai et la carte ne doit PAS être
 *    affichée séparément, pour éviter de répéter Continue Learning)
 * 2. démarrer un cours déjà inscrit mais non commencé
 * 3. continuer un Practice Lab entamé
 * 4. démarrer le premier projet
 * 5. sinon, explorer les Paths
 */
function getNextStepSuggestion(?array $continuer, array $mes_cours, array $practice, array $mes_projets): array {
    if ($continuer) {
        return ['meme_que_continuer' => true];
    }

    foreach ($mes_cours as $c) {
        if ($c['statut'] === 'not_started') {
            return [
                'meme_que_continuer' => false,
                'eyebrow' => 'Next in your path',
                'titre'   => $c['titre'],
                'desc'    => 'You\'re enrolled but haven\'t started yet — take the first lesson today.',
                'lien'    => 'courses.php?course=' . (int) $c['id'],
                'bouton'  => 'Start Course',
            ];
        }
    }

    foreach ($practice as $piste) {
        if ($piste['disponible'] && $piste['completees'] > 0 && $piste['completees'] < $piste['total']) {
            return [
                'meme_que_continuer' => false,
                'eyebrow' => 'Keep practicing',
                'titre'   => 'Continue ' . $piste['label'] . ' Labs',
                'desc'    => 'You\'ve completed ' . $piste['completees'] . ' of ' . $piste['total'] . ' labs — finish the set.',
                'lien'    => $piste['lien'],
                'bouton'  => 'Go to Labs',
            ];
        }
    }

    if (empty($mes_projets)) {
        return [
            'meme_que_continuer' => false,
            'eyebrow' => 'Build something real',
            'titre'   => 'Start your first project',
            'desc'    => 'Put what you\'ve learned into practice with a guided, real-world project.',
            'bouton'  => 'Explore Projects',
        ];
    }

    return [
        'meme_que_continuer' => false,
        'eyebrow' => 'Get started',
        'titre'   => 'Explore your learning path',
        'desc'    => 'See the full Data Engineering → Machine Learning → MLOps path and find where to begin.',
        'lien'    => 'path.php',
        'bouton'  => 'Explore Paths',
    ];
}

// ─── Chargement des données de la page ──────────────────────────────────
$continuer    = getContinueLearning($pdo, $eleve_id);
$mes_cours    = getUserCourses($pdo, $eleve_id);
$mes_projets  = getUserProjects($pdo, $eleve_id);
$stats        = getLearningStats($pdo, $eleve_id, $mes_cours, $practice, $mes_projets);
$activites    = getRecentActivity($pdo, $eleve_id);
$streak       = getLearningStreakDays($pdo, $eleve_id);
$prochaine_etape = getNextStepSuggestion($continuer, $mes_cours, $practice, $mes_projets);

// Time-aware greeting for the header — purely presentational, no new data.
$heure_actuelle = (int) date('G');
$salutation = $heure_actuelle < 12 ? 'Good morning' : ($heure_actuelle < 18 ? 'Good afternoon' : 'Good evening');

$cours_en_cours      = array_values(array_filter($mes_cours, fn($c) => $c['statut'] === 'in_progress'));
$cours_completes     = array_values(array_filter($mes_cours, fn($c) => $c['statut'] === 'completed'));
$cours_non_commences = array_values(array_filter($mes_cours, fn($c) => $c['statut'] === 'not_started'));
$continuer_id        = $continuer ? cleanId($continuer['id']) : null;
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>My Learning — DELMX</title>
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

  /* ---------- Page head ---------- */
  .ml-head { margin-bottom: 1.4rem; }
  .ml-head h1 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.75rem; margin-bottom: 0.3rem;
    display: inline-block;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 60%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .ml-head p { color: var(--muted-2); font-size: 0.88rem; }

  /* ---------- Shared building blocks (cards, icons, bars, badges) ---------- */
  section.ml-block { margin-top: 2.2rem; }
  .ml-block-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; flex-wrap: wrap; gap: 0.6rem; }
  .ml-block-head h2 { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.15rem; color: var(--ink-white); }
  .ml-block-head .view-all { font-size: 0.8rem; color: var(--red); text-decoration: none; white-space: nowrap; }
  .ml-block-head .view-all:hover { text-decoration: underline; }

  .ml-card {
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius);
    transition: transform 0.5s ease, box-shadow 0.5s ease, border-color 0.5s ease, background 0.5s ease;
  }
  .ml-card.hoverable:hover {
    background: rgba(255,255,255,0.055);
    transform: translateY(-3px);
    box-shadow: 0 10px 22px rgba(0,0,0,0.35), 0 0 16px color-mix(in srgb, var(--card-accent, var(--red)) 30%, transparent);
    border-color: color-mix(in srgb, var(--card-accent, var(--red)) 55%, var(--border));
  }

  .ml-icon-box {
    width: 36px; height: 36px; border-radius: 10px;
    background: color-mix(in srgb, var(--card-accent, var(--red)) 16%, transparent); color: var(--card-accent, var(--red));
    display: flex; align-items: center; justify-content: center; font-size: 0.95rem; flex-shrink: 0;
    transition: background 0.5s ease, filter 0.5s ease;
  }
  .ml-card.hoverable:hover .ml-icon-box {
    background: color-mix(in srgb, var(--card-accent, var(--red)) 28%, transparent);
    filter: brightness(1.25);
  }

  .ml-bar-track { height: 6px; border-radius: 999px; background: rgba(255,255,255,0.08); overflow: hidden; }
  .ml-bar-fill { height: 100%; border-radius: 999px; background: var(--card-accent, var(--red)); }

  .ml-status-badge { font-size: 0.65rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; padding: 0.24rem 0.6rem; border-radius: 999px; white-space: nowrap; }
  .ml-status-badge.in_progress { color: var(--amber); background: rgba(242,168,56,0.14); border: 1px solid rgba(242,168,56,0.4); }
  .ml-status-badge.completed { color: var(--teal); background: rgba(47,191,159,0.14); border: 1px solid rgba(47,191,159,0.4); }
  .ml-status-badge.not_started { color: var(--muted-2); background: rgba(138,97,87,0.14); border: 1px solid var(--border); }

  .ml-cta {
    display: block; text-align: center; text-decoration: none;
    font-size: 0.8rem; font-weight: 600; padding: 0.55rem; border-radius: var(--radius-sm);
    transition: all 0.2s ease;
  }
  .ml-cta.primary { background: var(--card-accent, var(--red)); color: #1A0906; }
  .ml-cta.primary:hover { filter: brightness(1.1); }
  .ml-cta.ghost { background: transparent; border: 1px solid var(--border); color: var(--ink); }
  .ml-cta.ghost:hover { border-color: var(--card-accent, var(--red)); color: var(--card-accent, var(--red)); }

  .ml-empty {
    text-align: center; padding: 2.1rem 1.4rem;
    background: rgba(255,255,255,0.025); border: 1px dashed var(--border); border-radius: var(--radius);
    transition: background 0.5s ease, transform 0.5s ease, box-shadow 0.5s ease;
  }
  .ml-empty:hover {
    background: rgba(255,255,255,0.05);
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(0,0,0,0.3), 0 0 14px rgba(232,41,27,0.2);
  }
  .ml-empty .ml-empty-icon {
    width: 48px; height: 48px; border-radius: 50%; margin: 0 auto 0.85rem;
    background: rgba(232,41,27,0.12); color: var(--red);
    display: flex; align-items: center; justify-content: center; font-size: 1.15rem;
    transition: background 0.5s ease, filter 0.5s ease;
  }
  .ml-empty:hover .ml-empty-icon { background: rgba(232,41,27,0.22); filter: brightness(1.25); }
  .ml-empty h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.98rem; color: var(--ink-white); margin-bottom: 0.4rem; }
  .ml-empty p { font-size: 0.82rem; color: var(--muted-2); max-width: 380px; margin: 0 auto 1.1rem; line-height: 1.5; }

  .ml-soon-badge {
    font-size: 0.62rem; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 700; color: #F4C542;
    display: inline-flex; align-items: center; gap: 0.35rem; white-space: nowrap;
  }

  /* ---------- Learning Overview ---------- */
  .ml-overview { display: grid; grid-template-columns: 1.1fr 2fr; gap: 0.8rem; margin-bottom: 0; }
  .ml-overview-progress {
    background: linear-gradient(120deg, rgba(232,41,27,0.12), rgba(242,168,56,0.05));
    border: 1px solid var(--red); border-radius: var(--radius); padding: 1rem 1.15rem;
    display: flex; flex-direction: column; justify-content: center;
  }
  .ovp-top { display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 0.55rem; }
  .ovp-label { font-size: 0.72rem; color: var(--muted-2); text-transform: uppercase; letter-spacing: 0.05em; }
  .ovp-pct { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.6rem; color: var(--ink-white); line-height: 1; }

  .ml-overview-stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.8rem; }
  .ov-stat { display: flex; align-items: center; gap: 0.7rem; background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius); padding: 0.85rem 1rem; }
  .ov-stat .value { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.1rem; color: var(--ink-white); }
  .ov-stat .label { font-size: 0.73rem; color: var(--muted-2); }

  /* ---------- Continue Learning (most prominent) ---------- */
  .continue-learning-card {
    display: flex; align-items: center; gap: 1.5rem; flex-wrap: wrap;
    background: linear-gradient(120deg, rgba(232,41,27,0.1), rgba(242,168,56,0.05));
    border: 1px solid var(--red); border-radius: var(--radius); padding: 1.5rem;
  }
  .cl-icon {
    width: 60px; height: 60px; border-radius: 16px; flex-shrink: 0;
    background: color-mix(in srgb, var(--card-accent, var(--red)) 18%, transparent);
    color: var(--card-accent, var(--red));
    display: flex; align-items: center; justify-content: center; font-size: 1.5rem;
  }
  .cl-body { flex: 1; min-width: 220px; }
  .cl-meta { font-size: 0.74rem; color: var(--amber); text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 0.3rem; }
  .cl-body h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.2rem; color: var(--ink-white); margin-bottom: 0.5rem; }
  .cl-progress-row { display: flex; align-items: center; gap: 0.7rem; margin: 0.6rem 0; }
  .cl-progress-row .ml-bar-track { flex: 1; height: 8px; }
  .cl-progress-pct { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.85rem; color: var(--amber); min-width: 40px; text-align: right; }
  .cl-lesson-line { font-size: 0.8rem; color: var(--muted-2); margin-bottom: 0.2rem; }
  .cl-lesson-line strong { color: var(--ink); font-weight: 600; }
  .cl-lesson-line.next strong { color: var(--gold); }
  .cl-cta { flex-shrink: 0; }

  /* ---------- Tabs ---------- */
  .ml-tabs { display: flex; gap: 0.5rem; margin-bottom: 1rem; flex-wrap: wrap; }
  .ml-tab {
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); color: var(--muted);
    font-family: inherit; font-size: 0.78rem; font-weight: 600; padding: 0.45rem 0.9rem;
    border-radius: 999px; cursor: pointer; transition: all 0.2s ease;
  }
  .ml-tab:hover { color: var(--ink); border-color: var(--muted); }
  .ml-tab[aria-selected="true"] { background: var(--red); border-color: var(--red); color: #1A0906; }

  /* ---------- My Courses ---------- */
  .ml-course-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.8rem; }
  .ml-course-card { padding: 1rem; display: flex; flex-direction: column; }
  .ml-course-card.hidden-by-filter { display: none; }
  .ml-course-top { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.7rem; }
  .ml-course-card h4 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 0.92rem; color: var(--ink-white); margin-bottom: 0.25rem; }
  .ml-course-meta { font-size: 0.73rem; color: var(--muted-2); margin-bottom: 0.75rem; }
  .ml-course-progress-row { display: flex; justify-content: space-between; font-size: 0.72rem; color: var(--muted-2); margin: 0.4rem 0 0.55rem; }
  .ml-course-progress-row strong { color: var(--ink); }
  .ml-course-lesson-line { font-size: 0.72rem; color: var(--muted-2); margin-bottom: 0.6rem; }
  .ml-course-lesson-line strong { color: var(--ink); font-weight: 500; }
  .ml-course-lesson-line.next strong { color: var(--gold); }
  .ml-course-spacer { flex: 1; }
  .ml-course-card .ml-cta { margin-top: 0.6rem; }

  /* ---------- Practice ---------- */

  /* ---------- Projects ---------- */

  /* ---------- Activity & Streak (merged) ---------- */
  .ml-activity-streak { display: grid; grid-template-columns: 2fr 1fr; gap: 0.8rem; align-items: start; }
  .ml-activity-card, .ml-streak-card { padding: 1.1rem 1.2rem; }

  .ml-activity-list { display: flex; flex-direction: column; }
  .ml-activity-item {
    display: flex; align-items: flex-start; gap: 0.8rem;
    padding: 0.7rem 0; border-bottom: 1px solid var(--border);
    text-decoration: none; color: inherit; transition: padding-left 0.2s ease;
  }
  .ml-activity-item:first-child { padding-top: 0; }
  .ml-activity-item:last-child { border-bottom: none; padding-bottom: 0; }
  a.ml-activity-item:hover, a.ml-activity-item:focus-visible { padding-left: 0.4rem; }
  .ml-activity-icon { width: 28px; height: 28px; border-radius: 50%; flex-shrink: 0; display: flex; align-items: center; justify-content: center; font-size: 0.7rem; }
  .ml-activity-icon.completed_lesson, .ml-activity-icon.completed_project { background: rgba(47,191,159,0.14); color: var(--teal); }
  .ml-activity-icon.started_lesson, .ml-activity-icon.started_project { background: rgba(76,142,247,0.14); color: var(--blue); }
  .ml-activity-icon.completed_quiz { background: rgba(164,102,232,0.14); color: var(--purple); }
  .ml-activity-icon.completed_lab { background: rgba(242,168,56,0.14); color: var(--amber); }
  .ml-activity-desc { font-size: 0.83rem; color: var(--ink); }
  .ml-activity-time { font-size: 0.7rem; color: var(--muted-2); margin-top: 0.1rem; }

  .ml-streak-top { display: flex; align-items: center; gap: 0.7rem; margin-bottom: 0.9rem; }
  .ml-streak-flame { width: 42px; height: 42px; border-radius: 12px; background: rgba(242,168,56,0.14); color: var(--amber); display: flex; align-items: center; justify-content: center; font-size: 1.15rem; flex-shrink: 0; }
  .ml-streak-num { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.2rem; color: var(--ink-white); line-height: 1.1; }
  .ml-streak-lbl { font-size: 0.72rem; color: var(--muted-2); }
  .ml-streak-days { display: flex; justify-content: space-between; gap: 0.3rem; }
  .ml-streak-day { display: flex; flex-direction: column; align-items: center; gap: 0.3rem; }
  .ml-streak-day .dot {
    width: 26px; height: 26px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
    background: rgba(255,255,255,0.05); border: 1px solid var(--border); color: var(--muted-2); font-size: 0.62rem;
  }
  .ml-streak-day.active .dot { background: rgba(47,191,159,0.16); border-color: var(--teal); color: var(--teal); }
  .ml-streak-day.today .dot { border-color: var(--amber); }
  .ml-streak-day .dlbl { font-size: 0.6rem; color: var(--muted-2); text-transform: uppercase; }

  /* ---------- Next Step ---------- */
  .ml-next-card {
    display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 1.1rem;
    background: linear-gradient(120deg, rgba(164,102,232,0.12), rgba(76,142,247,0.06));
    border: 1px solid var(--purple); border-radius: var(--radius); padding: 1.3rem 1.5rem;
  }
  .ml-next-eyebrow { font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--purple); margin-bottom: 0.35rem; }
  .ml-next-card h3 { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.05rem; color: var(--ink-white); margin-bottom: 0.35rem; }
  .ml-next-card p { font-size: 0.82rem; color: var(--muted-2); max-width: 420px; }
  .btn-purple { background: var(--purple); color: #1A0906; }
  .btn-purple:hover { background: #B57DF0; box-shadow: 0 8px 20px rgba(164,102,232,0.4), 0 0 20px rgba(164,102,232,0.35); }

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
    .ml-overview { grid-template-columns: 1fr; }
    .ml-activity-streak { grid-template-columns: 1fr; }
  }
  @media (max-width: 700px) {
    .ml-overview-stats { grid-template-columns: 1fr; }
    .continue-learning-card { flex-direction: column; align-items: flex-start; }
    .cl-cta { width: 100%; }
    .cl-cta .btn-primary { width: 100%; }
    .ml-next-card { flex-direction: column; align-items: flex-start; }
    .ml-next-card .btn-purple { width: 100%; text-align: center; }
  }
  @media (max-width: 420px) {
    .search-box { min-width: 0; }
    .ml-streak-days { flex-wrap: wrap; justify-content: flex-start; }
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

<div class="sb-overlay" id="sb-overlay" aria-hidden="true"></div>



<main id="main-content" aria-label="My Learning">

  <!-- ========== Header ========== -->
  <div class="ml-head">
    <h1><?= htmlspecialchars($salutation) ?>, <?= htmlspecialchars($eleve_nom) ?></h1>
    <p>
      <?php if ($streak['streak_actuel'] > 0): ?>
        You're on a <strong><?= (int) $streak['streak_actuel'] ?>-day streak</strong> — keep it going.
      <?php elseif ($stats['progres_global_pct'] > 0): ?>
        You're <strong><?= $stats['progres_global_pct'] ?>%</strong> of the way through your path. Let's keep building.
      <?php else: ?>
        Your learning journey starts today.
      <?php endif; ?>
    </p>
  </div>

  <!-- ========== Learning Overview (the one place these 4 numbers live) ========== -->
  <div class="ml-overview">
    <div class="ml-overview-progress">
      <div class="ovp-top">
        <span class="ovp-label">Overall Progress</span>
        <span class="ovp-pct"><?= $stats['progres_global_pct'] ?>%</span>
      </div>
      <div class="ml-bar-track" style="height:8px" role="progressbar" aria-valuenow="<?= $stats['progres_global_pct'] ?>" aria-valuemin="0" aria-valuemax="100" aria-label="Overall learning progress">
        <div class="ml-bar-fill" style="width:<?= $stats['progres_global_pct'] ?>%; background:linear-gradient(90deg, var(--red), var(--amber))"></div>
      </div>
    </div>
    <div class="ml-overview-stats">
      <div class="ov-stat">
        <div class="ml-icon-box" style="--card-accent:var(--blue)"><i class="fa-solid fa-book-open"></i></div>
        <div><div class="value"><?= $stats['cours_en_cours'] ?></div><div class="label">Courses In Progress</div></div>
      </div>
      <div class="ov-stat">
        <div class="ml-icon-box" style="--card-accent:var(--amber)"><i class="fa-solid fa-flask"></i></div>
        <div><div class="value"><?= $stats['labs_completes'] ?></div><div class="label">Labs Completed</div></div>
      </div>
      <div class="ov-stat">
        <div class="ml-icon-box" style="--card-accent:var(--teal)"><i class="fa-solid fa-diagram-project"></i></div>
        <div><div class="value"><?= $stats['projets_completes'] ?></div><div class="label">Projects Completed</div></div>
      </div>
    </div>
  </div>

  <!-- ========== Continue Learning — highest priority on the page ========== -->
  <section class="ml-block">
    <div class="ml-block-head"><h2>Continue Learning</h2></div>

    <?php if ($continuer):
      $cl_total = (int) $continuer['total_lecons'];
      $cl_faites = (int) $continuer['lecons_terminees'];
      $cl_pct = $cl_total > 0 ? clampPct(($cl_faites / $cl_total) * 100) : 0;
      $cl_couleur = $continuer['couleur'] ?? trackColor($continuer['categorie'] ?? null);
    ?>
      <div class="continue-learning-card" style="--card-accent:<?= htmlspecialchars($cl_couleur) ?>">
        <div class="cl-icon"><i class="fa-solid <?= htmlspecialchars($continuer['icone'] ?? 'fa-book-open') ?>"></i></div>
        <div class="cl-body">
          <div class="cl-meta"><?= htmlspecialchars($continuer['categorie']) ?> · <?= htmlspecialchars($continuer['niveau']) ?></div>
          <h3><?= htmlspecialchars($continuer['titre']) ?></h3>
          <div class="cl-progress-row">
            <div class="ml-bar-track"><div class="ml-bar-fill" style="width:<?= $cl_pct ?>%; background:linear-gradient(90deg, var(--red), var(--amber))" role="progressbar" aria-valuenow="<?= $cl_pct ?>" aria-valuemin="0" aria-valuemax="100" aria-label="<?= htmlspecialchars($continuer['titre']) ?> progress"></div></div>
            <div class="cl-progress-pct"><?= $cl_pct ?>%</div>
          </div>
          <?php if (!empty($continuer['derniere_lecon'])): ?>
            <div class="cl-lesson-line">Last lesson: <strong><?= htmlspecialchars($continuer['derniere_lecon']) ?></strong></div>
          <?php endif; ?>
          <?php if (!empty($continuer['prochaine_lecon'])): ?>
            <div class="cl-lesson-line next">Next lesson: <strong><?= htmlspecialchars($continuer['prochaine_lecon']) ?></strong></div>
          <?php endif; ?>
        </div>
        <div class="cl-cta">
          <!-- TODO: pointer vers la page de leçon dédiée une fois créée. -->
          <a href="courses.php?course=<?= $continuer_id ?>#next-lesson" class="btn-primary">Continue →</a>
        </div>
      </div>
    <?php else: ?>
      <div class="ml-empty">
        <div class="ml-empty-icon"><i class="fa-solid fa-compass"></i></div>
        <h3>Your learning journey starts here.</h3>
        <p>Choose a Path and start your first lesson. We'll keep track of your progress as you learn.</p>
        <a href="path.php" class="btn-primary">Explore Paths →</a>
      </div>
    <?php endif; ?>
  </section>

  <!-- ========== My Courses ========== -->
  <section class="ml-block">
    <div class="ml-block-head">
      <h2>My Courses</h2>
      <a href="courses.php" class="view-all">Browse all courses →</a>
    </div>

    <?php if (empty($mes_cours)): ?>
      <div class="ml-empty">
        <div class="ml-empty-icon"><i class="fa-solid fa-book-open"></i></div>
        <h3>Your learning library is empty.</h3>
        <p>Enroll in a course and it'll show up here with your progress and lessons.</p>
        <a href="courses.php" class="btn-primary">Browse Courses</a>
      </div>
    <?php else: ?>
      <div class="ml-tabs" role="tablist" aria-label="Filter courses by status">
        <button class="ml-tab" role="tab" aria-selected="true" id="tab-all" aria-controls="ml-course-grid" data-filter="all">All (<?= count($mes_cours) ?>)</button>
        <button class="ml-tab" role="tab" aria-selected="false" id="tab-in_progress" aria-controls="ml-course-grid" data-filter="in_progress">In Progress (<?= count($cours_en_cours) ?>)</button>
        <button class="ml-tab" role="tab" aria-selected="false" id="tab-completed" aria-controls="ml-course-grid" data-filter="completed">Completed (<?= count($cours_completes) ?>)</button>
        <button class="ml-tab" role="tab" aria-selected="false" id="tab-not_started" aria-controls="ml-course-grid" data-filter="not_started">Not Started (<?= count($cours_non_commences) ?>)</button>
      </div>
      <div class="ml-course-grid" id="ml-course-grid" role="tabpanel" aria-labelledby="tab-all">
        <?php foreach ($mes_cours as $c):
          $c_id = cleanId($c['id']);
          $c_total = (int) ($c['total_lecons'] ?? 0);
          $c_faites = (int) ($c['lecons_terminees'] ?? 0);
          $c_pct = $c_total > 0 ? clampPct(($c_faites / $c_total) * 100) : 0;
          $c_statut = in_array($c['statut'], ['in_progress', 'completed', 'not_started'], true) ? $c['statut'] : 'not_started';
          $c_couleur = $c['couleur'] ?? trackColor($c['categorie'] ?? null);
          $c_est_continuer = $continuer_id !== null && $c_id === $continuer_id;
        ?>
        <div class="ml-card hoverable ml-course-card" data-status="<?= htmlspecialchars($c_statut) ?>" style="--card-accent:<?= htmlspecialchars($c_couleur) ?>">
          <div class="ml-course-top">
            <div class="ml-icon-box"><i class="fa-solid <?= htmlspecialchars($c['icone'] ?? 'fa-book') ?>"></i></div>
            <span class="ml-status-badge <?= htmlspecialchars($c_statut) ?>"><?= STATUT_LABELS[$c_statut] ?></span>
          </div>
          <h4><?= htmlspecialchars($c['titre']) ?></h4>
          <div class="ml-course-meta"><?= htmlspecialchars($c['categorie']) ?> · <?= htmlspecialchars($c['niveau']) ?> · <?= $c_total ?> lessons</div>

          <?php if ($c_statut !== 'not_started'): ?>
            <div class="ml-bar-track"><div class="ml-bar-fill" style="width:<?= $c_pct ?>%" role="progressbar" aria-valuenow="<?= $c_pct ?>" aria-valuemin="0" aria-valuemax="100" aria-label="<?= htmlspecialchars($c['titre']) ?> progress"></div></div>
            <div class="ml-course-progress-row"><span>Progress</span><strong><?= $c_pct ?>%</strong></div>
            <?php if (!$c_est_continuer && !empty($c['derniere_lecon'])): ?>
              <div class="ml-course-lesson-line">Last: <strong><?= htmlspecialchars($c['derniere_lecon']) ?></strong></div>
            <?php elseif ($c_est_continuer): ?>
              <div class="ml-course-lesson-line">See Continue Learning above ↑</div>
            <?php endif; ?>
          <?php else: ?>
            <div class="ml-course-lesson-line">Not started yet</div>
          <?php endif; ?>

          <div class="ml-course-spacer"></div>

          <?php if ($c_statut === 'completed'): ?>
            <a href="courses.php?course=<?= $c_id ?>" class="ml-cta ghost">Review Course</a>
          <?php elseif ($c_statut === 'in_progress'): ?>
            <a href="courses.php?course=<?= $c_id ?>" class="ml-cta primary">Continue</a>
          <?php else: ?>
            <a href="courses.php?course=<?= $c_id ?>" class="ml-cta primary">Start Course</a>
          <?php endif; ?>
        </div>
        <?php endforeach; ?>
      </div>
    <?php endif; ?>
  </section>

    <div class="ml-activity-streak">
      <div class="ml-card ml-activity-card">
        <div class="ml-block-head" style="margin-bottom:0.7rem;"><h2>Recent Activity</h2></div>
        <?php if (empty($activites)): ?>
          <p style="font-size:0.83rem; color:var(--muted-2); line-height:1.55;">Your learning activity will appear here as you progress.</p>
        <?php else: ?>
          <div class="ml-activity-list">
            <?php
            $icones_activite = [
                'completed_lesson'  => 'fa-check',
                'started_lesson'    => 'fa-arrow-right',
                'completed_quiz'    => 'fa-circle-check',
                'completed_lab'     => 'fa-flask',
                'started_project'   => 'fa-diagram-project',
                'completed_project' => 'fa-trophy',
            ];
            foreach ($activites as $a):
              $type = in_array($a['type'] ?? '', array_keys($icones_activite), true) ? $a['type'] : 'started_lesson';
              $icone_type = $icones_activite[$type];
              // Un lien interne doit toujours pointer vers une page connue du site, jamais une URL externe fournie par l'utilisateur.
              $tag = !empty($a['lien']) ? 'a' : 'div';
            ?>
            <<?= $tag ?> class="ml-activity-item"<?= !empty($a['lien']) ? ' href="' . htmlspecialchars($a['lien']) . '"' : '' ?>>
              <div class="ml-activity-icon <?= htmlspecialchars($type) ?>"><i class="fa-solid <?= $icone_type ?>"></i></div>
              <div>
                <div class="ml-activity-desc"><?= htmlspecialchars($a['description']) ?></div>
                <div class="ml-activity-time"><?= htmlspecialchars($a['cree_le']) ?></div>
              </div>
            </<?= $tag ?>>
            <?php endforeach; ?>
          </div>
        <?php endif; ?>
      </div>

      <div class="ml-card ml-streak-card">
        <div class="ml-streak-top">
          <div class="ml-streak-flame"><i class="fa-solid fa-fire"></i></div>
          <div>
            <div class="ml-streak-num"><?= $streak['streak_actuel'] ?> Day<?= $streak['streak_actuel'] === 1 ? '' : 's' ?></div>
            <div class="ml-streak-lbl">Current streak</div>
          </div>
        </div>
        <div class="ml-streak-days">
          <?php foreach ($streak['jours'] as $j): ?>
          <div class="ml-streak-day <?= $j['actif'] ? 'active' : '' ?> <?= $j['aujourdhui'] ? 'today' : '' ?>">
            <div class="dot"><?php if ($j['actif']): ?><i class="fa-solid fa-check"></i><?php endif; ?></div>
            <div class="dlbl"><?= htmlspecialchars(mb_substr($j['label'], 0, 1)) ?></div>
          </div>
          <?php endforeach; ?>
        </div>
      </div>
    </div>
  </section>

  <!-- ========== Next Step — only shown when genuinely different from Continue Learning ========== -->
  <?php if (!$prochaine_etape['meme_que_continuer']): ?>
  <section class="ml-block">
    <div class="ml-next-card">
      <div>
        <div class="ml-next-eyebrow"><?= htmlspecialchars($prochaine_etape['eyebrow']) ?></div>
        <h3><?= htmlspecialchars($prochaine_etape['titre']) ?></h3>
        <p><?= htmlspecialchars($prochaine_etape['desc']) ?></p>
      </div>
      <a href="<?= htmlspecialchars($prochaine_etape['lien']) ?>" class="btn-primary btn-purple"><?= htmlspecialchars($prochaine_etape['bouton']) ?> →</a>
    </div>
  </section>
  <?php endif; ?>

  </main>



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

  // ---- Filtrage des Courses par onglet (sans reload) ----
  var tabs = document.querySelectorAll('.ml-tab');
  var courseCards = document.querySelectorAll('.ml-course-card');

  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      tabs.forEach(function (t) { t.setAttribute('aria-selected', 'false'); });
      tab.setAttribute('aria-selected', 'true');
      var filter = tab.dataset.filter;
      courseCards.forEach(function (card) {
        var match = filter === 'all' || card.dataset.status === filter;
        card.classList.toggle('hidden-by-filter', !match);
      });
    });
  });

  // ---- Recherche (topbar) ----
  // NOTE: ce n'est pas une recherche "live" filtrant My Learning — c'est une
  // soumission classique qui redirige vers le catalogue Courses avec la
  // requête en paramètre (?q=...).
  var input = document.getElementById('search-input');
  if (input) {
    document.getElementById('search-form').addEventListener('submit', function (e) {
      e.preventDefault();
      var q = input.value.trim();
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