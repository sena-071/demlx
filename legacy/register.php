<?php
session_start();

require_once __DIR__ . '/config/database.php';

// ─── Already logged in ────────────────────────────────────────────────
if (isset($_SESSION['user_id'])) {
    header('Location: index.php');
    exit();
}

$erreur = '';

// ─── Registration ────────────────────────────────────────────────────
if ($_SERVER['REQUEST_METHOD'] === 'POST' && ($_POST['action'] ?? '') === 'register') {

    $username = trim($_POST['username'] ?? '');
    $email = trim($_POST['email'] ?? '');
    $mdp = $_POST['password'] ?? '';
    $confirmMdp = $_POST['confirm_password'] ?? '';

    // ─── Validation ──────────────────────────────────────────────────

    if ($username === '' || $email === '' || $mdp === '' || $confirmMdp === '') {

        $erreur = 'Please complete all fields.';

    } elseif (strlen($username) < 3) {

        $erreur = 'Username must contain at least 3 characters.';

    } elseif (strlen($username) > 50) {

        $erreur = 'Username must not exceed 50 characters.';

    } elseif (!preg_match('/^[a-zA-Z0-9_.-]+$/', $username)) {

        $erreur = 'Username can only contain letters, numbers, dots, underscores and hyphens.';

    } elseif (!filter_var($email, FILTER_VALIDATE_EMAIL)) {

        $erreur = 'Please enter a valid email address.';

    } elseif (strlen($mdp) < 8 || strlen($mdp) > 32) {

        $erreur = 'Password must be 8-32 characters with uppercase, lowercase, number, and special character.';

    } elseif (!preg_match('/[A-Z]/', $mdp)) {

        $erreur = 'Password must be 8-32 characters with uppercase, lowercase, number, and special character.';

    } elseif (!preg_match('/[a-z]/', $mdp)) {

        $erreur = 'Password must be 8-32 characters with uppercase, lowercase, number, and special character.';

    } elseif (!preg_match('/[0-9]/', $mdp)) {

        $erreur = 'Password must be 8-32 characters with uppercase, lowercase, number, and special character.';

    } elseif (!preg_match('/[!@#$%^&*()_+\-=\[\]{};:\'",.<>?\/\\|`~]/', $mdp)) {

        $erreur = 'Password must be 8-32 characters with uppercase, lowercase, number, and special character.';

    } elseif ($mdp !== $confirmMdp) {

        $erreur = 'Passwords do not match.';

    } else {

        try {

            // ─── Check if username or email already exists ───────────

            $checkStmt = $pdo->prepare("
                SELECT id, username, email
                FROM eleves
                WHERE username = :username
                   OR email = :email
                LIMIT 1
            ");

            $checkStmt->execute([
                ':username' => $username,
                ':email' => $email
            ]);

            $existingUser = $checkStmt->fetch(PDO::FETCH_ASSOC);

            if ($existingUser) {

                if (
                    isset($existingUser['username']) &&
                    strcasecmp($existingUser['username'], $username) === 0
                ) {

                    $erreur = 'This username is already taken.';

                } elseif (
                    isset($existingUser['email']) &&
                    strcasecmp($existingUser['email'], $email) === 0
                ) {

                    $erreur = 'This email is already registered.';

                } else {

                    $erreur = 'An account with these details already exists.';

                }

            } else {

                // ─── Hash password ──────────────────────────────────

                $hashedPassword = password_hash(
                    $mdp,
                    PASSWORD_DEFAULT
                );

                // ─── Create account ─────────────────────────────────

                $insertStmt = $pdo->prepare("
                    INSERT INTO eleves
                    (
                        username,
                        email,
                        password,
                        role,
                        is_active,
                        created_at
                    )
                    VALUES
                    (
                        :username,
                        :email,
                        :password,
                        'student',
                        1,
                        NOW()
                    )
                ");

                $insertStmt->execute([
                    ':username' => $username,
                    ':email' => $email,
                    ':password' => $hashedPassword
                ]);

                // ─── Get new user ID ────────────────────────────────

                $userId = (int)$pdo->lastInsertId();

                // ─── Secure session ─────────────────────────────────

                session_regenerate_id(true);

                // ─── Automatically log user in ──────────────────────

                $_SESSION['user_id'] = $userId;
                $_SESSION['eleve_nom'] = $username;
                $_SESSION['eleve_email'] = $email;
                $_SESSION['user_role'] = 'student';

                // ─── Record registration activity ───────────────────

                try {

                    $activityStmt = $pdo->prepare("
                        INSERT INTO user_activity_log
                        (
                            user_id,
                            activity_type,
                            activity_description,
                            reference_type,
                            reference_id,
                            xp_earned
                        )
                        VALUES
                        (
                            :user_id,
                            'registration',
                            'User created an account',
                            NULL,
                            NULL,
                            0
                        )
                    ");

                    $activityStmt->execute([
                        ':user_id' => $userId
                    ]);

                } catch (PDOException $activityError) {

                    // Do not prevent registration if activity logging fails.

                }

                // ─── Redirect to homepage ───────────────────────────

                header('Location: index.php');
                exit();
            }

        } catch (PDOException $e) {

            // Do not expose database errors.
            $erreur = 'Unable to create your account right now. Please try again later.';
        }
    }
}
?>

<!DOCTYPE html>
<html lang="en">

<head>

<meta charset="UTF-8">

<meta
    name="viewport"
    content="width=device-width, initial-scale=1.0"
>

<title>Create Account — DELMX</title>

<link rel="preconnect" href="https://fonts.googleapis.com">

<link
    rel="preconnect"
    href="https://fonts.gstatic.com"
    crossorigin
>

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

    transition:
        color 0.2s ease,
        border-color 0.2s ease;
}

.back-home:hover {

    color: #E8291B;

    border-color: #E8291B;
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

/* ─── Eyebrow ──────────────────────────────────────────────── */
.auth-eyebrow {

    font-size: 0.72rem;

    font-weight: 500;

    text-transform: uppercase;

    letter-spacing: 0.16em;

    color: #E8291B;

    margin-bottom: 1.1rem;

    text-decoration: none;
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

/* ─── Fields ───────────────────────────────────────────────── */

.field {

    text-align: left;

    margin-bottom: 1.1rem;
}

/* ─── Fields ───────────────────────────────────────────────── */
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

    transition:
        border-color 0.2s ease,
        box-shadow 0.2s ease,
        background 0.2s ease;
}

.field-input input::placeholder {

    color: var(--muted-2);
}

.field-input input:focus {

    outline: none;

    border-color: #E8291B;

    box-shadow:
        0 0 16px rgba(200,74,29,0.3);
}

.password-hint {
    margin-top: 0.5rem;
    font-size: 0.75rem;
    color: #B08076;
    font-weight: 400;
    line-height: 1.4;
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

    color: var(--orange);
}

/* ─── Password Hint ────────────────────────────────────────── */

.field-hint {

    font-size: 0.72rem;

    color: var(--muted-2);

    margin-top: 0.5rem;

    line-height: 1.5;
}

/* ─── Submit ───────────────────────────────────────────────── */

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

/* ─── Login ────────────────────────────────────────────────── */

.switch-line {

    font-size: 0.85rem;

    color: var(--muted-2);

    margin-top: 1.3rem;
}

/* ─── Register ─────────────────────────────────────────────── */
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

    <!-- Eyebrow -->

    <div class="auth-eyebrow">
        Create Account
    </div>


    <!-- Logo -->

    <div class="auth-logo">

        <img
            src="assets/delmx_logo.png"
            alt="DELMX logo"
            width="39"
            height="39"
        >

    </div>


    <!-- Heading -->

    <h1>
        Begin Your Journey
    </h1>

    <p class="sub">
        Create your account to continue
    </p>


    <!-- Error -->

    <?php if ($erreur): ?>

        <div class="alert-error">

            <i class="fa-solid fa-triangle-exclamation"></i>

            <?= htmlspecialchars(
                $erreur,
                ENT_QUOTES,
                'UTF-8'
            ) ?>

        </div>

    <?php endif; ?>


    <!-- Registration Form -->

    <form
        method="POST"
        action="register.php"
        autocomplete="on"
    >

        <input
            type="hidden"
            name="action"
            value="register"
        >


        <!-- Username -->

        <div class="field">

            <label for="username">
                Username
            </label>

            <div class="field-input">

                <i class="fa-solid fa-user fi-left"></i>

                <input
                    type="text"
                    id="username"
                    name="username"
                    placeholder="Choose your username"
                    value="<?= htmlspecialchars(
                        $_POST['username'] ?? '',
                        ENT_QUOTES,
                        'UTF-8'
                    ) ?>"
                    autocomplete="username"
                    maxlength="50"
                    required
                >

            </div>

            <p class="field-hint">
                This will be your DELMX identifier.
            </p>

        </div>


        <!-- Email -->

        <div class="field">

            <label for="email">
                Email
            </label>

            <div class="field-input">

                <i class="fa-solid fa-envelope fi-left"></i>

                <input
                    type="email"
                    id="email"
                    name="email"
                    placeholder="Enter your email"
                    value="<?= htmlspecialchars(
                        $_POST['email'] ?? '',
                        ENT_QUOTES,
                        'UTF-8'
                    ) ?>"
                    autocomplete="email"
                    required
                >

            </div>

        </div>


        <!-- Password -->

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
                    placeholder="Create a password"
                    autocomplete="new-password"
                    minlength="8"
                    required
                >

                <button
                    type="button"
                    class="toggle-pw"
                    data-target="password"
                    aria-label="Show password"
                >

                    <i class="fa-solid fa-eye-slash"></i>

                </button>

            </div>

            <p class="field-hint">
                Use at least 8 characters.
            </p>

        </div>


        <!-- Confirm Password -->

        <div class="field">

            <label for="confirm_password">
                Confirm Password
            </label>

            <div class="field-input">

                <i class="fa-solid fa-key fi-left"></i>

                <input
                    type="password"
                    id="confirm_password"
                    name="confirm_password"
                    placeholder="Confirm your password"
                    autocomplete="new-password"
                    minlength="8"
                    required
                >

                <button
                    type="button"
                    class="toggle-pw"
                    data-target="confirm_password"
                    aria-label="Show password"
                >

                    <i class="fa-solid fa-eye-slash"></i>

                </button>

            </div>

            <p class="password-hint">Password must be 8-32 characters with uppercase, lowercase, number, and special character.</p>

        </div>


        <!-- Submit -->

        <button
            type="submit"
            class="btn-submit"
        >

            <i class="fa-solid fa-user-plus"></i>

            Create Account

        </button>

    </form>


    <!-- Login Link -->

    <p class="switch-line">

        Already have an account?

        <a href="login.php">
            Sign In
        </a>

    </p>


    <!-- Secure Note -->

    <div class="secure-note">

        Secure Registration

    </div>

</div>


<script>

/*
|--------------------------------------------------------------------------
| Password visibility
|--------------------------------------------------------------------------
*/

document
    .querySelectorAll('.toggle-pw')
    .forEach(function (toggleBtn) {

        toggleBtn.addEventListener('click', function () {

            var targetId =
                toggleBtn.getAttribute('data-target');

            var pwInput =
                document.getElementById(targetId);

            var icon =
                toggleBtn.querySelector('i');


            if (pwInput.type === 'password') {

                pwInput.type = 'text';

                icon.classList.remove('fa-eye');

                icon.classList.add('fa-eye-slash');

                toggleBtn.setAttribute(
                    'aria-label',
                    'Hide password'
                );

            } else {

                pwInput.type = 'password';

                icon.classList.remove('fa-eye-slash');

                icon.classList.add('fa-eye');

                toggleBtn.setAttribute(
                    'aria-label',
                    'Show password'
                );

            }

        });

    });

/*
|--------------------------------------------------------------------------
| Password validation
|--------------------------------------------------------------------------
*/

function validatePassword(password) {
    const minLength = 8;
    const maxLength = 32;
    const hasUppercase = /[A-Z]/.test(password);
    const hasLowercase = /[a-z]/.test(password);
    const hasNumber = /[0-9]/.test(password);
    const hasSpecialChar = /[!@#$%^&*()_+\-=\[\]{};:'"",.<>?\/\\|`~]/.test(password);
    
    return password.length >= minLength && 
           password.length <= maxLength && 
           hasUppercase && 
           hasLowercase && 
           hasNumber && 
           hasSpecialChar;
}

</script>

</body>

</html>