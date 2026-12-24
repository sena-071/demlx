import {
    api,
    Problem,
    sql,
    newId,
    seconds,
    iso,
    type Ctx,
    requireThat,
} from "./core";
export const maxOutput = 700;
type Status = {
    student_day: number;
    student_minute: number;
    day_limit: number;
    user_minute: number;
    reason: string | null;
    blocked: number;
    minute_retry: number | null;
    day_retry: number | null;
    user_minute_retry: number | null;
    user_day_retry: number | null;
    requests_reset: number | null;
    tokens_reset: number | null;
};
const decision = `WITH limits AS (
 SELECT *,min(user_day,max(1,min(rpd,coalesce(reported_rpd,rpd))*(100-safety_pct)/400)) AS day_limit
 FROM mentor_students CROSS JOIN mentor_capacity CROSS JOIN
 (SELECT ? AS estimate,? AS max_output,? AS cost) WHERE uid=?
)
SELECT *, CASE
 WHEN blocked>unixepoch() THEN 'provider'
 WHEN requests_reset>unixepoch() AND requests_left<=active THEN 'provider_day'
 WHEN tokens_reset>unixepoch() AND tokens_left<cost+inflight_tokens THEN 'provider_minute'
 WHEN held>0 THEN 'in_flight'
 WHEN student_day>=day_limit THEN 'fair_day'
 WHEN student_minute>=user_minute THEN 'fair_minute'
 WHEN active>=concurrent THEN 'busy'
 WHEN day_requests<1 OR day_tokens<cost THEN 'shared_day'
 WHEN minute_requests<1 OR minute_tokens<cost OR input_remaining<estimate OR output_remaining<max_output THEN 'shared_minute'
 END AS reason FROM limits`;

const params = (c: Ctx, n: number) =>
    [n, maxOutput, n + maxOutput, c.get("user").id] as const;
function wait(s: Status) {
    if (!s.reason) return null;
    if (s.reason === "busy" || s.reason === "in_flight") return 5;
    const resets: Record<string, number | null> = {
        provider: s.blocked,
        provider_day: s.requests_reset,
        provider_minute: s.tokens_reset,
        fair_day: s.user_day_retry,
        fair_minute: s.user_minute_retry,
        shared_day: s.day_retry,
        shared_minute: s.minute_retry,
    };
    const until = resets[s.reason];
    return until ? Math.max(1, until - seconds()) : null;
}
async function status(c: Ctx, n: number) {
    const row = await sql(c.env.DB, decision, ...params(c, n)).first<Status>();
    requireThat(row, 401, "sign_in_required");
    return row;
}
function limits(c: Ctx, s: Status) {
    const configured =
        !!c.env.GROQ_API_KEY && c.env.GROQ_MODEL === "openai/gpt-oss-20b";
    return {
        window: "rolling_day",
        resetsAt: s.user_day_retry ? iso(s.user_day_retry) : null,
        limit: s.day_limit,
        remaining: Math.max(0, s.day_limit - s.student_day),
        minuteLimit: s.user_minute,
        minuteRemaining: Math.max(0, s.user_minute - s.student_minute),
        available: configured && !s.reason,
        reason: configured ? s.reason : "unconfigured",
        retryAfter: configured ? wait(s) : null,
    };
}
// Estimate a short question. Final admission uses the actual prompt.
api.get("/mentor/limits", async (c) => c.json(limits(c, await status(c, 900))));

export async function reserve(c: Ctx, n: number) {
    const id = newId();
    // A single write both checks all limits and acquires the slot. A read
    // followed by a separate insert would allow simultaneous overspending.
    const row = await sql(
        c.env.DB,
        `INSERT INTO mentor_usage(id,uid,model,input,output,state)
 SELECT ?,uid,?,estimate,max_output,'RESERVED' FROM (${decision}) WHERE reason IS NULL RETURNING id`,
        id,
        c.env.GROQ_MODEL,
        ...params(c, n),
    ).first();
    if (!row) {
        const s = await status(c, n);
        const retry = wait(s);
        if (retry) c.header("Retry-After", String(retry));
        throw new Problem(429, "rate_limited");
    }
    return id;
}
function duration(v: string | null) {
    if (!v) return null;
    if (/^\d+(\.\d+)?$/.test(v)) return Math.ceil(Number(v));
    const matches = Array.from(v.matchAll(/(\d+(?:\.\d+)?)(ms|s|m|h|d)/g));
    if (matches.length)
        return Math.ceil(
            matches.reduce(
                (t, m) =>
                    t +
                    Number(m[1]) *
                        ({ ms: 0.001, s: 1, m: 60, h: 3600, d: 86400 }[m[2]!] ??
                            0),
                0,
            ),
        );
    const date = Date.parse(v);
    return Number.isFinite(date)
        ? Math.max(1, Math.ceil(date / 1000) - seconds())
        : null;
}
export function retrySeconds(h: Headers) {
    return Math.max(1, duration(h.get("retry-after")) ?? 60);
}
export async function finish(
    c: Ctx,
    id: string,
    state: "FAILED" | "SUCCESS" | "LIMITED",
    h?: Headers,
    usage?: { prompt_tokens: number; completion_tokens: number },
) {
    const db = c.env.DB;
    const ops = [
        sql(
            db,
            `UPDATE mentor_usage SET state=?,finished=unixepoch(),input=coalesce(?,input),output=coalesce(?,output),measured=? WHERE id=? AND state='RESERVED'`,
            state,
            usage?.prompt_tokens ?? null,
            usage?.completion_tokens ?? null,
            +!!usage,
            id,
        ),
    ];
    if (h) {
        const value = (name: string) => {
            const v = h.get("x-ratelimit-" + name);
            return v && /^\d{1,12}$/.test(v) ? Number(v) : null;
        };
        const now = seconds();
        ops.push(
            sql(
                db,
                `UPDATE provider_limits SET observed=?,blocked=max(blocked,?),rpd=coalesce(?,rpd),tpm=coalesce(?,tpm),
  requests_left=coalesce(?,requests_left),tokens_left=coalesce(?,tokens_left),
  requests_reset=coalesce(?,requests_reset),tokens_reset=coalesce(?,tokens_reset) WHERE id=1`,
                now,
                state === "LIMITED" ? now + retrySeconds(h) : 0,
                value("limit-requests"),
                value("limit-tokens"),
                value("remaining-requests"),
                value("remaining-tokens"),
                value("remaining-requests") === null
                    ? null
                    : now +
                          (duration(h.get("x-ratelimit-reset-requests")) ??
                              86400),
                value("remaining-tokens") === null
                    ? null
                    : now + (duration(h.get("x-ratelimit-reset-tokens")) ?? 60),
            ),
        );
    }
    // Read the learner's updated limits in the same transaction as completion.
    if (state === "SUCCESS") ops.push(sql(db, decision, ...params(c, 900)));
    const batch = await db.batch<Status>(ops);
    requireThat(batch[0]!.meta.changes, 503, "mentor_unavailable");
    const snapshot = state === "SUCCESS" ? batch.at(-1)?.results[0] : undefined;
    return snapshot ? limits(c, snapshot) : undefined;
}
