import { sql, requireThat, type Ctx } from "./core";
export function admin(c: Ctx) {
    const u = c.get("user");
    requireThat(u.role === "admin", 403, "forbidden");
    return u.id;
}
export function audit(c: Ctx, action: string, target: string, detail: unknown) {
    return sql(
        c.env.DB,
        "INSERT INTO audit(actor,action,target,detail) VALUES(?,?,?,?)",
        admin(c),
        action,
        target,
        JSON.stringify(detail),
    );
}
const throwaway =
    /(^|\.)(mailinator\.com|10minutemail\.com|temp-mail\.org|guerrillamail\.com|yopmail\.com|sharklasers\.com|tempmail\.com|trashmail\.com|getnada\.com)$/i;
export const disposable = (email: string) =>
    throwaway.test(email.split("@")[1]!);
