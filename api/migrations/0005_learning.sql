-- Preserve the existing track certificate IDs. Course scopes use course:<id> keys.
ALTER TABLE certificates ADD COLUMN course TEXT;
ALTER TABLE certificates ADD COLUMN template TEXT NOT NULL DEFAULT 'STANDARD' CHECK(template IN ('STANDARD','PREMIUM'));
ALTER TABLE certificates ADD COLUMN template_version INTEGER NOT NULL DEFAULT 1;
CREATE UNIQUE INDEX unique_course_certificate ON certificates(uid,course) WHERE course IS NOT NULL;
CREATE TABLE quiz_history (
 attempt TEXT PRIMARY KEY,uid TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,item TEXT NOT NULL,
 score INTEGER NOT NULL,total INTEGER NOT NULL,submitted INTEGER NOT NULL
);
CREATE INDEX historical_scores ON quiz_history(uid,submitted);
INSERT INTO quiz_history SELECT id,uid,item,score,total,submitted FROM attempts WHERE submitted IS NOT NULL;
CREATE TRIGGER retain_quiz AFTER UPDATE OF submitted ON attempts WHEN OLD.submitted IS NULL AND NEW.submitted IS NOT NULL BEGIN
 INSERT INTO quiz_history VALUES(NEW.id,NEW.uid,NEW.item,NEW.score,NEW.total,NEW.submitted);
END;
CREATE TABLE student_challenges (
 id TEXT PRIMARY KEY, title TEXT NOT NULL, prompt TEXT NOT NULL, dataset TEXT NOT NULL,
 answer_digest TEXT NOT NULL, opens INTEGER NOT NULL, closes INTEGER NOT NULL CHECK(closes>opens)
);
CREATE TABLE challenge_results (
 uid TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, challenge TEXT NOT NULL REFERENCES student_challenges(id),
 at INTEGER NOT NULL DEFAULT(unixepoch()), PRIMARY KEY(uid,challenge)
);
CREATE INDEX challenge_board ON challenge_results(challenge,at);
CREATE TRIGGER challenge_reward AFTER INSERT ON challenge_results BEGIN
 UPDATE users SET xp=xp+150 WHERE id=NEW.uid;
 INSERT OR IGNORE INTO activity(uid) VALUES(NEW.uid);
END;
CREATE TABLE project_work (
 uid TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, project TEXT NOT NULL,
 submission TEXT NOT NULL, updated INTEGER NOT NULL DEFAULT(unixepoch()), PRIMARY KEY(uid,project)
);
CREATE TABLE mentor_usage (
 id TEXT PRIMARY KEY, uid TEXT REFERENCES users(id) ON DELETE SET NULL,
 plan TEXT NOT NULL REFERENCES plans(id), model TEXT NOT NULL, ts INTEGER NOT NULL DEFAULT(unixepoch()),
 state TEXT NOT NULL CHECK(state IN ('RESERVED','SUCCESS','FAILED','LIMITED')),
 input INTEGER NOT NULL CHECK(input>=0), output INTEGER NOT NULL CHECK(output>=0),
 measured INTEGER NOT NULL DEFAULT 0, finished INTEGER
);
CREATE INDEX mentor_window ON mentor_usage(ts);
CREATE INDEX mentor_learner ON mentor_usage(uid,plan,state,ts);
CREATE INDEX mentor_inflight ON mentor_usage(state,ts);
CREATE TABLE provider_limits (
 id INTEGER PRIMARY KEY CHECK(id=1), blocked INTEGER NOT NULL DEFAULT 0,
 rpd INTEGER, tpm INTEGER, requests_left INTEGER, tokens_left INTEGER,
 requests_reset INTEGER, tokens_reset INTEGER, observed INTEGER
);
INSERT INTO provider_limits(id) VALUES(1);
