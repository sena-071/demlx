// Type-only handoff. Legacy award designs remain readable in history.
export type Template = "PARTICIPATION" | "STANDARD" | "PREMIUM";
export type CourseAccess = Record<string, true>;
export type Track = "machine-learning" | "data-engineering";
export type Scope = Track | `course:${string}`;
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
