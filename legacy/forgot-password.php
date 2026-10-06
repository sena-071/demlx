<?php
session_start();
require_once __DIR__ . '/config/db.php';
require_once __DIR__ . '/config/mailer.php';

// ─── Session ─────────────────────────────────────────────────────────
if (isset($_SESSION['eleve_nom'])) {
    header('Location: index.php');
    exit();
}

$erreur = '';
$envoye = false;
$diag = null; // Dev-only diagnostic string, only ever shown when APP_DEBUG=true.

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['action']) && $_POST['action'] === 'forgot_password') {
    $email = trim($_POST['email'] ?? '');

    if ($email === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
        $erreur = 'Please enter a valid email address.';
    } else {
        $pdo = getPDO();

        if (!$pdo) {
            // No database connection — can't look up a user or store a
            // token. Still show the generic success message to the
            // visitor (never reveal backend state), but log/flag it.
            error_log('[DELMX][RESET] Aborted: no database connection.');
            $diag = 'No database connection — check DB_* in .env and that MySQL is running in WAMP.';
        } else {
            try {
                // NOTE : adapter les noms de colonnes ci-dessous si votre
                // table `eleves` réelle diffère (id / nom / email).
                $stmt = $pdo->prepare('SELECT id, nom FROM eleves WHERE email = :email LIMIT 1');
                $stmt->execute(['email' => $email]);
                $utilisateur = $stmt->fetch();

                if ($utilisateur) {
                    $token = bin2hex(random_bytes(32)); // 64 hex chars — never stored raw.
                    $tokenHash = hash('sha256', $token);
                    $expireLe = (new DateTime('+60 minutes'))->format('Y-m-d H:i:s');

                    $insert = $pdo->prepare(
                        'INSERT INTO password_resets (user_id, token_hash, expires_at, used)
                         VALUES (:user_id, :token_hash, :expires_at, 0)'
                    );
                    $insert->execute([
                        'user_id'    => $utilisateur['id'],
                        'token_hash' => $tokenHash,
                        'expires_at' => $expireLe,
                    ]);

                    // Build the reset URL from the actual current request —
                    // never a hardcoded/invented domain.
                    $scheme = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? 'https' : 'http';
                    $host = $_SERVER['HTTP_HOST'] ?? 'localhost';
                    $basePath = rtrim(str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'] ?? '')), '/');
                    $resetUrl = "{$scheme}://{$host}{$basePath}/reset-password.php?token=" . urlencode($token);

                    $resultat = sendPasswordResetEmail($email, $utilisateur['nom'] ?? '', $resetUrl);
                    if (!$resultat['ok']) {
                        // Logged already inside sendPasswordResetEmail(); surface a
                        // short diagnostic on-page ONLY in APP_DEBUG mode.
                        $diag = 'Email send failed: ' . $resultat['error'];
                    }
                }
                // If no user was found: do nothing, log nothing user-identifying,
                // and fall through to the same success message below.
            } catch (PDOException $e) {
                error_log('[DELMX][RESET] Query failed: ' . $e->getMessage());
                $diag = 'Database query failed — see PHP error log. Has sql/password_resets.sql been run?';
            }
        }

        $envoye = true;
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Forgot Password — DELMX</title>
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
  .field-hint { font-size: 0.72rem; color: var(--muted-2); margin-top: 0.5rem; line-height: 1.5; }

  .btn-submit {
    display: flex; align-items: center; justify-content: center; gap: 0.55rem;
    width: 100%; background: var(--red); color: #1A0906; border: none; font-weight: 700;
    font-size: 0.9rem; padding: 0.85rem; border-radius: var(--radius-sm); cursor: pointer;
    font-family: inherit; text-decoration: none; transition: background 0.5s ease, transform 0.5s ease;
  }
  .btn-submit:hover { background: #F5321F; transform: translateY(-2px); box-shadow: 0 8px 20px rgba(232,41,27,0.4), 0 0 20px rgba(232,41,27,0.35); }

  .switch-line { font-size: 0.85rem; color: var(--muted-2); margin-top: 1.3rem; }
  .switch-line a { color: var(--gold); font-weight: 700; text-decoration: none; }
  .switch-line a:hover { text-decoration: underline; }

  .secure-note { margin-top: 1.3rem; padding-top: 1.1rem; border-top: 1px solid var(--border); font-size: 0.68rem; color: var(--muted-2); letter-spacing: 0.08em; text-transform: uppercase; }

  .alert-error {
    background: rgba(220,38,38,0.14); border: 1px solid rgba(220,38,38,0.45); color: #FCA5A5;
    font-size: 0.82rem; padding: 0.7rem 0.9rem; border-radius: var(--radius-sm);
    margin-bottom: 1.1rem; text-align: left; display: flex; align-items: center; gap: 0.5rem;
  }

  /* ---------- Success state ---------- */
  .success-icon {
    width: 60px; height: 60px; margin: 0 auto 1.3rem; border-radius: 50%;
    background: rgba(47,191,159,0.12); border: 1px solid rgba(47,191,159,0.4); color: #2FBF9F;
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

  <?php if ($envoye): ?>

    <div class="success-icon"><i class="fa-solid fa-envelope-circle-check"></i></div>
    <h1>Check Your Email</h1>
    <p class="sub">If that email is linked to a DELMX account, a reset link is on its way. It expires in 60 minutes, so grab it soon.</p>

    <?php if ($diag !== null && env('APP_DEBUG', 'false') === 'true'): ?>
      <div class="alert-error"><i class="fa-solid fa-bug"></i> DEV MODE: <?= htmlspecialchars($diag) ?></div>
    <?php endif; ?>

    <a href="login.php" class="btn-submit"><i class="fa-solid fa-arrow-left"></i> Back to Sign In</a>

  <?php else: ?>

    <h1>Forgot Password?</h1>
    <p class="sub">Enter the email on your account and we'll send you a link to reset your password.</p>

    <?php if ($erreur): ?>
      <div class="alert-error"><i class="fa-solid fa-triangle-exclamation"></i> <?= htmlspecialchars($erreur) ?></div>
    <?php endif; ?>

    <form method="POST" action="forgot-password.php">
      <input type="hidden" name="action" value="forgot_password">

      <div class="field">
        <label for="email">Email</label>
        <div class="field-input">
          <i class="fa-solid fa-envelope fi-left"></i>
          <input type="email" id="email" name="email" placeholder="Enter your email" required>
        </div>
        <p class="field-hint">We'll only use this to send your reset link.</p>
      </div>

      <button type="submit" class="btn-submit"><i class="fa-solid fa-paper-plane"></i> Send Reset Link</button>
    </form>

    <p class="switch-line">Remembered it? <a href="login.php">Sign in</a></p>

  <?php endif; ?>

  <div class="secure-note">Secure Recovery</div>
</div>

</body>
</html>