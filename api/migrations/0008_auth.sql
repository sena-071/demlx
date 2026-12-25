-- Existing users retain email-code access and all session deadlines.
-- No historical verification time is invented for an existing account.
ALTER TABLE users ADD COLUMN email_login INTEGER NOT NULL DEFAULT 1 CHECK(email_login IN (0,1));
ALTER TABLE users ADD COLUMN verified_at INTEGER;
ALTER TABLE challenges ADD COLUMN purpose TEXT NOT NULL DEFAULT 'login' CHECK(purpose IN ('login','recover'));
ALTER TABLE sessions ADD COLUMN method TEXT NOT NULL DEFAULT 'email' CHECK(method IN ('email','google'));

CREATE TABLE google_identities (
 subject TEXT PRIMARY KEY NOT NULL CHECK(length(subject) BETWEEN 1 AND 255),
 uid TEXT NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
 linked INTEGER NOT NULL DEFAULT(unixepoch())
);
CREATE TABLE oauth_flows (
 state_hash TEXT PRIMARY KEY NOT NULL, browser_hash TEXT NOT NULL, nonce_hash TEXT NOT NULL,
 intent TEXT NOT NULL CHECK(intent IN ('login','register','link')),
 session_hash TEXT, expires INTEGER NOT NULL,
 CHECK(intent<>'link' OR session_hash IS NOT NULL)
);
CREATE INDEX oauth_deadline ON oauth_flows(expires);
CREATE TABLE auth_events (
 seq INTEGER PRIMARY KEY, at INTEGER NOT NULL DEFAULT(unixepoch()),
 event TEXT NOT NULL, method TEXT NOT NULL CHECK(method IN ('email','google','session')),
 uid TEXT REFERENCES users(id) ON DELETE SET NULL
);
CREATE INDEX auth_events_time ON auth_events(at);
CREATE INDEX auth_events_user ON auth_events(uid);
CREATE TRIGGER register_event AFTER INSERT ON users WHEN NEW.verified_at IS NOT NULL BEGIN
 INSERT INTO auth_events(event,method,uid) VALUES('registered',CASE NEW.email_login WHEN 1 THEN 'email' ELSE 'google' END,NEW.id);
END;
CREATE TRIGGER login_event AFTER INSERT ON sessions BEGIN
 INSERT INTO auth_events(event,method,uid) VALUES('signed_in',NEW.method,NEW.uid);
END;
CREATE TRIGGER revoked_event AFTER DELETE ON sessions WHEN OLD.expires>unixepoch() BEGIN
 INSERT INTO auth_events(event,method,uid) VALUES('revoked',OLD.method,(SELECT id FROM users WHERE id=OLD.uid));
END;
CREATE TRIGGER rotate_event AFTER UPDATE OF digest ON sessions WHEN NEW.digest<>OLD.digest BEGIN
 INSERT INTO auth_events(event,method,uid) VALUES('rotated',NEW.method,NEW.uid);
END;
CREATE TRIGGER google_link_event AFTER INSERT ON google_identities BEGIN
 INSERT INTO auth_events(event,method,uid) VALUES('google_connected','google',NEW.uid);
END;
