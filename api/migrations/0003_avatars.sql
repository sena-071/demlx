ALTER TABLE users ADD COLUMN avatar_key TEXT;
CREATE TABLE discarded_avatars (
  object_key TEXT PRIMARY KEY,
  due INTEGER NOT NULL DEFAULT (unixepoch())
);
CREATE INDEX avatar_cleanup ON discarded_avatars(due);
CREATE TRIGGER discard_previous AFTER UPDATE OF avatar_key ON users
WHEN OLD.avatar_key IS NOT NULL AND OLD.avatar_key IS NOT NEW.avatar_key
BEGIN
  INSERT OR IGNORE INTO discarded_avatars(object_key) VALUES(OLD.avatar_key);
END;
CREATE TRIGGER discard_deleted AFTER DELETE ON users WHEN OLD.avatar_key IS NOT NULL
BEGIN
  INSERT OR IGNORE INTO discarded_avatars(object_key) VALUES(OLD.avatar_key);
END;
