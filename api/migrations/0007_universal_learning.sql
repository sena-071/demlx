-- Archive precondition. Any historical business records require a reviewed,
-- private archive before this migration may proceed. Never skip this guard.
CREATE TABLE retirement_guard (ok INTEGER NOT NULL CHECK(ok=1));
INSERT INTO retirement_guard
SELECT NOT EXISTS(SELECT 1 FROM subscriptions)
 AND NOT EXISTS(SELECT 1 FROM subscription_history)
 AND NOT EXISTS(SELECT 1 FROM referrals)
 AND NOT EXISTS(SELECT 1 FROM rewards)
 AND NOT EXISTS(SELECT 1 FROM entitlements WHERE paid_until<>0 OR reward_until<>0 OR intent<>'FREE');

DROP TRIGGER provision_user;
DROP TRIGGER apply_subscription;
DROP TRIGGER referral_signup;
DROP TRIGGER referral_review;
DROP TRIGGER apply_reward;
DROP VIEW subscription_state;
DROP VIEW mentor_students;
DROP VIEW access_state;
DROP VIEW mentor_capacity;

-- Keep the original enrollment name independent of editable profile names.
ALTER TABLE users ADD COLUMN registered_name TEXT;
UPDATE users SET registered_name=coalesce((SELECT registered_name FROM entitlements WHERE uid=users.id),name);
CREATE TRIGGER remember_registration AFTER INSERT ON users WHEN NEW.registered_name IS NULL BEGIN
 UPDATE users SET registered_name=NEW.name WHERE id=NEW.id;
END;

DROP TABLE rewards;
DROP TABLE referrals;
DROP TABLE registration_keys;
DROP TABLE subscription_history;
DROP TABLE subscriptions;
DROP TABLE entitlements;
DROP INDEX mentor_learner;
ALTER TABLE mentor_usage DROP COLUMN plan;
CREATE INDEX mentor_learner ON mentor_usage(uid,ts);
DROP TABLE plans;

ALTER TABLE policy DROP COLUMN reward_days;
ALTER TABLE policy DROP COLUMN free_answers;
ALTER TABLE policy DROP COLUMN pro_day;
ALTER TABLE policy DROP COLUMN pro_minute;
ALTER TABLE policy DROP COLUMN reserve_pct;
ALTER TABLE policy DROP COLUMN standard_version;
ALTER TABLE policy DROP COLUMN premium_version;
ALTER TABLE policy ADD COLUMN user_day INTEGER NOT NULL DEFAULT 10 CHECK(user_day BETWEEN 1 AND 20);
ALTER TABLE policy ADD COLUMN user_minute INTEGER NOT NULL DEFAULT 2 CHECK(user_minute BETWEEN 1 AND 4);

-- Widen the old template constraint without modifying any award or its ID.
CREATE TABLE participation (
 id TEXT PRIMARY KEY, uid TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 name TEXT NOT NULL, track TEXT NOT NULL, issued INTEGER NOT NULL DEFAULT(unixepoch()),
 course TEXT, template TEXT NOT NULL DEFAULT 'PARTICIPATION' CHECK(template IN ('PARTICIPATION','STANDARD','PREMIUM')),
 template_version INTEGER NOT NULL DEFAULT 1, UNIQUE(uid,track)
);
INSERT INTO participation(id,uid,name,track,issued,course,template,template_version)
 SELECT id,uid,name,track,issued,course,template,template_version FROM certificates;
INSERT INTO retirement_guard SELECT (SELECT count(*) FROM certificates)=(SELECT count(*) FROM participation);
DROP TABLE certificates;
ALTER TABLE participation RENAME TO certificates;
CREATE UNIQUE INDEX unique_course_certificate ON certificates(uid,course) WHERE course IS NOT NULL;
DROP TABLE retirement_guard;

CREATE VIEW mentor_capacity AS
 WITH w AS (
 SELECT count(*) AS rd,
 count(*) FILTER(WHERE ts>unixepoch()-60) AS rm,
 count(*) FILTER(WHERE state='RESERVED' AND ts>unixepoch()-60) AS active,
 coalesce(sum(input+output) FILTER(WHERE state='RESERVED' AND ts>unixepoch()-60),0) AS inflight_tokens,
 coalesce(sum(input+output),0) AS td,
 coalesce(sum(input) FILTER(WHERE ts>unixepoch()-60),0) AS im,
 coalesce(sum(output) FILTER(WHERE ts>unixepoch()-60),0) AS om,
 min(ts)+86400 AS day_retry,
 min(ts) FILTER(WHERE ts>unixepoch()-60)+60 AS minute_retry
 FROM mentor_usage WHERE ts>unixepoch()-86400
 )
 SELECT w.*,p.*,l.blocked,l.rpd AS reported_rpd,l.tpm AS reported_tpm,
 l.requests_left,l.tokens_left,l.observed,l.requests_reset,l.tokens_reset,
 max(0,min(p.rpd,coalesce(l.rpd,p.rpd))*(100-p.safety_pct)/100-w.rd) AS day_requests,
 max(0,max(1,p.rpm*(100-p.safety_pct)/100)-w.rm) AS minute_requests,
 max(0,p.tpd*(100-p.safety_pct)/100-w.td) AS day_tokens,
 max(0,min(p.tpm,coalesce(l.tpm,p.tpm))*(100-p.safety_pct)/100-w.im-w.om) AS minute_tokens,
 max(0,p.input_tpm*(100-p.safety_pct)/100-w.im) AS input_remaining,
 max(0,p.output_tpm*(100-p.safety_pct)/100-w.om) AS output_remaining
 FROM w CROSS JOIN policy p CROSS JOIN provider_limits l;

-- Bound the impact of repeated provider errors as well as successful calls.
-- One in-flight request per student lets others use the remaining slots.
CREATE VIEW mentor_students AS
 SELECT u.id AS uid,
 (SELECT count(*) FROM mentor_usage WHERE uid=u.id AND ts>unixepoch()-60 AND state='RESERVED') AS held,
 (SELECT count(*) FROM mentor_usage WHERE uid=u.id AND ts>unixepoch()-60) AS student_minute,
 (SELECT count(*) FROM mentor_usage WHERE uid=u.id AND ts>unixepoch()-86400) AS student_day,
 (SELECT min(ts)+60 FROM mentor_usage WHERE uid=u.id AND ts>unixepoch()-60) AS user_minute_retry,
 (SELECT min(ts)+86400 FROM mentor_usage WHERE uid=u.id AND ts>unixepoch()-86400) AS user_day_retry
 FROM users u WHERE u.disabled=0;
