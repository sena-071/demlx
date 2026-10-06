<?php
session_start();

// ─── Mêmes identifiants que dans google-login.php ──────────────────────
define('GOOGLE_CLIENT_ID', '958521872699-7jfmrc1806n6hes45ksgqkc19iuoca1c.apps.googleusercontent.com');
define('GOOGLE_CLIENT_SECRET', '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');
define('GOOGLE_REDIRECT_URI', 'http://localhost/DELMX_Academy/google-callback.php');

function rediriger_avec_erreur(string $message): void {
    $_SESSION['google_oauth_error'] = $message;
    header('Location: login.php');
    exit();
}

// ─── 1. Vérifications de base ───────────────────────────────────────────
if (isset($_GET['error'])) {
    rediriger_avec_erreur('Google sign-in was cancelled.');
}
if (!isset($_GET['code']) || !isset($_GET['state'])) {
    rediriger_avec_erreur('Invalid Google sign-in response.');
}
if (!isset($_SESSION['google_oauth_state']) || $_GET['state'] !== $_SESSION['google_oauth_state']) {
    rediriger_avec_erreur('Security check failed. Please try again.');
}
unset($_SESSION['google_oauth_state']);

// ─── 2. Échanger le code contre un access token ─────────────────────────
$ch = curl_init('https://oauth2.googleapis.com/token');
curl_setopt_array($ch, [
    CURLOPT_POST => true,
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_POSTFIELDS => http_build_query([
        'code'          => $_GET['code'],
        'client_id'     => GOOGLE_CLIENT_ID,
        'client_secret' => GOOGLE_CLIENT_SECRET,
        'redirect_uri'  => GOOGLE_REDIRECT_URI,
        'grant_type'    => 'authorization_code',
    ]),
]);
$reponse_token = curl_exec($ch);
$erreur_curl = curl_error($ch);
curl_close($ch);

if ($reponse_token === false) {
    rediriger_avec_erreur('Could not reach Google (' . $erreur_curl . ').');
}

$donnees_token = json_decode($reponse_token, true);
if (!isset($donnees_token['access_token'])) {
    rediriger_avec_erreur('Google did not return an access token.');
}

// ─── 3. Récupérer le profil de l'utilisateur ────────────────────────────
$ch = curl_init('https://www.googleapis.com/oauth2/v3/userinfo');
curl_setopt_array($ch, [
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . $donnees_token['access_token']],
]);
$reponse_profil = curl_exec($ch);
curl_close($ch);

$profil = json_decode($reponse_profil, true);
if (!isset($profil['email'])) {
    rediriger_avec_erreur('Could not retrieve your Google profile.');
}

// ─── 4. Créer la session DELMX ───────────────────────────────────────────
// البحث عن المستخدم في قاعدة البيانات
require_once __DIR__ . '/config/database.php';

try {
    $stmt = $pdo->prepare('SELECT id, email, username, is_active FROM eleves WHERE email = ?');
    $stmt->execute([$profil['email']]);
    $eleve = $stmt->fetch(PDO::FETCH_ASSOC);
    
    if ($eleve) {
        // المستخدم موجود
        if ((int)$eleve['is_active'] === 1) {
            // المستخدم مفعل
            $_SESSION['user_id'] = (int)$eleve['id'];
            $_SESSION['eleve_nom'] = $profil['name'] ?? explode('@', $profil['email'])[0];
            $_SESSION['eleve_email'] = $profil['email'];
            $_SESSION['eleve_avatar_google'] = $profil['picture'] ?? null;
        } else {
            // المستخدم غير مفعل
            rediriger_avec_erreur('Your account is inactive. Please contact support.');
        }
    } else {
        // المستخدم غير موجود - يمكن إنشاء حساب جديد تلقائياً أو رفض
        rediriger_avec_erreur('No account found for this email. Please sign up first.');
    }
} catch (Exception $e) {
    rediriger_avec_erreur('Database error: ' . $e->getMessage());
}

header('Location: index.php');
exit();