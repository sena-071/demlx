<?php
session_start();

// ─────────────────────────────────────────────────────────────────────────
// CONFIGURATION GOOGLE OAUTH
// À remplir avec vos propres identifiants obtenus sur Google Cloud Console :
// https://console.cloud.google.com/apis/credentials
//
// 1. Créez un projet (ou utilisez-en un existant).
// 2. Configurez l'écran de consentement OAuth (OAuth consent screen).
// 3. Créez un identifiant "OAuth client ID" de type "Web application".
// 4. Ajoutez cette URL exacte dans "Authorized redirect URIs" :
//      https://votre-domaine.com/google-callback.php
// 5. Copiez le Client ID et le Client Secret ci-dessous.
// ─────────────────────────────────────────────────────────────────────────
define('GOOGLE_CLIENT_ID', '958521872699-7jfmrc1806n6hes45ksgqkc19iuoca1c.apps.googleusercontent.com');
define('GOOGLE_REDIRECT_URI', 'http://localhost/DELMX_Academy/google-callback.php');

// Jeton anti-CSRF : Google nous le renverra tel quel, on vérifie qu'il correspond.
$state = bin2hex(random_bytes(16));
$_SESSION['google_oauth_state'] = $state;

$params = http_build_query([
    'client_id'     => GOOGLE_CLIENT_ID,
    'redirect_uri'  => GOOGLE_REDIRECT_URI,
    'response_type' => 'code',
    'scope'         => 'openid email profile',
    'state'         => $state,
    'access_type'   => 'online',
    'prompt'        => 'select_account',
]);

header('Location: https://accounts.google.com/o/oauth2/v2/auth?' . $params);
exit();