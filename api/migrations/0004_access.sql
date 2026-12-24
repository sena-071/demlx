-- Additive access ledger. All times are Unix seconds. No payment or card data.
CREATE TABLE plans (
 id TEXT PRIMARY KEY CHECK(id IN ('FREE','PRO','REFERRAL_PRO')),
 price_cents INTEGER NOT NULL CHECK(price_cents=CASE id WHEN 'PRO' THEN 400 ELSE 0 END),
 available INTEGER NOT NULL DEFAULT 1 CHECK(available IN (0,1) AND (id<>'FREE' OR available=1))
);
INSERT INTO plans(id,price_cents) VALUES ('FREE',0),('PRO',400),('REFERRAL_PRO',0);
CREATE TABLE policy (
 id INTEGER PRIMARY KEY CHECK(id=1),
 reward_days INTEGER NOT NULL DEFAULT 7 CHECK(reward_days BETWEEN 1 AND 90),
 free_answers INTEGER NOT NULL DEFAULT 3 CHECK(free_answers BETWEEN 0 AND 30),
 pro_day INTEGER NOT NULL DEFAULT 20 CHECK(pro_day BETWEEN 1 AND 100),
 pro_minute INTEGER NOT NULL DEFAULT 2 CHECK(pro_minute BETWEEN 1 AND 5),
 rpm INTEGER NOT NULL DEFAULT 10 CHECK(rpm BETWEEN 1 AND 10),
 rpd INTEGER NOT NULL DEFAULT 100 CHECK(rpd BETWEEN 1 AND 100),
 tpm INTEGER NOT NULL DEFAULT 8000 CHECK(tpm BETWEEN 1000 AND 8000),
 tpd INTEGER NOT NULL DEFAULT 200000 CHECK(tpd BETWEEN 1000 AND 200000),
 input_tpm INTEGER NOT NULL DEFAULT 6500 CHECK(input_tpm BETWEEN 500 AND 8000),
 output_tpm INTEGER NOT NULL DEFAULT 2400 CHECK(output_tpm BETWEEN 500 AND 8000),
 concurrent INTEGER NOT NULL DEFAULT 2 CHECK(concurrent BETWEEN 1 AND 4),
 safety_pct INTEGER NOT NULL DEFAULT 20 CHECK(safety_pct BETWEEN 10 AND 90),
 reserve_pct INTEGER NOT NULL DEFAULT 10 CHECK(reserve_pct BETWEEN 0 AND 50),
 standard_version INTEGER NOT NULL DEFAULT 1 CHECK(standard_version BETWEEN 1 AND 2),
 premium_version INTEGER NOT NULL DEFAULT 1 CHECK(premium_version BETWEEN 1 AND 2)
);
INSERT INTO policy(id) VALUES(1);
CREATE TABLE audit (
 seq INTEGER PRIMARY KEY, actor TEXT NOT NULL, action TEXT NOT NULL, target TEXT,
 detail TEXT NOT NULL CHECK(json_valid(detail)), at INTEGER NOT NULL DEFAULT(unixepoch())
);
CREATE INDEX audit_time ON audit(at);
CREATE TABLE entitlements (
 uid TEXT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
 code TEXT UNIQUE NOT NULL DEFAULT(lower(hex(randomblob(12)))),
 intent TEXT NOT NULL DEFAULT 'FREE' REFERENCES plans(id),
 paid_until INTEGER NOT NULL DEFAULT 0, reward_until INTEGER NOT NULL DEFAULT 0,
 registered_name TEXT NOT NULL
);
INSERT INTO entitlements(uid,registered_name) SELECT id,name FROM users;
CREATE TRIGGER provision_user AFTER INSERT ON users BEGIN
 INSERT INTO entitlements(uid,registered_name) VALUES(NEW.id,NEW.name);
END;
CREATE INDEX paid_expiry ON entitlements(paid_until);
CREATE INDEX reward_expiry ON entitlements(reward_until);
CREATE VIEW access_state AS SELECT uid,code,intent,paid_until,reward_until,registered_name,
 CASE WHEN paid_until>unixepoch() THEN 'PRO' WHEN reward_until>unixepoch() THEN 'REFERRAL_PRO' ELSE 'FREE' END AS plan,
 max(0,reward_until-max(paid_until,unixepoch())) AS banked FROM entitlements;
CREATE TABLE subscriptions (
 uid TEXT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
 state TEXT NOT NULL CHECK(state IN ('PENDING','ACTIVE','CANCELLED','EXPIRED')),
 started INTEGER, expires INTEGER, updated INTEGER NOT NULL DEFAULT(unixepoch()),
 CHECK(state<>'ACTIVE' OR (started IS NOT NULL AND expires>started))
);
CREATE VIEW subscription_state AS SELECT uid,started,expires,updated,
 CASE WHEN state='ACTIVE' AND expires<=unixepoch() THEN 'EXPIRED' ELSE state END AS status FROM subscriptions;
CREATE TABLE subscription_history (
 id TEXT PRIMARY KEY, uid TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 actor TEXT NOT NULL, event TEXT NOT NULL CHECK(event IN ('INTENT','GRANT','RENEW','CANCEL','EXPIRE')),
 at INTEGER NOT NULL DEFAULT(unixepoch()), expires INTEGER, reason TEXT NOT NULL
);
CREATE INDEX history_owner ON subscription_history(uid,at);
CREATE TRIGGER apply_subscription AFTER INSERT ON subscription_history
WHEN NEW.event IN ('GRANT','RENEW','CANCEL') BEGIN
 UPDATE entitlements SET reward_until=CASE WHEN reward_until>max(paid_until,unixepoch())
 THEN NEW.expires+reward_until-max(paid_until,unixepoch()) ELSE 0 END,paid_until=NEW.expires WHERE uid=NEW.uid;
 INSERT INTO subscriptions(uid,state,started,expires) VALUES(NEW.uid,CASE NEW.event WHEN 'CANCEL' THEN 'CANCELLED' ELSE 'ACTIVE' END,unixepoch(),NEW.expires)
 ON CONFLICT(uid) DO UPDATE SET state=excluded.state,started=CASE WHEN NEW.event='GRANT' THEN unixepoch() ELSE subscriptions.started END,expires=NEW.expires,updated=unixepoch();
 INSERT INTO audit(actor,action,target,detail) VALUES(NEW.actor,NEW.event,NEW.uid,json_object('event',NEW.id,'expires',NEW.expires,'reason',NEW.reason));
END;
-- HMAC of the canonical email is retained to stop delete/recreate farming.
CREATE TABLE registration_keys (
 digest TEXT PRIMARY KEY, first_uid TEXT REFERENCES users(id) ON DELETE SET NULL, created INTEGER NOT NULL DEFAULT(unixepoch())
);
CREATE INDEX registration_user ON registration_keys(first_uid);
CREATE TABLE referrals (
 id TEXT PRIMARY KEY, owner TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 friend TEXT UNIQUE REFERENCES users(id) ON DELETE SET NULL, identity_key TEXT UNIQUE NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('REVIEW','QUALIFIED','REJECTED','REVERSED')),
 risk TEXT NOT NULL, network TEXT, created INTEGER NOT NULL DEFAULT(unixepoch()),
 reviewer TEXT, reason TEXT, reviewed INTEGER, CHECK(owner<>friend)
);
CREATE INDEX referrals_owner ON referrals(owner,created);
CREATE INDEX referrals_review ON referrals(status,created);
CREATE INDEX referrals_network ON referrals(network,created);
CREATE TABLE rewards (
 seq INTEGER PRIMARY KEY, referral TEXT NOT NULL REFERENCES referrals(id) ON DELETE CASCADE,
 uid TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, kind TEXT NOT NULL CHECK(kind IN ('CREDIT','REVERSAL')),
 seconds INTEGER NOT NULL, at INTEGER NOT NULL DEFAULT(unixepoch()),
 UNIQUE(referral,kind), CHECK((kind='CREDIT' AND seconds>0) OR (kind='REVERSAL' AND seconds<=0))
);
CREATE INDEX rewards_owner ON rewards(uid,seq);
CREATE TRIGGER referral_signup AFTER INSERT ON referrals WHEN NEW.status='QUALIFIED' BEGIN
 INSERT INTO rewards(referral,uid,kind,seconds) SELECT NEW.id,NEW.owner,'CREDIT',reward_days*86400 FROM policy;
END;
CREATE TRIGGER referral_review AFTER UPDATE OF status ON referrals WHEN NEW.status<>OLD.status BEGIN
 INSERT INTO audit(actor,action,target,detail) VALUES(NEW.reviewer,'REFERRAL_'||NEW.status,NEW.id,json_object('reason',NEW.reason));
 INSERT INTO rewards(referral,uid,kind,seconds) SELECT NEW.id,NEW.owner,'CREDIT',reward_days*86400 FROM policy WHERE NEW.status='QUALIFIED';
 INSERT INTO rewards(referral,uid,kind,seconds)
 SELECT NEW.id,NEW.owner,'REVERSAL',-min(r.seconds,max(0,a.banked-coalesce((SELECT sum(t.seconds) FROM rewards t WHERE t.uid=r.uid AND t.seq>r.seq AND t.kind='CREDIT' AND NOT EXISTS(SELECT 1 FROM rewards x WHERE x.referral=t.referral AND x.kind='REVERSAL')),0)))
 FROM rewards r JOIN access_state a ON a.uid=r.uid WHERE r.referral=NEW.id AND r.kind='CREDIT' AND NEW.status='REVERSED';
END;
CREATE TRIGGER apply_reward AFTER INSERT ON rewards BEGIN
 UPDATE entitlements SET reward_until=max(unixepoch(),paid_until,reward_until)+NEW.seconds WHERE uid=NEW.uid;
END;
CREATE TRIGGER account_audit AFTER UPDATE OF disabled ON users WHEN NEW.disabled<>OLD.disabled BEGIN
 INSERT INTO audit(actor,action,target,detail) VALUES('system','STATUS_CHANGED',NEW.id,json_object('disabled',NEW.disabled));
END;
