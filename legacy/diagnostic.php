<?php
session_start();

// Mock session for testing
if (!isset($_SESSION['eleve_nom'])) {
    $_SESSION['eleve_nom'] = 'Test User';
    $_SESSION['eleve_id'] = 1;
}

echo "<h1>DELMX Academy - Diagnostic Check</h1>";
echo "<hr>";

// 1. Check if files exist
echo "<h2>File Existence Check:</h2>";
$files_to_check = [
    'quiz-data.php',
    'course-data.php',
    'quizzes.php',
    'quiz.php',
    'courses.php'
];

foreach ($files_to_check as $file) {
    $exists = file_exists(__DIR__ . '/' . $file);
    $status = $exists ? '✅ EXISTS' : '❌ MISSING';
    echo "<p><strong>$file</strong>: $status</p>";
}

echo "<hr>";

// 2. Check if quiz-data.php can be loaded
echo "<h2>Quiz Data Loading Check:</h2>";
try {
    require_once __DIR__ . '/quiz-data.php';
    require_once __DIR__ . '/course-data.php';
    echo "<p>✅ Files loaded successfully</p>";
    
    // Test getQuizContent function
    if (function_exists('getQuizContent')) {
        echo "<p>✅ getQuizContent() function exists</p>";
        
        $test_quiz = getQuizContent('q1');
        if ($test_quiz) {
            echo "<p>✅ Quiz q1 loaded: " . htmlspecialchars($test_quiz['title']) . "</p>";
            echo "<p>   - Questions: " . count($test_quiz['questions']) . "</p>";
        } else {
            echo "<p>❌ Quiz q1 not found</p>";
        }
    } else {
        echo "<p>❌ getQuizContent() function does not exist</p>";
    }
} catch (Exception $e) {
    echo "<p>❌ Error loading files: " . htmlspecialchars($e->getMessage()) . "</p>";
}

echo "<hr>";

// 3. List all available quizzes
echo "<h2>Available Quizzes:</h2>";
try {
    $quiz_ids = ['q1', 'q2', 'sql-q1', 'sql-q2', 'pd-q1', 'pd-q2', 'dp-q1', 'dp-q2', 'st-q1', 'st-q2', 'ca-q1', 'ca-q2', 'tm-q1', 'tm-q2'];
    
    echo "<ul>";
    foreach ($quiz_ids as $qid) {
        $quiz = getQuizContent($qid);
        if ($quiz) {
            echo "<li>✅ <strong>$qid</strong>: " . htmlspecialchars($quiz['title']) . " (" . count($quiz['questions']) . " questions)</li>";
        } else {
            echo "<li>❌ <strong>$qid</strong>: NOT FOUND</li>";
        }
    }
    echo "</ul>";
} catch (Exception $e) {
    echo "<p>❌ Error: " . htmlspecialchars($e->getMessage()) . "</p>";
}

echo "<hr>";

// 4. Test quiz navigation links
echo "<h2>Test Quiz Links:</h2>";
echo "<p>Click any link to test if quiz page loads:</p>";
echo "<ul>";
foreach (['q1', 'q2', 'sql-q1', 'pd-q1'] as $qid) {
    echo "<li><a href='quiz.php?id=" . urlencode($qid) . "' target='_blank'>quiz.php?id=$qid</a></li>";
}
echo "</ul>";

echo "<hr>";

// 5. Go back to quizzes
echo "<p><a href='quizzes.php' style='font-size: 18px; font-weight: bold;'>← Back to Quizzes</a></p>";
?>