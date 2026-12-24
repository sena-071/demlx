-- Rolling windows include in-flight work. Unknown/failed usage stays reserved
-- globally for safety. Only successful Free completions cost a Free credit.
CREATE VIEW mentor_capacity AS
 WITH w AS (
 SELECT count(*) AS rd,
 count(*) FILTER(WHERE ts>unixepoch()-60) AS rm,
 count(*) FILTER(WHERE state='RESERVED' AND ts>unixepoch()-60) AS active,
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

CREATE VIEW mentor_students AS
 SELECT a.uid,a.plan,
 (SELECT count(*) FROM mentor_usage m WHERE m.uid=a.uid AND m.plan='FREE' AND m.state='SUCCESS') AS used,
 (SELECT count(*) FROM mentor_usage m WHERE m.uid=a.uid AND m.plan='FREE' AND m.state='RESERVED' AND m.ts>unixepoch()-60) AS held,
 (SELECT count(*) FROM mentor_usage m WHERE m.uid=a.uid AND m.ts>unixepoch()-60) AS student_minute,
 (SELECT count(*) FROM mentor_usage m WHERE m.uid=a.uid AND m.ts>unixepoch()-86400 AND (m.state='SUCCESS' OR (m.state='RESERVED' AND m.ts>unixepoch()-60))) AS student_day
 FROM access_state a;
