<?php
session_start();
require_once __DIR__ . '/config/database.php';

// ─── Already logged in ────────────────────────────────────────────────
if (isset($_SESSION['user_id'])) {
    header('Location: index.php');
    exit();
}

$erreur = '';
if (isset($_SESSION['google_oauth_error'])) {
    $erreur = $_SESSION['google_oauth_error'];
    unset($_SESSION['google_oauth_error']);
}

// ─── Login ────────────────────────────────────────────────────────────
if ($_SERVER['REQUEST_METHOD'] === 'POST' && ($_POST['action'] ?? '') === 'login') {
    $email = trim($_POST['email'] ?? '');
    $mdp   = $_POST['password'] ?? '';
    
    if ($email === '' || $mdp === '') {
        $erreur = 'Please enter both your email and password.';
    } elseif (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
        $erreur = 'Please enter a valid email address.';
    } else {
        try {
            // Find user by email
            // Use the actual primary key column `id` from eleves.
            $stmt = $pdo->prepare("
                SELECT
                    id,
                    username,
                    email,
                    password,
                    role,
                    is_active
                FROM eleves
                WHERE email = :email
                LIMIT 1
            ");
            $stmt->execute([':email' => $email]);
            $user = $stmt->fetch(PDO::FETCH_ASSOC);
            
            // User does not exist
            if (!$user) {
                $erreur = 'Invalid email or password.';
            }
            // Account disabled
            elseif ((int)$user['is_active'] !== 1) {
                $erreur = 'Your account is currently inactive. Please contact support.';
            }
            // Password incorrect
            elseif (!password_verify($mdp, $user['password'])) {
                $erreur = 'Invalid email or password.';
            }
            // Login successful
            else {
                // Prevent session fixation
                session_regenerate_id(true);
                
                // Store the database `id` in the session as `user_id`.
                $_SESSION['user_id'] = (int)$user['id'];
                $_SESSION['username'] = $user['username'];
                // Compatibility with older DELMX pages that still read eleve_id/eleve_nom.
                $_SESSION['eleve_id'] = (int)$user['id'];
                $_SESSION['eleve_nom'] = $user['username'];
                $_SESSION['email'] = $user['email'];
                $_SESSION['user_role'] = $user['role'];
                
                // Record login activity
                try {
                    $activityStmt = $pdo->prepare("
                        INSERT INTO user_activity_log
                        (user_id, activity_type, activity_description, reference_type, reference_id, xp_earned)
                        VALUES (:user_id, 'login', 'User logged in', NULL, NULL, 0)
                    ");
                    $activityStmt->execute([':user_id' => $user['id']]);
                } catch (PDOException $activityError) {
                    // Do not prevent login if activity logging fails.
                }
                header('Location: index.php');
                exit();
            }
        } catch (PDOException $e) {
            // Do not expose database errors to the user.
            $erreur = 'Unable to sign in right now. Please try again later.';
        }
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sign In — DELMX</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link
    href="https://fonts.googleapis.com/css2?family=Syne:wght@500;700;800&family=Inter:wght@400;500;600&display=swap"
    rel="stylesheet"
>
<link
    rel="stylesheet"
    href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css"
>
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
    --yellow: #F4C542;
    --radius: 14px;
    --radius-sm: 6px;
}
* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}
html {
    scrollbar-width: none;
    -ms-overflow-style: none;
}
html::-webkit-scrollbar {
    display: none;
}
body {
    font-family: 'Inter', sans-serif;
    color: var(--ink);
    background-color: var(--bg-2);
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 2rem 1.25rem;
    position: relative;
}
a {
    color: inherit;
}
/* ─── Back Home ─────────────────────────────────────────────── */
.back-home {
    position: absolute;
    top: 1.75rem;
    left: 1.75rem;
    z-index: 2;
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    background: rgba(255,255,255,0.03);
    border: 1px solid var(--border);
    color: var(--muted);
    font-size: 0.82rem;
    font-family: inherit;
    padding: 0.55rem 1rem;
    border-radius: 999px;
    text-decoration: none;
    transition: color 0.2s ease, border-color 0.2s ease;
}
.back-home:hover {
    color: var(--yellow);
    border-color: var(--yellow);
}
/* ─── Authentication Card ─────────────────────────────────── */
.auth-card {
    position: relative;
    z-index: 1;
    width: 100%;
    max-width: 420px;
    background: rgba(255,255,255,0.03); -webkit- border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 2.25rem 2rem 2rem;
    text-align: center;
}
/* ─── Eyebrow ──────────────────────────────────────────────── */
.auth-eyebrow {
    font-size: 0.72rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.16em;
    color: #E8291B;
    margin-bottom: 1.1rem;
}
/* ─── Logo ─────────────────────────────────────────────────── */
.auth-logo {
    display: flex;
    justify-content: center;
    margin-bottom: 1rem;
}
.auth-logo img {
    display: block;
}
/* ─── Heading ──────────────────────────────────────────────── */
.auth-card h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1.9rem;
    line-height: 1.15;
    color: var(--ink-white);
    margin-bottom: 0.6rem;
}
.auth-card .sub {
    color: var(--muted-2);
    font-size: 0.88rem;
    margin-bottom: 1.6rem;
}
/* ─── Google Button ────────────────────────────────────────── */
.btn-google {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.6rem;
    width: 100%;
    background: rgba(255,255,255,0.03);
    border: 1px solid var(--border);
    color: var(--ink);
    font-family: inherit;
    font-size: 0.88rem;
    font-weight: 500;
    padding: 0.75rem;
    border-radius: var(--radius-sm);
    cursor: pointer;
    text-decoration: none;
    transition: border-color 0.2s ease, transform 0.2s ease;
    margin-bottom: 1.3rem;
}
.btn-google:hover {
    border-color: var(--muted);
    transform: translateY(-1px);
}
.btn-google svg {
    flex-shrink: 0;
}
/* ─── Divider ──────────────────────────────────────────────── */
.divider {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    margin-bottom: 1.3rem;
}
.divider span {
    flex: 1;
    height: 1px;
    background: var(--border);
}
.divider small {
    font-size: 0.7rem;
    color: var(--muted-2);
    letter-spacing: 0.08em;
}
/* ─── Fields ───────────────────────────────────────────────── */
.field {
    text-align: left;
    margin-bottom: 1.1rem;
}
.field label {
    display: block;
    font-size: 0.88rem;
    font-weight: 400;
    color: var(--muted-2);
    margin-bottom: 0.6rem;
}
.field-input {
    position: relative;
}
.field-input i.fi-left {
    position: absolute;
    left: 0.9rem;
    top: 50%;
    transform: translateY(-50%);
    color: var(--muted-2);
    font-size: 0.85rem;
}
.field-input input {
    width: 100%;
    background: rgba(255,255,255,0.03);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 0.7rem 0.9rem 0.7rem 2.4rem;
    color: var(--ink);
    font-family: inherit;
    font-size: 0.88rem;
    transition: border-color 0.2s ease, box-shadow 0.2s ease, background 0.2s ease;
}
.field-input input::placeholder {
    color: var(--muted-2);
}
.field-input input:focus {
    outline: none;
    border-color: #E8291B;
    box-shadow: 0 0 16px rgba(200,74,29,0.3);
}
/* ─── Password Toggle ──────────────────────────────────────── */
.field-input .toggle-pw {
    position: absolute;
    right: 0.9rem;
    top: 50%;
    transform: translateY(-50%);
    background: none;
    border: none;
    color: var(--muted-2);
    cursor: pointer;
    font-size: 0.85rem;
}
.field-input .toggle-pw:hover {
    color: var(--yellow);
}
.field-hint {
    font-size: 0.72rem;
    color: var(--muted-2);
    margin-top: 0.5rem;
    line-height: 1.5;
}
/* ─── Forgot Password ─────────────────────────────────────── */
.forgot-link {
    display: block;
    text-align: right;
    font-size: 0.8rem;
    color: #E8291B;
    text-decoration: none;
    margin: -0.4rem 0 1.2rem;
    transition: color 0.2s ease;
}
.forgot-link:hover {
    color: #F4C542;
    text-decoration: none;
}
/* ─── Submit ───────────────────────────────────────────────── */
.btn-submit {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 9px;
    width: 100%;
    padding: 14px;
    background: transparent;
    border: 1.5px solid #E8291B;
    border-radius: 6px;
    color: #E8291B;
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
.btn-submit:before {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.2) 0%, transparent 60%);
    opacity: 0;
    transition: opacity 0.3s ease;
}
.btn-submit:hover:not(:disabled) {
    background: #E8291B;
    color: #F5E9E5;
    border-color: #E8291B;
    box-shadow: 0 0 30px #E8291B73, 0 4px 20px #000000ad;
    transform: translateY(-2px);
}
.btn-submit:hover:before {
    opacity: 1;
}
/* ─── Register ─────────────────────────────────────────────── */
.switch-line {
    font-size: 0.85rem;
    color: var(--muted-2);
    margin-top: 1.3rem;
}
.switch-line a {
    color: #E8291B;
    font-weight: 500;
    text-decoration: none;
}
.switch-line a:hover {
    color: #F4C542;
    text-decoration: none;
}
/* ─── Secure Note ──────────────────────────────────────────── */
.secure-note {
    margin-top: 1.3rem;
    padding-top: 1.1rem;
    border-top: 1px solid var(--border);
    font-size: 0.68rem;
    color: var(--muted-2);
    letter-spacing: 0.08em;
    text-transform: uppercase;
}
/* ─── Error ────────────────────────────────────────────────── */
.alert-error {
    background: rgba(232,41,27,0.14);
    border: 1px solid rgba(232,41,27,0.45);
    color: #FF9977;
    font-size: 0.82rem;
    padding: 0.7rem 0.9rem;
    border-radius: var(--radius-sm);
    margin-bottom: 1.1rem;
    text-align: left;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
/* ─── Mobile ───────────────────────────────────────────────── */
@media (max-width: 600px) {
    body {
        padding: 1rem;
    }
    .back-home {
        top: 1rem;
        left: 1rem;
    }
    .auth-card {
        padding: 2rem 1.25rem 1.5rem;
    }
    .auth-card h1 {
        font-size: 1.65rem;
    }
}
</style>
</head>
<body>
<a href="index.php" class="back-home">
    <i class="fa-solid fa-arrow-left"></i>
    Back to Home
</a>
<div class="auth-card">
<div class="auth-eyebrow">
    Authenticate
</div>
<div class="auth-logo">
    <img
        src="assets/delmx_logo.png"
        alt="DELMX logo"
        width="39"
        height="39"
    >
</div>
<h1>Pick Up Where You Left Off</h1>
<p class="sub">
    Sign in to continue
</p>
<?php if ($erreur): ?>
    <div class="alert-error">
        <i class="fa-solid fa-triangle-exclamation"></i>
        <?= htmlspecialchars($erreur, ENT_QUOTES, 'UTF-8') ?>
    </div>
<?php endif; ?>
<a href="google-login.php" class="btn-google" id="google-btn">
    <svg width="18" height="18" viewBox="0 0 18 18">
        <path
            fill="#4285F4"
            d="M17.64 9.2c0-.64-.06-1.25-.16-1.84H9v3.48h4.84c-.21 1.13-.84 2.08-1.8 2.72v2.26h2.9c1.7-1.57 2.7-3.87 2.7-6.62z"
        />
        <path
            fill="#34A853"
            d="M9 18c2.43 0 4.47-.8 5.96-2.18l-2.9-2.26c-.8.54-1.83.86-3.06.86-2.35 0-4.34-1.59-5.05-3.72H.94v2.33C2.43 15.98 5.48 18 9 18z"
        />
        <path
            fill="#FBBC05"
            d="M3.95 10.7c-.18-.54-.28-1.11-.28-1.7s.1-1.16.28-1.7V4.97H.94A8.996 8.996 0 000 9c0 1.45.35 2.83.94 4.03l3.01-2.33z"
        />
        <path
            fill="#EA4335"
            d="M9 3.58c1.32 0 2.51.45 3.44 1.35l2.58-2.58C13.46.89 11.43 0 9 0 5.48 0 2.43 2.02.94 4.97l3.01 2.33C4.66 5.17 6.65 3.58 9 3.58z"
        />
    </svg>
    Continue with Google
</a>
<div class="divider">
    <span></span>
    <small>OR</small>
    <span></span>
</div>
<form method="POST" action="login.php">
    <input
        type="hidden"
        name="action"
        value="login"
    >
    <div class="field">
        <label for="email">
            Email
        </label>
        <div class="field-input">
            <i class="fa-solid fa-user fi-left"></i>
            <input
                type="email"
                id="email"
                name="email"
                placeholder="Enter your email"
                value="<?= htmlspecialchars($_POST['email'] ?? '', ENT_QUOTES, 'UTF-8') ?>"
                autocomplete="email"
                required
            >
        </div>
    </div>
    <div class="field">
        <label for="password">
            Password
        </label>
        <div class="field-input">
            <i class="fa-solid fa-key fi-left"></i>
            <input
                type="password"
                id="password"
                name="password"
                placeholder="Enter your password"
                autocomplete="current-password"
                required
            >
            <button
                type="button"
                class="toggle-pw"
                id="toggle-pw"
                aria-label="Show password"
            >
                <i class="fa-solid fa-eye-slash"></i>
            </button>
        </div>
        <p class="field-hint">
            Use the password you created when registering.
        </p>
    </div>
    <a href="forgot-password.php" class="forgot-link">
        Forgot password?
    </a>
    <button type="submit" class="btn-submit">
        <i class="fa-solid fa-shield-halved"></i>
        Sign In
    </button>
</form>
<p class="switch-line">
    Don't have an account?
    <a href="register.php">
        Register
    </a>
</p>
<div class="secure-note">
    Secure Login
</div>
</div>
<script>
(function () {
    var toggleBtn = document.getElementById('toggle-pw');
    var pwInput = document.getElementById('password');
    if (toggleBtn && pwInput) {
        toggleBtn.addEventListener('click', function () {
            var isPassword = pwInput.type === 'password';
            pwInput.type = isPassword ? 'text' : 'password';
            toggleBtn.innerHTML = isPassword
                ? '<i class="fa-solid fa-eye-slash"></i>'
                : '<i class="fa-solid fa-eye"></i>';
            toggleBtn.setAttribute(
                'aria-label',
                isPassword ? 'Hide password' : 'Show password'
            );
        });
    }
})();
</script>
</body>
</html>