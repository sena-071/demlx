CREATE TABLE users (
  id TEXT PRIMARY KEY,
  email TEXT NOT NULL UNIQUE COLLATE NOCASE,
  name TEXT NOT NULL,
  handle TEXT NOT NULL UNIQUE COLLATE NOCASE,
  bio TEXT NOT NULL DEFAULT '',
  preferences TEXT NOT NULL DEFAULT '{}' CHECK(json_valid(preferences)),
  role TEXT NOT NULL DEFAULT 'student' CHECK(role IN ('student','admin')),
  disabled INTEGER NOT NULL DEFAULT 0,
  xp INTEGER NOT NULL DEFAULT 0 CHECK(xp >= 0),
  joined INTEGER NOT NULL DEFAULT (unixepoch())
);
CREATE INDEX standings ON users(xp DESC,id) WHERE disabled=0 AND json_extract(preferences,'$.showOnBoard')=1;

CREATE TABLE challenges (
  id TEXT PRIMARY KEY, email TEXT NOT NULL, proof TEXT NOT NULL,
  tries INTEGER NOT NULL DEFAULT 0, expires INTEGER NOT NULL
);
CREATE INDEX challenges_expiry ON challenges(expires);
CREATE INDEX challenges_address ON challenges(email);
CREATE TABLE sessions (
  digest TEXT PRIMARY KEY,
  uid TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created INTEGER NOT NULL DEFAULT (unixepoch()), expires INTEGER NOT NULL
);
CREATE INDEX sessions_user ON sessions(uid);
CREATE INDEX sessions_expiry ON sessions(expires);
CREATE TABLE quotas (
  bucket TEXT PRIMARY KEY, n INTEGER NOT NULL, expires INTEGER NOT NULL
);
CREATE INDEX quota_expiry ON quotas(expires);

CREATE TABLE enrollments (
  uid TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  course TEXT NOT NULL, at INTEGER NOT NULL DEFAULT (unixepoch()),
  PRIMARY KEY(uid,course)
);
CREATE TABLE reveals (
  uid TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  item TEXT NOT NULL, PRIMARY KEY(uid,item)
);
CREATE TABLE progress (
  uid TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  item TEXT NOT NULL,
  kind TEXT NOT NULL CHECK(kind IN ('lesson','exercise','practice','quiz','assessment')),
  xp INTEGER NOT NULL,
  score INTEGER, total INTEGER, at INTEGER NOT NULL DEFAULT (unixepoch()),
  PRIMARY KEY(uid,item),
  CHECK((kind='lesson' AND xp=10) OR (kind='exercise' AND xp IN (0,15))
      OR (kind='practice' AND xp=0) OR (kind IN ('quiz','assessment') AND xp=30)),
  CHECK(kind NOT IN ('quiz','assessment') OR (total IS NOT NULL AND total>0 AND score IS NOT NULL AND score BETWEEN 0 AND total))
);
CREATE TRIGGER award AFTER INSERT ON progress BEGIN
  UPDATE users SET xp=xp+NEW.xp WHERE id=NEW.uid;
END;
CREATE TRIGGER undo AFTER DELETE ON progress BEGIN
  UPDATE users SET xp=xp-OLD.xp WHERE id=OLD.uid;
END;
CREATE TABLE activity (
  uid TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  day TEXT NOT NULL DEFAULT (date('now')), PRIMARY KEY(uid,day)
);
CREATE TABLE attempts (
  id TEXT PRIMARY KEY, uid TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  item TEXT NOT NULL, version TEXT NOT NULL,
  question_ids TEXT NOT NULL, expires INTEGER NOT NULL, submitted INTEGER,
  score INTEGER, total INTEGER NOT NULL,
  CHECK(score IS NULL OR score BETWEEN 0 AND total)
);
CREATE INDEX attempts_user ON attempts(uid,item);
CREATE INDEX attempts_expiry ON attempts(expires);
CREATE TABLE certificates (
  id TEXT PRIMARY KEY, uid TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  name TEXT NOT NULL, track TEXT NOT NULL, issued INTEGER NOT NULL DEFAULT (unixepoch()),
  UNIQUE(uid,track)
);
CREATE TABLE notifications (
  id TEXT PRIMARY KEY, uid TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  kind TEXT NOT NULL CHECK(kind IN ('account','release','event')),
  title TEXT NOT NULL, body TEXT NOT NULL, at INTEGER NOT NULL DEFAULT (unixepoch()),
  read INTEGER NOT NULL DEFAULT 0, dismissed INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX notices_user ON notifications(uid,at DESC);
