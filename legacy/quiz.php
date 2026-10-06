<?php
session_start();

// ─── Require authentication ───────────────────────────────────────────────
require_once __DIR__ . '/config/database.php';
require_once __DIR__ . '/includes/auth.php';
require_once __DIR__ . '/quiz-data.php';
require_once __DIR__ . '/course-data.php';
require_authentication();
$eleve_nom = $_SESSION['eleve_nom'];
$eleve_id  = $_SESSION['eleve_id'] ?? null;

$quiz_id = isset($_GET['id']) ? preg_replace('/[^a-z0-9\-]/', '', strtolower((string) $_GET['id'])) : '';
$quiz = $quiz_id !== '' ? getQuizContent($quiz_id) : null;

if (!$quiz) {
    header('Location: quizzes.php');
    exit();
}

$course = getCourseMeta($quiz['course_id']);
$total_questions = count($quiz['questions']);

// TODO (DB): once connected, INSERT a new row in user_quiz_attempts here
// (user_id, quiz_id, statut='not_started') and record each answer into
// quiz_attempt_answers as the student progresses — the quiz UI below is
// built to support that without any markup changes, it just needs the
// scoring logic wired to real POST handling instead of running client-side.
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title><?= htmlspecialchars($quiz['title']) ?> — DELMX</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@500;700;800&family=Inter:wght@400;500;600&family=Space+Mono:wght@700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
<style>
  :root {
    --bg-1: #160705; --bg-2: #0D0605; --sidebar-bg: #120807;
    --ink: #F5E9E5; --ink-white: #F4F6FB; --muted: #B08076; --muted-2: #8A6157; --border: #4A2C24;
    --red: #E8291B; --amber: #F2A838; --gold: #F4C542; --purple: #A466E8; --blue: #4C8EF7; --teal: #2FBF9F;
    --radius: 14px; --radius-sm: 8px;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html { scrollbar-width: none; -ms-overflow-style: none; } html::-webkit-scrollbar { display: none; }
  body { font-family: 'Inter', sans-serif; color: var(--ink); background-color: var(--bg-2); min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 2rem 1.25rem; }
  a { color: inherit; }

  .quiz-shell { width: 100%; max-width: 620px; }

  .quiz-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1.2rem; gap: 1rem; flex-wrap: wrap; }
  .quiz-exit {
    display: inline-flex; align-items: center; gap: 0.5rem; font-size: 0.82rem; color: var(--ink);
    text-decoration: none; background: transparent; border: 1px solid var(--border); border-radius: var(--radius-sm);
    padding: 0.5rem 0.95rem; transition: border-color 0.5s ease, color 0.5s ease, transform 0.5s ease;
  }
  .quiz-exit:hover { border-color: var(--red); color: var(--gold); transform: translateY(-2px); }
  .quiz-course-tag { display: inline-flex; align-items: center; gap: 0.45rem; font-size: 0.78rem; color: var(--ink); background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: 999px; padding: 0.4rem 0.85rem; }
  .quiz-course-tag i { color: var(--amber); font-size: 0.76rem; }

  .quiz-progress-bar { height: 6px; border-radius: 999px; background: var(--border); overflow: hidden; margin-bottom: 1.6rem; }
  .quiz-progress-fill { height: 100%; background: var(--red); border-radius: 999px; transition: width 0.35s ease; }

  .quiz-card {
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); border-radius: var(--radius);
    padding: 2rem 1.9rem;
  }
  .quiz-qnum { font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted-2); margin-bottom: 0.8rem; font-family: 'Space Mono', monospace; }
  .quiz-question { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.2rem; color: var(--ink-white); margin-bottom: 1.6rem; line-height: 1.4; }

  .quiz-choice {
    display: flex; align-items: center; gap: 0.8rem; width: 100%; text-align: left;
    background: rgba(255,255,255,0.02); border: 1px solid var(--border); border-radius: var(--radius-sm);
    padding: 0.85rem 1rem; margin-bottom: 0.7rem; cursor: pointer; font-family: inherit; font-size: 0.92rem; color: var(--ink);
    transition: border-color 0.25s ease, background 0.25s ease;
  }
  .quiz-choice:hover:not(:disabled) { border-color: var(--gold); background: rgba(244,197,66,0.05); }
  .quiz-choice .qc-letter { width: 26px; height: 26px; border-radius: 50%; background: rgba(255,255,255,0.05); border: 1px solid var(--border); display: flex; align-items: center; justify-content: center; font-size: 0.78rem; font-weight: 700; flex-shrink: 0; }
  .quiz-choice.is-selected { border-color: var(--gold); background: rgba(244,197,66,0.08); }
  .quiz-choice.is-selected .qc-letter { background: var(--gold); color: #3A2A00; border-color: var(--gold); }
  .quiz-choice.is-correct { border-color: var(--teal); background: rgba(47,191,159,0.1); }
  .quiz-choice.is-correct .qc-letter { background: var(--teal); color: #072620; border-color: var(--teal); }
  .quiz-choice.is-wrong { border-color: var(--red); background: rgba(232,41,27,0.08); }
  .quiz-choice.is-wrong .qc-letter { background: var(--red); color: #1A0906; border-color: var(--red); }
  .quiz-choice:disabled { cursor: default; }

  .quiz-feedback { display: none; flex-direction: column; gap: 0.5rem; font-size: 0.88rem; padding: 0.85rem 1rem; border-radius: var(--radius-sm); margin: 1rem 0 0.4rem; }
  .quiz-feedback.visible { display: flex; }
  .quiz-feedback-headline { font-weight: 600; }
  .quiz-feedback-explanation { font-size: 0.85rem; font-weight: 400; color: var(--muted-2); line-height: 1.6; }
  .quiz-feedback.is-correct { background: rgba(47,191,159,0.1); border: 1px solid rgba(47,191,159,0.35); color: var(--teal); }
  .quiz-feedback.is-wrong { background: rgba(232,41,27,0.08); border: 1px solid rgba(232,41,27,0.3); color: #FF8A7A; }

  .quiz-actions { display: flex; justify-content: flex-end; margin-top: 1.4rem; }
  .btn-primary {
    background: var(--red); color: #1A0906; border: none; font-weight: 700; font-size: 0.9rem;
    padding: 0.8rem 1.6rem; border-radius: var(--radius-sm); cursor: pointer; font-family: inherit;
    text-decoration: none; display: inline-flex; align-items: center; gap: 0.5rem;
    transition: background 0.5s ease, transform 0.5s ease;
  }
  .btn-primary:hover { background: #F5321F; transform: translateY(-2px); }
  .btn-primary:disabled { opacity: 0.4; cursor: not-allowed; transform: none; }
  .btn-ghost {
    background: transparent; border: 1px solid var(--border); color: var(--ink); font-size: 0.88rem;
    font-family: inherit; padding: 0.75rem 1.5rem; border-radius: var(--radius-sm); cursor: pointer;
    text-decoration: none; transition: border-color 0.5s ease;
  }
  .btn-ghost:hover { border-color: var(--gold); color: var(--gold); }

  /* ---------- Results screen ---------- */
  .quiz-results { text-align: center; padding: 1rem 0.5rem; }
  .quiz-score-ring-wrap { position: relative; width: 130px; height: 130px; margin: 0 auto 1.4rem; }
  .quiz-score-ring-wrap svg { transform: rotate(-90deg); }
  .quiz-score-pct { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; flex-direction: column; }
  .quiz-score-pct .num { font-family: 'Space Mono', monospace; font-weight: 700; font-size: 1.7rem; color: var(--ink-white); }
  .quiz-score-pct .label { font-size: 0.66rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted-2); }
  .quiz-results h2 { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.4rem; color: var(--ink-white); margin-bottom: 0.5rem; }
  .quiz-results p { color: var(--muted-2); font-size: 0.9rem; margin-bottom: 1.6rem; }
  .quiz-results-actions { display: flex; gap: 0.7rem; justify-content: center; flex-wrap: wrap; }

  [hidden] { display: none !important; }

  @media (max-width: 560px) {
    .quiz-card { padding: 1.5rem 1.3rem; }
    .quiz-actions { justify-content: stretch; }
    .quiz-actions .btn-primary { width: 100%; justify-content: center; }
    .quiz-results-actions { flex-direction: column; }
  }
</style>
</head>
<body>

<div class="quiz-shell">
  <div class="quiz-top">
    <a href="quizzes.php" class="quiz-exit"><i class="fa-solid fa-arrow-left"></i> Exit Quiz</a>
    <?php if ($course): ?><span class="quiz-course-tag"><i class="<?= htmlspecialchars($course['icon']) ?>"></i> <?= htmlspecialchars($course['title']) ?></span><?php endif; ?>
  </div>

  <div class="quiz-progress-bar"><div class="quiz-progress-fill" id="quiz-progress-fill" style="width:0%"></div></div>

  <!-- ========== Question view ========== -->
  <div class="quiz-card" id="quiz-question-view">
    <div class="quiz-qnum" id="quiz-qnum">Question 1 of <?= $total_questions ?></div>
    <div class="quiz-question" id="quiz-question-text"></div>
    <div id="quiz-choices"></div>
    <div class="quiz-feedback" id="quiz-feedback"></div>
    <div class="quiz-actions">
      <button type="button" class="btn-primary" id="quiz-next-btn" disabled>Submit Answer</button>
    </div>
  </div>

  <!-- ========== Results view ========== -->
  <div class="quiz-card quiz-results" id="quiz-results-view" hidden>
    <div class="quiz-score-ring-wrap">
      <svg width="130" height="130">
        <circle cx="65" cy="65" r="55" fill="none" stroke="var(--border)" stroke-width="9"/>
        <circle id="quiz-score-ring" cx="65" cy="65" r="55" fill="none" stroke="var(--teal)" stroke-width="9" stroke-linecap="round" stroke-dasharray="346" stroke-dashoffset="346"/>
      </svg>
      <div class="quiz-score-pct"><span class="num" id="quiz-score-num">0%</span><span class="label">Score</span></div>
    </div>
    <h2 id="quiz-results-title">Quiz Complete</h2>
    <p id="quiz-results-sub">You got <span id="quiz-score-fraction">0/0</span> correct.</p>
    <div class="quiz-results-actions">
      <button type="button" class="btn-ghost" id="quiz-retry-btn"><i class="fa-solid fa-rotate-right"></i> Retry Quiz</button>
      <a href="quizzes.php" class="btn-primary">Back to Quizzes <i class="fa-solid fa-arrow-right"></i></a>
    </div>
  </div>
</div>

<script>
(function () {
  // Question data rendered server-side into a safe JS literal (already
  // HTML-escaped values only — no raw user input is ever included here).
  var QUESTIONS = <?= json_encode(array_map(function ($q) {
      return [
          'q' => $q['q'], 'choices' => $q['choices'], 'correct' => $q['correct'],
          'explanation' => $q['explanation'] ?? null,
          'difficulty' => $q['difficulty'] ?? null,
      ];
  }, $quiz['questions']), JSON_UNESCAPED_SLASHES) ?>;

  var current = 0;
  var selected = null;
  var answered = false;
  var correctCount = 0;
  var letters = ['A', 'B', 'C', 'D', 'E', 'F'];

  var qnumEl = document.getElementById('quiz-qnum');
  var qtextEl = document.getElementById('quiz-question-text');
  var choicesEl = document.getElementById('quiz-choices');
  var feedbackEl = document.getElementById('quiz-feedback');
  var nextBtn = document.getElementById('quiz-next-btn');
  var progressFill = document.getElementById('quiz-progress-fill');
  var questionView = document.getElementById('quiz-question-view');
  var resultsView = document.getElementById('quiz-results-view');

  function renderQuestion() {
    var item = QUESTIONS[current];
    selected = null;
    answered = false;
    qnumEl.textContent = 'Question ' + (current + 1) + ' of ' + QUESTIONS.length;
    qtextEl.textContent = item.q;
    progressFill.style.width = (current / QUESTIONS.length * 100) + '%';

    choicesEl.innerHTML = '';
    item.choices.forEach(function (choiceText, i) {
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'quiz-choice';

      var letterSpan = document.createElement('span');
      letterSpan.className = 'qc-letter';
      letterSpan.textContent = letters[i];

      var labelSpan = document.createElement('span');
      labelSpan.textContent = choiceText;

      btn.appendChild(letterSpan);
      btn.appendChild(labelSpan);
      btn.addEventListener('click', function () { selectChoice(i, btn); });
      choicesEl.appendChild(btn);
    });

    feedbackEl.classList.remove('visible', 'is-correct', 'is-wrong');
    nextBtn.disabled = true;
    nextBtn.textContent = 'Submit Answer';
  }

  function selectChoice(index, btnEl) {
    if (answered) return;
    selected = index;
    Array.prototype.forEach.call(choicesEl.children, function (el) { el.classList.remove('is-selected'); });
    btnEl.classList.add('is-selected');
    nextBtn.disabled = false;
  }

  function submitAnswer() {
    if (selected === null || answered) return;
    answered = true;
    var item = QUESTIONS[current];
    var isCorrect = selected === item.correct;
    if (isCorrect) correctCount++;

    Array.prototype.forEach.call(choicesEl.children, function (el, i) {
      el.disabled = true;
      if (i === item.correct) el.classList.add('is-correct');
      else if (i === selected) el.classList.add('is-wrong');
    });

    feedbackEl.classList.add('visible', isCorrect ? 'is-correct' : 'is-wrong');
    feedbackEl.innerHTML = '';

    var headline = document.createElement('div');
    headline.className = 'quiz-feedback-headline';
    var icon = document.createElement('i');
    icon.className = isCorrect ? 'fa-solid fa-circle-check' : 'fa-solid fa-circle-xmark';
    headline.appendChild(icon);
    headline.appendChild(document.createTextNode(' ' + (isCorrect ? 'Correct!' : 'Not quite — the correct answer is highlighted above.')));
    feedbackEl.appendChild(headline);

    if (item.explanation) {
      var explanationEl = document.createElement('div');
      explanationEl.className = 'quiz-feedback-explanation';
      explanationEl.textContent = item.explanation;
      feedbackEl.appendChild(explanationEl);
    }

    nextBtn.disabled = false;
    nextBtn.textContent = (current === QUESTIONS.length - 1) ? 'See Results' : 'Next Question';
  }

  function showResults() {
    questionView.hidden = true;
    resultsView.hidden = false;
    progressFill.style.width = '100%';

    var pct = Math.round((correctCount / QUESTIONS.length) * 100);
    document.getElementById('quiz-score-num').textContent = pct + '%';
    document.getElementById('quiz-score-fraction').textContent = correctCount + '/' + QUESTIONS.length;

    var circumference = 346;
    var ring = document.getElementById('quiz-score-ring');
    ring.style.stroke = pct >= 70 ? 'var(--teal)' : (pct >= 40 ? 'var(--amber)' : 'var(--red)');
    ring.setAttribute('stroke-dashoffset', String(circumference - (circumference * pct / 100)));

    var titleEl = document.getElementById('quiz-results-title');
    titleEl.textContent = pct >= 70 ? 'Nice work!' : 'Quiz Complete';

    // TODO (DB): POST correctCount/QUESTIONS.length to the server here to
    // store a real user_quiz_attempts row instead of only reflecting the
    // score in the UI for this session.
  }

  nextBtn.addEventListener('click', function () {
    if (!answered) { submitAnswer(); return; }
    if (current < QUESTIONS.length - 1) { current++; renderQuestion(); }
    else { showResults(); }
  });

  document.getElementById('quiz-retry-btn').addEventListener('click', function () {
    current = 0; correctCount = 0;
    questionView.hidden = false; resultsView.hidden = true;
    renderQuestion();
  });

  renderQuestion();
})();
</script>

</body>
</html>