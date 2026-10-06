<?php
session_start();
require_once __DIR__ . '/config/db.php';

// ─── Session ─────────────────────────────────────────────────────────
if (isset($_SESSION['eleve_nom'])) {
    header('Location: index.php');
    exit();
}

// Le token voyage uniquement dans l'URL (lien envoyé par email), jamais en
// localStorage/sessionStorage/cookie côté client. On le fait juste
// transiter par un champ caché du formulaire pour la soumission.
$token = trim($_GET['token'] ?? $_POST['token'] ?? '');

$erreur = '';
$reussi = false;
$diag = null; // Dev-only diagnostic string, only ever shown when APP_DEBUG=true.

$pdo = getPDO();
$token_valide = false;
$reset_row = null;

if ($token !== '') {
    if (!$pdo) {
        error_log('[DELMX][RESET] Aborted: no database connection.');
        $diag = 'No database connection — check DB_* in .env and that MySQL is running in WAMP.';
    } else {
        try {
            $tokenHash = hash('sha256', $token);
            $stmt = $pdo->prepare(
                'SELECT id, user_id, expires_at, used FROM password_resets
                 WHERE token_hash = :token_hash LIMIT 1'
            );
            $stmt->execute(['token_hash' => $tokenHash]);
            $reset_row = $stmt->fetch();

            if ($reset_row && (int) $reset_row['used'] === 0 && strtotime($reset_row['expires_at']) > time()) {
                $token_valide = true;
            }
        } catch (PDOException $e) {
            error_log('[DELMX][RESET] Token lookup failed: ' . $e->getMessage());
            $diag = 'Database query failed — see PHP error log. Has sql/password_resets.sql been run?';
        }
    }
}

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['action']) && $_POST['action'] === 'reset_password' && $token_valide) {
    $mdp = $_POST['password'] ?? '';
    $mdp_confirm = $_POST['password_confirm'] ?? '';

    $regle_ok = strlen($mdp) >= 8 && strlen($mdp) <= 32
        && preg_match('/[a-z]/', $mdp) && preg_match('/[A-Z]/', $mdp)
        && preg_match('/[0-9]/', $mdp) && preg_match('/[^a-zA-Z0-9]/', $mdp);

    if ($mdp === '' || $mdp_confirm === '') {
        $erreur = 'Please fill in both password fields.';
    } elseif (!$regle_ok) {
        $erreur = 'Password must be 8-32 characters with an uppercase letter, a lowercase letter, a number, and a symbol.';
    } elseif ($mdp !== $mdp_confirm) {
        $erreur = 'Passwords do not match.';
    } else {
        try {
            $hash = password_hash($mdp, PASSWORD_DEFAULT); // Never store plaintext.
            $pdo->beginTransaction();

            // NOTE : adapter la colonne mot_de_passe_hash si votre table
            // `eleves` réelle utilise un autre nom.
            $update = $pdo->prepare('UPDATE eleves SET mot_de_passe_hash = :hash WHERE id = :id');
            $update->execute(['hash' => $hash, 'id' => $reset_row['user_id']]);

            // Single-use: mark this token consumed so it can never be replayed.
            $consume = $pdo->prepare('UPDATE password_resets SET used = 1 WHERE id = :id');
            $consume->execute(['id' => $reset_row['id']]);

            $pdo->commit();
            $reussi = true;
        } catch (PDOException $e) {
            if ($pdo->inTransaction()) {
                $pdo->rollBack();
            }
            error_log('[DELMX][RESET] Password update failed: ' . $e->getMessage());
            $erreur = 'Something went wrong updating your password. Please try again.';
        }
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Reset Password — DELMX</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@500;700;800&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
<style>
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
    --gold: #F4C542;
    --radius: 14px;
    --radius-sm: 8px;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }
  html { scrollbar-width: none; -ms-overflow-style: none; }
  html::-webkit-scrollbar { display: none; }

  body {
    font-family: 'Inter', sans-serif;
    color: var(--ink);
    background-color: var(--bg-2);
    min-height: 100vh;
    display: flex; align-items: center; justify-content: center;
    padding: 2rem 1.25rem;
    position: relative;
  }
  a { color: inherit; }

  .back-home {
    position: absolute; top: 1.75rem; left: 1.75rem; z-index: 2;
    display: inline-flex; align-items: center; gap: 0.5rem;
    background: rgba(255,255,255,0.03); border: 1px solid var(--border); color: var(--muted);
    font-size: 0.82rem; font-family: inherit; padding: 0.55rem 1rem; border-radius: 999px;
    text-decoration: none; transition: color 0.2s ease, border-color 0.2s ease;
  }
  .back-home:hover { color: var(--gold); border-color: var(--gold); }

  .auth-card {
    position: relative; z-index: 1;
    width: 100%; max-width: 420px;
    background: rgba(255,255,255,0.03); -webkit- border: 1px solid var(--border); border-radius: var(--radius);
    padding: 2.25rem 2rem 2rem;
    text-align: center;
  }

  .auth-eyebrow { font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.16em; color: var(--red); margin-bottom: 1.1rem; }

  .auth-logo { display: flex; justify-content: center; margin-bottom: 1rem; }

  .auth-card h1 {
    font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.9rem; line-height: 1.15;
    color: var(--ink-white); margin-bottom: 0.6rem;
  }
  .auth-card .sub { color: var(--muted-2); font-size: 0.88rem; margin-bottom: 1.6rem; line-height: 1.6; }

  .field { text-align: left; margin-bottom: 1.1rem; }
  .field label {
    display: block; font-size: 0.68rem; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.06em; color: var(--muted-2); margin-bottom: 0.45rem;
  }
  .field-input { position: relative; }
  .field-input i.fi-left {
    position: absolute; left: 0.9rem; top: 50%; transform: translateY(-50%);
    color: var(--muted-2); font-size: 0.85rem;
  }
  .field-input input {
    width: 100%; background: rgba(255,255,255,0.03); border: 1px solid var(--border);
    border-radius: var(--radius-sm); padding: 0.7rem 0.9rem 0.7rem 2.4rem;
    color: var(--ink); font-family: inherit; font-size: 0.88rem;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
  }
  .field-input input::placeholder { color: var(--muted-2); }
  .field-input input:focus { outline: none; border-color: var(--red); box-shadow: 0 0 16px rgba(232,41,27,0.28); }
  .field-input .toggle-pw {
    position: absolute; right: 0.9rem; top: 50%; transform: translateY(-50%);
    background: none; border: none; color: var(--muted-2); cursor: pointer; font-size: 0.85rem;
  }
  .field-hint { font-size: 0.72rem; color: var(--muted-2); margin-top: 0.5rem; line-height: 1.5; }
  .field-hint.match-ok { color: #2FBF9F; }
  .field-hint.match-bad { color: #FCA5A5; }

  .btn-submit {
    display: flex; align-items: center; justify-content: center; gap: 0.55rem;
    width: 100%; background: var(--red); color: #1A0906; border: none; font-weight: 700;
    font-size: 0.9rem; padding: 0.85rem; border-radius: var(--radius-sm); cursor: pointer;
    font-family: inherit; text-decoration: none; transition: background 0.5s ease, transform 0.5s ease;
  }
  .btn-submit:hover { background: #F5321F; transform: translateY(-2px); box-shadow: 0 8px 20px rgba(232,41,27,0.4), 0 0 20px rgba(232,41,27,0.35); }
  .btn-submit:disabled { opacity: 0.55; cursor: not-allowed; transform: none; box-shadow: none; }

  .switch-line { font-size: 0.85rem; color: var(--muted-2); margin-top: 1.3rem; }
  .switch-line a { color: var(--gold); font-weight: 700; text-decoration: none; }
  .switch-line a:hover { text-decoration: underline; }

  .secure-note { margin-top: 1.3rem; padding-top: 1.1rem; border-top: 1px solid var(--border); font-size: 0.68rem; color: var(--muted-2); letter-spacing: 0.08em; text-transform: uppercase; }

  .alert-error {
    background: rgba(220,38,38,0.14); border: 1px solid rgba(220,38,38,0.45); color: #FCA5A5;
    font-size: 0.82rem; padding: 0.7rem 0.9rem; border-radius: var(--radius-sm);
    margin-bottom: 1.1rem; text-align: left; display: flex; align-items: center; gap: 0.5rem;
  }

  /* ---------- Success / invalid-link states ---------- */
  .success-icon {
    width: 60px; height: 60px; margin: 0 auto 1.3rem; border-radius: 50%;
    background: rgba(47,191,159,0.12); border: 1px solid rgba(47,191,159,0.4); color: #2FBF9F;
    display: flex; align-items: center; justify-content: center; font-size: 1.5rem;
  }
  .warn-icon {
    width: 60px; height: 60px; margin: 0 auto 1.3rem; border-radius: 50%;
    background: rgba(242,168,56,0.12); border: 1px solid rgba(242,168,56,0.4); color: var(--amber);
    display: flex; align-items: center; justify-content: center; font-size: 1.5rem;
  }
</style>
</head>
<body>

<a href="index.php" class="back-home"><i class="fa-solid fa-arrow-left"></i> Back to Home</a>

<div class="auth-card">
  <div class="auth-eyebrow">Authenticate</div>

  <div class="auth-logo">
    <img src="assets/delmx-logo.png" alt="DELMX logo" width="38" height="38" style="display:block;">
  </div>

  <?php if (!$token_valide): ?>

    <div class="warn-icon"><i class="fa-solid fa-link-slash"></i></div>
    <h1>Invalid or Expired Link</h1>
    <p class="sub">This password reset link is no longer valid. Request a new one to continue.</p>

    <?php if ($diag !== null && env('APP_DEBUG', 'false') === 'true'): ?>
      <div class="alert-error"><i class="fa-solid fa-bug"></i> DEV MODE: <?= htmlspecialchars($diag) ?></div>
    <?php endif; ?>

    <a href="forgot-password.php" class="btn-submit"><i class="fa-solid fa-arrow-rotate-right"></i> Request a New Link</a>

  <?php elseif ($reussi): ?>

    <div class="success-icon"><i class="fa-solid fa-circle-check"></i></div>
    <h1>Password Reset</h1>
    <p class="sub">Your password has been updated. You can now sign in with your new password.</p>

    <a href="login.php" class="btn-submit"><i class="fa-solid fa-right-to-bracket"></i> Sign In</a>

  <?php else: ?>

    <h1>Reset Your Password</h1>
    <p class="sub">Choose a new password for your account.</p>

    <?php if ($erreur): ?>
      <div class="alert-error"><i class="fa-solid fa-triangle-exclamation"></i> <?= htmlspecialchars($erreur) ?></div>
    <?php endif; ?>

    <form method="POST" action="reset-password.php" id="reset-form">
      <input type="hidden" name="action" value="reset_password">
      <input type="hidden" name="token" value="<?= htmlspecialchars($token) ?>">

      <div class="field">
        <label for="password">New Password</label>
        <div class="field-input">
          <i class="fa-solid fa-lock fi-left"></i>
          <input type="password" id="password" name="password" placeholder="Enter a new password" required>
          <button type="button" class="toggle-pw" id="toggle-pw" aria-label="Show password"><i class="fa-solid fa-eye"></i></button>
        </div>
        <p class="field-hint">8-32 characters, mixed case, a number, and a symbol.</p>
      </div>

      <div class="field">
        <label for="password_confirm">Confirm Password</label>
        <div class="field-input">
          <i class="fa-solid fa-lock fi-left"></i>
          <input type="password" id="password_confirm" name="password_confirm" placeholder="Re-enter your new password" required>
        </div>
        <p class="field-hint" id="match-hint"></p>
      </div>

      <button type="submit" class="btn-submit" id="submit-btn"><i class="fa-solid fa-shield-halved"></i> Reset Password</button>
    </form>

    <p class="switch-line">Remembered it after all? <a href="login.php">Sign in</a></p>

  <?php endif; ?>

  <div class="secure-note">Secure Recovery</div>
</div>

<script>
(function () {
  var toggleBtn = document.getElementById('toggle-pw');
  var pwInput = document.getElementById('password');
  if (toggleBtn && pwInput) {
    toggleBtn.addEventListener('click', function () {
      var isPassword = pwInput.type === 'password';
      pwInput.type = isPassword ? 'text' : 'password';
      toggleBtn.innerHTML = isPassword ? '<i class="fa-solid fa-eye-slash"></i>' : '<i class="fa-solid fa-eye"></i>';
      toggleBtn.setAttribute('aria-label', isPassword ? 'Hide password' : 'Show password');
    });
  }

  // ---- Live client-side check that both passwords match — the server
  // still re-validates on submit, this is just faster feedback. ----
  var confirmInput = document.getElementById('password_confirm');
  var matchHint = document.getElementById('match-hint');
  var submitBtn = document.getElementById('submit-btn');
  if (pwInput && confirmInput && matchHint) {
    function checkMatch() {
      if (confirmInput.value === '') {
        matchHint.textContent = '';
        matchHint.className = 'field-hint';
        return;
      }
      var matches = confirmInput.value === pwInput.value;
      matchHint.textContent = matches ? 'Passwords match.' : "Passwords don't match yet.";
      matchHint.className = 'field-hint ' + (matches ? 'match-ok' : 'match-bad');
    }
    pwInput.addEventListener('input', checkMatch);
    confirmInput.addEventListener('input', checkMatch);
  }
})();
</script>

</body>
</html>