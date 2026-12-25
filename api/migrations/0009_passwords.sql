-- Additive only. A missing credential means an existing provider keeps its policy.
CREATE TABLE password_credentials (
 uid TEXT PRIMARY KEY NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 version INTEGER NOT NULL DEFAULT 1 CHECK(version=1),
 salt TEXT NOT NULL CHECK(length(salt)=64),
 verifier TEXT NOT NULL CHECK(length(verifier)=64),
 changed INTEGER NOT NULL DEFAULT(unixepoch())
);
CREATE TABLE password_links (
 digest TEXT PRIMARY KEY NOT NULL CHECK(length(digest)=64),
 purpose TEXT NOT NULL CHECK(purpose IN ('register','reset')),
 email TEXT NOT NULL COLLATE NOCASE,
 uid TEXT REFERENCES users(id) ON DELETE CASCADE,
 name TEXT,
 salt TEXT,
 verifier TEXT,
 expires INTEGER NOT NULL,
 UNIQUE(email,purpose),
 CHECK((purpose='register' AND uid IS NULL AND name IS NOT NULL AND salt IS NOT NULL AND verifier IS NOT NULL AND length(salt)=64 AND length(verifier)=64)
    OR (purpose='reset' AND uid IS NOT NULL AND name IS NULL AND salt IS NULL AND verifier IS NULL))
);
CREATE INDEX password_deadline ON password_links(expires);
CREATE INDEX password_owner ON password_links(uid);
CREATE TRIGGER password_set AFTER INSERT ON password_credentials BEGIN
 DELETE FROM sessions WHERE uid=NEW.uid;
 DELETE FROM challenges WHERE email=(SELECT email FROM users WHERE id=NEW.uid);
 DELETE FROM password_links WHERE email=(SELECT email FROM users WHERE id=NEW.uid);
 INSERT INTO auth_events(event,method,uid) VALUES('password_set','email',NEW.uid);
END;
CREATE TRIGGER password_changed AFTER UPDATE OF verifier ON password_credentials BEGIN
 DELETE FROM sessions WHERE uid=NEW.uid;
 DELETE FROM challenges WHERE email=(SELECT email FROM users WHERE id=NEW.uid);
 DELETE FROM password_links WHERE email=(SELECT email FROM users WHERE id=NEW.uid);
 INSERT INTO auth_events(event,method,uid) VALUES('password_changed','email',NEW.uid);
END;
CREATE TRIGGER password_link_cleanup BEFORE DELETE ON users BEGIN
 DELETE FROM password_links WHERE email=OLD.email;
END;
