<?php
/**
 * Authentication and Session Handler
 * This file initializes the session and sets up authentication state
 * Used by all pages in the DELMX Academy application
 */

if (!session_id()) {
    session_start();
}

require_once __DIR__ . '/../config/database.php';

// Initialize authentication variables
$eleve_connecte = false;
$eleve_id = null;
$eleve_username = null;
$eleve_email = null;
$profile_image = null;

// Check if user has a valid session
if (isset($_SESSION['user_id']) && ctype_digit((string) $_SESSION['user_id'])) {
    $eleve_id = (int) $_SESSION['user_id'];
}

// Load user from database to verify authenticity
if ($eleve_id !== null) {
    try {
        $stmt = $pdo->prepare(
            'SELECT id, username, email, profile_image
             FROM eleves
             WHERE id = :user_id AND is_active = 1
             LIMIT 1'
        );
        $stmt->execute(['user_id' => $eleve_id]);
        $user = $stmt->fetch(PDO::FETCH_ASSOC);
        
        if ($user) {
            $eleve_connecte = true;
            $eleve_id = (int) $user['id'];
            $eleve_username = $user['username'];
            $eleve_nom = $user['username']; // For backward compatibility
            $eleve_email = $user['email'];
            $profile_image = $user['profile_image'];
        } else {
            // User not found or inactive - clear session
            $eleve_id = null;
            unset($_SESSION['user_id']);
        }
    } catch (Exception $e) {
        // Database error - clear session
        $eleve_id = null;
        unset($_SESSION['user_id']);
    }
}

/**
 * Require Authentication
 * Redirect to login if user is not authenticated
 * Use this at the beginning of protected pages
 */
function require_authentication() {
    global $eleve_connecte;
    
    if (!$eleve_connecte) {
        header('Location: login.php');
        exit();
    }
}


