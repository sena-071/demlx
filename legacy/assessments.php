<?php
declare(strict_types=1);
session_start();

require_once __DIR__ . '/config/database.php';
require_once __DIR__ . '/includes/auth.php';

require_authentication();

// ========================================================
// 1. FETCH ALL STAGES AND ASSESSMENTS
// ========================================================
$stages = [];
$assessments = [];
$assessment_attempts = [];
$user_stats = [
    'total_assessments' => 0,
    'completed_assessments' => 0,
    'total_xp' => 0,
    'max_xp' => 0,
    'average_score' => 0,
    'current_rank' => null
];

try {
    // Fetch all stages ordered by sequence
    $stmt = $pdo->prepare('SELECT id, name, description, display_order FROM stages ORDER BY display_order ASC');
    $stmt->execute();
    $stages = $stmt->fetchAll(PDO::FETCH_ASSOC);
    
    if (empty($stages)) {
        throw new Exception('No stages found in database');
    }
    
    // Fetch all assessments with stage information
    $stmt = $pdo->prepare('
        SELECT 
            a.id, 
            a.stage_id, 
            a.title, 
            a.description,
            a.question_count, 
            a.time_limit_minutes,
            a.passing_percentage, 
            a.max_attempts, 
            a.max_xp,
            s.name as stage_name,
            s.display_order as stage_order
        FROM assessments a
        INNER JOIN stages s ON a.stage_id = s.id
        ORDER BY s.display_order ASC, a.id ASC
    ');
    $stmt->execute();
    $assessments = $stmt->fetchAll(PDO::FETCH_ASSOC);
    
    if (empty($assessments)) {
        throw new Exception('No assessments found in database');
    }
    
    $user_stats['total_assessments'] = count($assessments);
    $user_stats['max_xp'] = (int) array_sum(array_column($assessments, 'max_xp'));
    
    // Fetch user's assessment attempts
    $stmt = $pdo->prepare('
        SELECT 
            aa.id,
            aa.assessment_id,
            aa.score,
            aa.status,
            aa.percentage,
            aa.xp_earned,
            aa.started_at,
            aa.completed_at
        FROM assessment_attempts aa
        WHERE aa.user_id = :user_id
        ORDER BY aa.assessment_id ASC, aa.started_at DESC
    ');
    $stmt->execute([':user_id' => $eleve_id]);
    $attempts_result = $stmt->fetchAll(PDO::FETCH_ASSOC);
    
    // Organize attempts by assessment_id
    foreach ($attempts_result as $attempt) {
        $assessment_id = (int) $attempt['assessment_id'];
        if (!isset($assessment_attempts[$assessment_id])) {
            $assessment_attempts[$assessment_id] = [];
        }
        $assessment_attempts[$assessment_id][] = $attempt;
    }
    
    // Calculate user statistics
    $completed_count = 0;
    $scores_sum = 0;
    $scores_count = 0;
    
    foreach ($assessments as $assessment) {
        $assessment_id = (int) $assessment['id'];
        
        if (isset($assessment_attempts[$assessment_id])) {
            // Get the first completed attempt for this assessment
            $attempts = $assessment_attempts[$assessment_id];
            foreach ($attempts as $attempt) {
                // Check if assessment was completed (status = 'completed')
                if ($attempt['status'] === 'completed') {
                    // Check if it passed (percentage >= passing_percentage)
                    $attempt_percentage = (float) $attempt['percentage'];
                    $passing_percentage = (float) $assessment['passing_percentage'];
                    
                    if ($attempt_percentage >= $passing_percentage) {
                        $completed_count++;
                        // Add the XP earned from this attempt
                        $user_stats['total_xp'] += (int) $attempt['xp_earned'];
                    }
                    
                    // Always count score for average (even if failed)
                    if (!empty($attempt['score'])) {
                        $scores_sum += (int) $attempt['score'];
                        $scores_count++;
                    }
                    
                    // Only count the first completion attempt
                    break;
                }
            }
        }
    }
    
    $user_stats['completed_assessments'] = $completed_count;
    if ($scores_count > 0) {
        $user_stats['average_score'] = round($scores_sum / $scores_count, 1);
    }
    
    // Fetch user's current rank based on XP
    $stmt = $pdo->prepare('
        SELECT id, name, icone
        FROM achievement_tiers
        WHERE min_xp <= :xp
        ORDER BY min_xp DESC
        LIMIT 1
    ');
    $stmt->execute([':xp' => $user_stats['total_xp']]);
    $rank_result = $stmt->fetch(PDO::FETCH_ASSOC);
    
    if ($rank_result) {
        $user_stats['current_rank'] = $rank_result['name'];
        $user_stats['rank_icon'] = $rank_result['icone'] ?? 'fa-seedling';
    } else {
        // Default to first tier if no XP requirement met
        $stmt = $pdo->prepare('SELECT name, icone FROM achievement_tiers ORDER BY min_xp ASC LIMIT 1');
        $stmt->execute();
        $first_tier = $stmt->fetch(PDO::FETCH_ASSOC);
        $user_stats['current_rank'] = $first_tier ? $first_tier['name'] : 'Novice';
        $user_stats['rank_icon'] = $first_tier ? ($first_tier['icone'] ?? 'fa-seedling') : 'fa-seedling';
    }
    
} catch (Exception $e) {
    // Log error securely without exposing details to user
    error_log('Assessment page error: ' . $e->getMessage());
    
    // DEVELOPMENT DEBUG - Remove in production
    $error_message = 'ERROR: ' . $e->getMessage() . ' (Check server logs for details)';
}

// ========================================================
// 2. HELPER FUNCTION: Check if assessment is locked
// ========================================================
function is_assessment_locked($assessment_id, $stage_id, $assessments, $assessment_attempts, $pdo) {
    // An assessment is locked if the user hasn't completed the previous stage's assessment
    
    // Find the current assessment's stage order
    $current_stage_order = null;
    foreach ($assessments as $a) {
        if ((int) $a['id'] === (int) $assessment_id) {
            $current_stage_order = (int) $a['stage_order'];
            break;
        }
    }
    
    // First assessment is never locked
    if ($current_stage_order === 1) {
        return false;
    }
    
    // Check if user completed any assessment from previous stage
    $previous_stage_order = $current_stage_order - 1;
    
    foreach ($assessments as $a) {
        if ((int) $a['stage_order'] === $previous_stage_order) {
            $prev_assessment_id = (int) $a['id'];
            
            // Check if user has a passing attempt for this assessment
            if (isset($assessment_attempts[$prev_assessment_id])) {
                foreach ($assessment_attempts[$prev_assessment_id] as $attempt) {
                    // Check if attempt was completed AND passed
                    if ($attempt['status'] === 'completed') {
                        $attempt_percentage = (float) $attempt['percentage'];
                        $passing_percentage = (float) $a['passing_percentage'];
                        if ($attempt_percentage >= $passing_percentage) {
                            return false; // Previous stage completed, not locked
                        }
                    }
                }
            }
            
            return true; // Previous stage not completed, locked
        }
    }
    
    return false;
}

// ========================================================
// 3. HELPER FUNCTION: Get assessment status and attempts
// ========================================================
function get_assessment_status($assessment_id, $assessment_attempts, $assessments, $max_attempts) {
    $assessment_id = (int) $assessment_id;
    
    if (!isset($assessment_attempts[$assessment_id])) {
        return [
            'status' => 'not_started',
            'attempts_used' => 0,
            'score' => null,
            'percentage' => null,
            'passed' => false,
            'can_retry' => true
        ];
    }
    
    $attempts = $assessment_attempts[$assessment_id];
    $attempts_used = count($attempts);
    $last_attempt = end($attempts);
    
    // Find the assessment's passing percentage
    $passing_percentage = 60.00;
    foreach ($assessments as $a) {
        if ((int) $a['id'] === $assessment_id) {
            $passing_percentage = (float) $a['passing_percentage'];
            break;
        }
    }
    
    // Check if last attempt was completed and passed
    $attempt_percentage = (float) $last_attempt['percentage'];
    $passed = ($last_attempt['status'] === 'completed') && ($attempt_percentage >= $passing_percentage);
    
    // If max_attempts is 1 and already attempted, cannot retry
    $can_retry = ($max_attempts > 1) && !$passed && ($attempts_used < $max_attempts);
    
    $status = $passed ? 'completed' : 'not_passed';
    
    return [
        'status' => $status,
        'attempts_used' => $attempts_used,
        'score' => $last_attempt['score'] ? (int) $last_attempt['score'] : null,
        'percentage' => $last_attempt['percentage'] ? (float) $last_attempt['percentage'] : null,
        'passed' => $passed,
        'can_retry' => $can_retry
    ];
}

?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Assessments — DELMX Academy</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css">
    <link href="https://fonts.googleapis.com/css2?family=Syne:wght@500;700;800&family=Inter:wght@400;500;600&family=Space+Mono:wght@700&display=swap" rel="stylesheet">
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }

        html { scrollbar-width: none; -ms-overflow-style: none; scroll-behavior: smooth; overflow-y: scroll; }
        html::-webkit-scrollbar { display: none; }

        body {
            font-family: 'Inter', sans-serif;
            color: var(--ink);
            background-color: var(--bg-2);
            min-height: 100vh;
            overflow-x: hidden;
        }
        a { color: inherit; }

        :root {
            --bg-1: #160705;
            --bg-2: #0D0605;
            --ink: #F5E9E5;
            --ink-white: #F4F6FB;
            --muted: #B08076;
            --muted-2: #8A6157;
            --border: #4A2C24;
            --red: #E8291B;
            --amber: #F2A838;
            --yellow: #F4C542;
            --gold: #F4C542;
            --radius: 14px;
            --radius-sm: 6px;
            --sidebar-w: 214px;
            --sidebar-bg: #120807;
        }

        html[data-theme="light"] {
            --bg-1: #FFFFFF;
            --bg-2: #F5F3F0;
            --ink: #2B2B2B;
            --ink-white: #1A1A1A;
            --muted: #6B6B6B;
            --muted-2: #999999;
            --border: #D4C4B8;
            --sidebar-bg: #F5F3F0;
        }

        /* =====================================================
           SIDEBAR (FROM INDEX.PHP)
        ===================================================== */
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

        @media (max-width: 1024px) {
            aside.sidebar { transform: translateX(-100%); }
            aside.sidebar.open { transform: translateX(0); }
            .sb-overlay { display: block; }
            .sb-overlay.open { display: block; }
            .sb-close { display: block; }
        }

        @media (max-width: 700px) {
            aside.sidebar { transform: translateX(-100%); }
            aside.sidebar.open { transform: translateX(0); }
            .sb-close { display: block; }
            .sb-overlay.open { display: block; }
            .main-shell { margin-left: 0; }
            .menu-btn { display: inline-flex; align-items: center; justify-content: center; }
        }

        /* =====================================================
           MAIN LAYOUT
        ===================================================== */
        .main-shell { position: relative; z-index: 1; margin-left: var(--sidebar-w); padding: 1.5rem 2rem 4rem; }

        /* =====================================================
           TOPBAR
        ===================================================== */
        .topbar {
            display: flex;
            align-items: center;
            gap: 1.25rem;
            margin-bottom: 2.25rem;
            flex-wrap: wrap;
            position: sticky;
            top: 0;
            z-index: 25;
            background: var(--bg-2);
            padding: 0.9rem 0;
            margin-top: -0.9rem;
            transition: box-shadow 0.25s ease, border-color 0.25s ease;
            border-bottom: 1px solid transparent;
        }

        .topbar.scrolled { box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35); border-bottom-color: var(--border); }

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

        .menu-btn:hover {
            border-color: var(--red);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3), 0 0 14px rgba(232, 41, 27, 0.25);
            transform: translateY(-2px);
        }

        .search-box {
            flex: 1;
            min-width: 220px;
            max-width: 380px;
            display: flex;
            align-items: center;
            gap: 0.6rem;
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid var(--border);
            border-radius: 999px;
            padding: 0.55rem 1rem;
            margin-left: 1rem;
            transition: border-color 0.2s ease, box-shadow 0.2s ease;
        }

        .search-box:focus-within { border-color: var(--red); box-shadow: 0 0 18px rgba(232, 41, 27, 0.3); }
        .search-box svg { flex-shrink: 0; color: var(--muted-2); }

        #search-input {
            background: none;
            border: none;
            outline: none;
            color: var(--ink);
            font-family: inherit;
            font-size: 0.85rem;
            width: 100%;
        }

        #search-input::placeholder { color: var(--muted-2); }

        .top-links {
            display: flex;
            gap: 1.3rem;
            font-size: 0.85rem;
            margin-left: auto;
        }

        .top-links a {
            text-decoration: none;
            color: var(--muted);
            transition: color 0.2s ease;
        }

        .top-links a:hover, .top-links a:focus-visible, .top-links a.active {
            color: var(--gold);
        }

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
        }

        .theme-toggle:hover { color: var(--gold); }

        @media (max-width: 768px) {
            .topbar { gap: 0.5rem; }
            .menu-btn { display: block; }
            .top-links { display: none; }
            .search-box { max-width: none; margin-left: 0; }
            .main-shell { margin-left: 0; }
        }

        /* =====================================================
           ERROR MESSAGE
        ===================================================== */
        .error-alert {
            background: rgba(232, 41, 27, 0.1);
            border: 1px solid rgba(232, 41, 27, 0.3);
            color: var(--red);
            padding: 1.2rem 1.5rem;
            border-radius: var(--radius-sm);
            margin-bottom: 2rem;
            display: flex;
            align-items: center;
            gap: 0.8rem;
        }

        .error-alert i { font-size: 1.2rem; }

        /* =====================================================
           PAGE HEADER
        ===================================================== */
        .page-header {
            margin-bottom: 2rem;
        }

        .page-header h1 {
            font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.9rem; margin-bottom: 0.6rem; display: inline-block;
    background: linear-gradient(90deg, var(--ink-white), var(--amber) 60%, var(--red));
    -webkit-background-clip: text; background-clip: text; color: transparent;
        }

        .page-header p {
            font-size: 0.95rem;
            color: var(--muted);
            line-height: 1.5;
        }

        /* =====================================================
           STATS CARDS
        ===================================================== */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 1.2rem;
            margin-bottom: 3rem;
        }

        .stat-card {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid var(--border);
            border-radius: var(--radius-sm);
            padding: 1.2rem;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 0.6rem;
            transition: all 0.3s ease;
        }

        .stat-card:hover {
            background: rgba(255, 255, 255, 0.04);
            border-color: var(--border);
        }

        .stat-icon {
            width: 48px;
            height: 48px;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.05);
            border: 2px solid var(--border);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.3rem;
            color: var(--gold);
            transition: all 0.3s ease;
        }

        .stat-card:hover .stat-icon {
            transform: scale(1.05);
            border-color: var(--gold);
            background: rgba(244, 197, 66, 0.08);
        }

        .stat-label {
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--muted-2);
            font-weight: 500;
        }

        .stat-value {
            font-size: 1.5rem;
            font-weight: 700;
            color: var(--ink-white);
            line-height: 1;
        }

        .stat-value.empty {
            font-size: 1rem;
            color: var(--muted-2);
        }

        @media (max-width: 1200px) {
            .stats-grid { grid-template-columns: repeat(2, 1fr); }
        }

        @media (max-width: 768px) {
            .stats-grid { grid-template-columns: 1fr; }
            .page-header h1 { font-size: 1.6rem; }
        }

        /* =====================================================
           SECTION HEADER
        ===================================================== */
        .section-header {
            margin-bottom: 2rem;
            padding-bottom: 1.5rem;
            border-bottom: 1px solid var(--border);
        }

        .section-header h2 {
            font-family: 'Syne', sans-serif;
            font-weight: 700;
            font-size: 1.3rem;
            color: var(--ink-white);
            margin-bottom: 0.4rem;
        }

        .section-header p {
            font-size: 0.9rem;
            color: var(--muted);
        }

        /* =====================================================
           ASSESSMENT CARDS (HORIZONTAL)
        ===================================================== */
        .assessments-grid {
            display: grid;
            grid-template-columns: 1fr;
            gap: 1.3rem;
            margin-bottom: 3rem;
        }

        .assessment-card {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid var(--border);
            border-radius: var(--radius-sm);
            padding: 1.5rem;
            display: grid;
            grid-template-columns: 80px 1fr auto;
            gap: 2rem;
            align-items: center;
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }

        .assessment-card:hover {
            background: rgba(255, 255, 255, 0.04);
            border-color: var(--border);
        }

        .assessment-card.locked {
            opacity: 0.75;
        }

        .assessment-card.completed {
            background: rgba(232, 41, 27, 0.05);
            border-color: rgba(232, 41, 27, 0.2);
        }

        /* Left: Icon and Stage */
        .assessment-left {
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 0.6rem;
            flex-shrink: 0;
        }

        .assessment-icon {
            width: 64px;
            height: 64px;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.05);
            border: 2px solid var(--border);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.6rem;
            color: var(--red);
            transition: all 0.3s ease;
        }

        .assessment-card:hover .assessment-icon {
            transform: scale(1.05);
            border-color: var(--red);
            background: rgba(232, 41, 27, 0.08);
        }

        .stage-number {
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--muted-2);
            font-weight: 600;
        }

        /* Center: Info */
        .assessment-center {
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
        }

        .assessment-header {
            display: flex;
            align-items: center;
            gap: 0.8rem;
        }

        .assessment-title {
            font-family: 'Syne', sans-serif;
            font-size: 1.05rem;
            font-weight: 700;
            color: var(--ink-white);
            margin: 0;
        }

        .assessment-description {
            font-size: 0.85rem;
            color: var(--muted);
            line-height: 1.5;
            margin: 0;
        }

        /* Right: Stats and Action */
        .assessment-right {
            display: flex;
            align-items: center;
            gap: 2rem;
            flex-shrink: 0;
        }

        .assessment-stats {
            display: flex;
            flex-direction: column;
            gap: 0.7rem;
            font-size: 0.9rem;
            min-width: 180px;
        }

        .stat-row {
            display: flex;
            align-items: center;
            gap: 0.6rem;
            color: var(--muted);
        }

        .stat-row i {
            width: 18px;
            text-align: center;
            color: var(--gold);
            font-size: 0.9rem;
        }

        .stat-row strong {
            color: var(--ink-white);
            font-weight: 700;
        }

        .assessment-action {
            display: flex;
            gap: 0.5rem;
            flex-shrink: 0;
            width: auto;
            min-width: 210px;
        }

        .btn-start {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            padding: 12px 50px;
            background: transparent;
            border: 1.5px solid #E8291B;
            border-radius: 6px;
            color: #E8291B;
            font-family: inherit;
            font-size: 0.9rem;
            font-weight: 600;
            letter-spacing: 0.5px;
            cursor: pointer;
            transition: all 0.3s ease;
            margin-top: 0;
            position: relative;
            overflow: hidden;
            white-space: nowrap;
            text-decoration: none;
        }

        .btn-start:before {
            content: "";
            position: absolute;
            inset: 0;
            background: linear-gradient(135deg, rgba(255, 255, 255, 0.2) 0%, transparent 60%);
            opacity: 0;
            transition: opacity 0.3s ease;
        }

        .btn-start:hover {
            background: #E8291B;
            color: #F5E9E5;
            border-color: #E8291B;
            box-shadow: 0 0 30px #E8291B73, 0 4px 20px #000000ad;
            transform: translateY(-2px);
        }

        .btn-start:hover:before {
            opacity: 1;
        }

        .btn-locked {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            padding: 12px 50px;
            background: rgba(255, 255, 255, 0.04);
            border: 1.5px solid var(--muted-2);
            color: var(--muted-2);
            font-size: 0.9rem;
            font-weight: 600;
            border-radius: 6px;
            cursor: not-allowed;
            opacity: 0.6;
            white-space: nowrap;
            text-decoration: none;
        }

        .btn-result {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            padding: 12px 50px;
            background: transparent;
            border: 1.5px solid var(--gold);
            color: var(--gold);
            font-size: 0.9rem;
            font-weight: 600;
            border-radius: 6px;
            text-decoration: none;
            cursor: pointer;
            transition: all 0.3s ease;
            font-family: inherit;
            white-space: nowrap;
            position: relative;
            overflow: hidden;
        }

        .btn-result:before {
            content: "";
            position: absolute;
            inset: 0;
            background: linear-gradient(135deg, rgba(255, 255, 255, 0.15) 0%, transparent 60%);
            opacity: 0;
            transition: opacity 0.3s ease;
        }

        .btn-result:hover {
            background: rgba(244, 197, 66, 0.15);
            border-color: var(--gold);
            transform: translateY(-2px);
        }

        .btn-result:hover:before {
            opacity: 1;
        }

        @media (max-width: 1200px) {
            .assessment-card {
                grid-template-columns: 70px 1fr auto;
                gap: 1.5rem;
            }
            .assessment-stats {
                min-width: 160px;
                gap: 0.6rem;
                font-size: 0.85rem;
            }
            .assessment-action {
                width: 100px;
            }
        }

        @media (max-width: 768px) {
            .assessment-card {
                grid-template-columns: 60px 1fr;
                gap: 1rem;
                padding: 1rem;
            }
            .assessment-right {
                grid-column: 1 / -1;
                flex-direction: column;
                gap: 1rem;
                width: 100%;
                align-items: flex-start;
            }
            .assessment-stats {
                flex-direction: row;
                gap: 1rem;
                width: 100%;
                flex-wrap: wrap;
                min-width: unset;
            }
            .assessment-action {
                width: 100%;
            }
            .btn-start, .btn-locked, .btn-result {
                width: 100%;
            }
        }

        /* =====================================================
           HOW ASSESSMENTS WORK
        ===================================================== */
        .how-section {
            margin-top: 3rem;
            padding-top: 2rem;
            border-top: 1px solid var(--border);
        }

        .how-header h3 {
            font-family: 'Syne', sans-serif;
            font-weight: 700;
            font-size: 1.2rem;
            color: var(--ink-white);
            margin-bottom: 1.5rem;
            display: flex;
            align-items: center;
            gap: 0.6rem;
        }

        .how-header i {
            color: var(--gold);
            font-size: 1.3rem;
        }

        .how-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 1.2rem;
        }

        .how-item {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid var(--border);
            border-radius: var(--radius-sm);
            padding: 1.2rem;
            display: flex;
            flex-direction: column;
            gap: 0.8rem;
            position: relative;
        }

        .how-item-title {
            font-weight: 700;
            font-size: 1rem;
            color: var(--ink-white);
            margin: 0;
        }

        .how-icon {
            position: absolute;
            top: 1.2rem;
            right: 1.2rem;
            width: auto;
            height: auto;
            border-radius: 0;
            background: transparent;
            border: none;
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--red);
            font-size: 1.4rem;
            flex-shrink: 0;
        }

        .how-item-text {
            font-size: 0.85rem;
            color: var(--muted);
            line-height: 1.5;
            margin: 0;
        }

        @media (max-width: 768px) {
            .how-grid { grid-template-columns: 1fr; }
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
      <a href="assessments.php" class="sb-link active"><i class="fa-solid fa-clipboard ic"></i>Assessments</a>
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
      <a href="index.php#contact" class="sb-link" id="sb-contact-link"><i class="fa-solid fa-envelope ic"></i>Contact</a>
    </div>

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
      <a href="index.php#contact"><i class="fa-solid fa-envelope"></i> Contact</a>
    </div>

    <button id="theme-toggle" class="theme-toggle" aria-label="Toggle dark mode">
      <i class="fa-solid fa-moon"></i>
    </button>
  </div>

  <div>
    <?php if (isset($error_message)): ?>
      <div class="error-alert">
        <i class="fa-solid fa-exclamation-circle"></i>
        <span><?php echo htmlspecialchars($error_message); ?></span>
      </div>
    <?php endif; ?>

    <!-- Page Header -->
    <div class="page-header">
      <h1>Prove Your Mastery</h1>
      <p>Test your skills and unlock the next level of expertise</p>
    </div>

    <!-- Statistics Cards -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon">
          <i class="fa-solid fa-clipboard"></i>
        </div>
        <div class="stat-label">Assessments Completed</div>
        <div class="stat-value">
          <?php echo intval($user_stats['completed_assessments']); ?> / <?php echo intval($user_stats['total_assessments']); ?>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon">
          <i class="fa-solid fa-chart-pie"></i>
        </div>
        <div class="stat-label">Average Score</div>
        <div class="stat-value <?php echo $user_stats['average_score'] === 0 ? 'empty' : ''; ?>">
          <?php echo $user_stats['average_score'] > 0 ? intval($user_stats['average_score']) . '%' : '—'; ?>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon">
          <i class="fa-solid fa-bolt"></i>
        </div>
        <div class="stat-label">XP Earned</div>
        <div class="stat-value">
          <?php echo intval($user_stats['total_xp']); ?> / <?php echo intval($user_stats['max_xp']); ?>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon rank-icon">
          <i class="fa-solid <?php echo htmlspecialchars($user_stats['rank_icon'] ?? 'fa-seedling'); ?>"></i>
        </div>
        <div class="stat-label">Current Rank</div>
        <div class="stat-value">
          <?php echo htmlspecialchars($user_stats['current_rank'] ?? 'Novice'); ?>
        </div>
      </div>
    </div>

    <!-- Assessments Section -->
    <div class="section-header">
      <h2>Stage Assessments</h2>
      <p>Progress through assessments to unlock the next stage.</p>
    </div>

    <section class="assessments-grid">
      <?php if (empty($assessments)): ?>
        <p style="color: var(--muted); padding: 2rem; text-align: center;">No assessments available at this time.</p>
      <?php endif; ?>

      <?php foreach ($assessments as $assessment): ?>
        <?php
          $assessment_id = (int) $assessment['id'];
          $stage_id = (int) $assessment['stage_id'];
          $is_locked = is_assessment_locked($assessment_id, $stage_id, $assessments, $assessment_attempts, $pdo);
          $status_info = get_assessment_status($assessment_id, $assessment_attempts, $assessments, intval($assessment['max_attempts']));
          
          $status_class = $status_info['status'];
          if ($is_locked) {
              $status_class = 'locked';
          }
        ?>
        <div class="assessment-card <?php echo htmlspecialchars($status_class); ?>">
          <!-- Left: Icon -->
          <div class="assessment-left">
            <div class="assessment-icon">
              <i class="fa-solid fa-file-lines"></i>
            </div>
            <div class="stage-number">Stage <?php echo str_pad((string) $assessment['stage_order'], 2, '0', STR_PAD_LEFT); ?></div>
          </div>

          <!-- Center: Information -->
          <div class="assessment-center">
            <div class="assessment-header">
              <h3 class="assessment-title"><?php echo htmlspecialchars($assessment['title']); ?></h3>
            </div>
            <p class="assessment-description">
              <?php echo htmlspecialchars($assessment['description']); ?>
            </p>
          </div>

          <!-- Right: Stats and Action -->
          <div class="assessment-right">
            <div class="assessment-stats">
              <div class="stat-row">
                <i class="fa-solid fa-list"></i>
                <span><strong><?php echo intval($assessment['question_count']); ?></strong> questions</span>
              </div>
              <div class="stat-row">
                <i class="fa-solid fa-chart-pie"></i>
                <span>Pass at <strong><?php echo intval($assessment['passing_percentage']); ?>%</strong></span>
              </div>
              <div class="stat-row">
                <i class="fa-solid fa-bolt"></i>
                <span><strong><?php echo intval($assessment['max_xp']); ?></strong> XP</span>
              </div>
              <?php if (!empty($assessment['time_limit_minutes'])): ?>
              <div class="stat-row">
                <i class="fa-solid fa-hourglass"></i>
                <span><strong><?php echo intval($assessment['time_limit_minutes']); ?></strong> min</span>
              </div>
              <?php endif; ?>
            </div>

            <div class="assessment-action">
              <?php if ($is_locked): ?>
                <button class="btn-locked" disabled>
                  <i class="fa-solid fa-lock"></i> Locked
                </button>
              <?php elseif ($status_info['status'] === 'completed'): ?>
                <a href="assessment-attempt.php?id=<?php echo urlencode((string) $assessment_id); ?>" class="btn-result">
                  <i class="fa-solid fa-arrow-right"></i> View Result
                </a>
              <?php else: ?>
                <a href="assessment-attempt.php?id=<?php echo urlencode((string) $assessment_id); ?>" class="btn-start">
                  <i class="fa-solid fa-play"></i> Start
                </a>
              <?php endif; ?>
            </div>
          </div>
        </div>
      <?php endforeach; ?>
    </section>

    <!-- How Assessments Work -->
    <div class="how-section">
      <div class="how-header">
        <h3>
          <i class="fa-solid fa-lightbulb"></i>
          How assessments work
        </h3>
      </div>

      <div class="how-grid">
        <div class="how-item">
          <div class="how-icon">
            <i class="fa-solid fa-check-double"></i>
          </div>
          <h4 class="how-item-title">Complete the previous stage</h4>
          <p class="how-item-text">Each stage assessment becomes available after you complete the previous stage assessment.</p>
        </div>

        <div class="how-item">
          <div class="how-icon">
            <i class="fa-solid fa-bullseye"></i>
          </div>
          <h4 class="how-item-title">Pass with required score</h4>
          <p class="how-item-text">You need to achieve the passing score percentage to successfully complete the assessment.</p>
        </div>

        <div class="how-item">
          <div class="how-icon">
            <i class="fa-solid fa-zap"></i>
          </div>
          <h4 class="how-item-title">Limited attempts</h4>
          <p class="how-item-text">Each assessment allows a limited number of attempts. Use them wisely.</p>
        </div>

        <div class="how-item">
          <div class="how-icon">
            <i class="fa-solid fa-star"></i>
          </div>
          <h4 class="how-item-title">Earn XP and progress</h4>
          <p class="how-item-text">Successful completion rewards you with experience points and unlocks the next stage.</p>
        </div>
      </div>
    </div>
  </div>

</div>

<script>
  // Sidebar toggle
  const menuBtn = document.getElementById('menu-btn');
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sb-overlay');
  const closeBtn = document.getElementById('sb-close');

  menuBtn?.addEventListener('click', () => {
    sidebar.classList.toggle('open');
    overlay.classList.toggle('open');
    menuBtn.setAttribute('aria-expanded', sidebar.classList.contains('open'));
  });

  closeBtn?.addEventListener('click', () => {
    sidebar.classList.remove('open');
    overlay.classList.remove('open');
    menuBtn.setAttribute('aria-expanded', 'false');
  });

  overlay?.addEventListener('click', () => {
    sidebar.classList.remove('open');
    overlay.classList.remove('open');
    menuBtn.setAttribute('aria-expanded', 'false');
  });

  // Topbar scroll effect
  const topbar = document.querySelector('.topbar');
  window.addEventListener('scroll', function() {
    if (window.scrollY > 10) {
      topbar.classList.add('scrolled');
    } else {
      topbar.classList.remove('scrolled');
    }
  });

  // Theme toggle
  const themeToggle = document.getElementById('theme-toggle');
  const html = document.documentElement;
  const savedTheme = localStorage.getItem('theme') || 'dark';
  html.setAttribute('data-theme', savedTheme);
  updateThemeIcon(savedTheme);

  if (themeToggle) {
    themeToggle.addEventListener('click', function () {
      const currentTheme = html.getAttribute('data-theme') || 'dark';
      const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
      html.setAttribute('data-theme', newTheme);
      localStorage.setItem('theme', newTheme);
      updateThemeIcon(newTheme);
    });
  }

  // ---- Sidebar Contact link handling ----
  var sbContactLink = document.getElementById('sb-contact-link');
  if (currentPagePath === 'index.php' && currentHash === '#contact') {
    if (sbContactLink) sbContactLink.classList.add('active');
  }
  if (sbContactLink) {
    sbContactLink.addEventListener('click', function (e) {
      e.preventDefault();
      sbContactLink.classList.add('active');
      window.location.href = 'index.php#contact';
    });
  }
  var sbLinks = document.querySelectorAll('.sb-link:not(#sb-contact-link)');
  sbLinks.forEach(function (link) {
    link.addEventListener('click', function () {
      if (sbContactLink) sbContactLink.classList.remove('active');
    });
  });

  function updateThemeIcon(theme) {
    if (themeToggle) {
      const icon = themeToggle.querySelector('i');
      if (theme === 'dark') {
        icon.classList.remove('fa-sun');
        icon.classList.add('fa-moon');
      } else {
        icon.classList.remove('fa-moon');
        icon.classList.add('fa-sun');
      }
    }
  }
</script>

</body>
</html>
