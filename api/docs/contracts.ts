// Type-only handoff. Legacy award designs remain readable in history.
export type Template = "PARTICIPATION" | "STANDARD" | "PREMIUM";
export type CourseAccess = Record<string, true>;
export type Track = "machine-learning" | "data-engineering";
export type Scope = Track | `course:${string}`;
export interface Session {
    email: string;
    name: string;
    role: "student" | "admin";
    verified: true;
    at: number;
}
export interface EmailChallenge {
    challengeId: string;
    expiresIn: 600;
}
export type RequestCode = { email: string } & (
    | { purpose?: "login"; turnstileToken?: string }
    | { purpose: "recover"; turnstileToken: string }
);
export type GoogleStart =
    | { intent: "login" | "link" }
    | { intent: "register"; acceptTerms: true; turnstileToken: string };
export type Providers = { email: boolean; password: boolean; google: boolean };
export type AuthMethods = Providers;
export type PasswordForgot = { email: string; turnstileToken: string };
export type PasswordLogin = PasswordForgot & { password: string };
export type PasswordRegistration = PasswordLogin & {
    name: string;
    acceptTerms: true;
};
export type RegistrationVerification = { token: string; password: string };
export type PasswordReset = { token: string; password: string };
export type PasswordChange = { currentPassword: string; password: string };
export type Intake = { status: "received" };
export interface AuthMetrics {
    accounts: {
        total: number;
        verificationRecorded: number;
        emailEnabled: number;
        passwordEnabled: number;
        googleLinked: number;
    };
    activeSessions: number;
    events24h: Array<{
        method: "email" | "google" | "session";
        event: string;
        n: number;
    }>;
}

export type Verify = { challengeId: string; code: string } & (
    | {
          name?: never;
          acceptTerms?: never;
          turnstileToken?: never;
      }
    | {
          name: string;
          acceptTerms: true;
          turnstileToken: string;
      }
);
export interface MentorLimits {
    window: "rolling_day";
    resetsAt: string | null;
    minuteLimit: number;
    minuteRemaining: number;
    limit: number;
    remaining: number;
    available: boolean;
    reason:
        | "in_flight"
        | "provider"
        | "provider_day"
        | "provider_minute"
        | "busy"
        | "fair_day"
        | "fair_minute"
        | "shared_day"
        | "shared_minute"
        | "unconfigured"
        | null;
    retryAfter: number | null;
}
export type MentorReply = {
    role: "assistant";
    text: string;
    at: number;
    limits: MentorLimits;
};
export interface Eligibility {
    scope: Scope;
    subject: string;
    track: Track;
    course: string | null;
    required: number;
    completed: number;
    eligible: boolean;
    certificateId: string | null;
}
export interface Participation {
    id: string;
    name: string;
    title: "Certificate of Participation";
    type: "participation";
    course: string | null;
    track: Track;
    subject: string;
    issued: string;
}
export type Verification = Participation & { accredited: false };
export type Certificate = Participation & {
    template: Template;
    templateVersion: 1 | 2;
    verificationUrl: string;
};
export interface AdminPolicy {
    user_day: number;
    user_minute: number;
    rpm: number;
    rpd: number;
    tpm: number;
    tpd: number;
    input_tpm: number;
    output_tpm: number;
    concurrent: number;
    safety_pct: number;
}
export interface Challenge {
    id: string;
    title: string;
    prompt: string;
    dataset: string;
    opens: number;
    closes: number;
    xp: 150;
    completed: 0 | 1;
}
export interface Activity {
    courses: Array<{ id: string; total: number; completed: number }>;
    assessments: Array<{ item: string; attempts: number; best: number }>;
    days: Array<{ day: string }>;
}
export interface Project {
    id: string;
    course: string;
    title: string;
    brief: string;
    work: null | { project: string; submission: string; updated: number };
}
