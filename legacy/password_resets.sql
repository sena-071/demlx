-- DELMX — password reset tokens.
-- Run this once against your `delmx` database (adjust the users table /
-- column names below to match your real schema if `eleves` differs).

CREATE TABLE IF NOT EXISTS password_resets (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id     INT UNSIGNED NOT NULL,
    token_hash  CHAR(64)     NOT NULL,   -- SHA-256 hash of the raw token; the raw token is never stored.
    expires_at  DATETIME     NOT NULL,
    used        TINYINT(1)   NOT NULL DEFAULT 0,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_password_resets_token_hash (token_hash),
    INDEX idx_password_resets_user_id (user_id),

    CONSTRAINT fk_password_resets_user
        FOREIGN KEY (user_id) REFERENCES eleves(id)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Expected columns on the existing `eleves` table (adjust names in
-- forgot-password.php / reset-password.php if yours differ):
--   id                    INT UNSIGNED PRIMARY KEY
--   nom                   VARCHAR(...)
--   email                 VARCHAR(...) UNIQUE
--   mot_de_passe_hash     VARCHAR(255)   -- output of PHP's password_hash()
