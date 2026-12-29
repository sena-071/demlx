/* Small formatting helpers shared across pages. */

export const initials = (name: string): string =>
  name.trim().split(/\s+/).map(w => w[0] ?? '').join('').slice(0, 2).toUpperCase();

export const monthYear = (iso: string): string => {
  const d = new Date(iso);
  return Number.isNaN(d.valueOf()) ? '—' : d.toLocaleDateString('en-GB', { month: 'long', year: 'numeric' });
};

export const shortMonth = (iso: string): string => {
  const d = new Date(iso);
  return Number.isNaN(d.valueOf()) ? '—' : d.toLocaleDateString('en-GB', { month: 'short', year: 'numeric' });
};

export const fullDate = (iso: string): string => {
  const d = new Date(iso);
  return Number.isNaN(d.valueOf())
    ? '—'
    : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
};

export const dayMonth = (iso: string): string => {
  const d = new Date(iso);
  return Number.isNaN(d.valueOf()) ? '—' : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' });
};

export const trackLabel = (stage: string): string =>
  stage === 'MLOps' ? 'MLOps' : stage === 'Machine Learning' ? 'ML' : 'data eng.';

export const pad2 = (n: number): string => String(n).padStart(2, '0');

export const isEmail = (value: string): boolean => /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(value.trim());

/** 8–32 characters with upper, lower, digit and symbol. */
export const isStrongPassword = (value: string): boolean =>
  /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,32}$/.test(value);

/** "just now", "4h ago", "3d ago", then a plain date. */
export function timeAgo(iso: string): string {
  const then = new Date(iso).getTime();
  if (Number.isNaN(then)) return '';
  const mins = Math.floor((Date.now() - then) / 60000);
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins}m ago`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  if (days < 7) return `${days}d ago`;
  return dayMonth(iso);
}
