/* The authenticated sidebar and the public home bar, in one place. */
import type { NavSection } from '@/types';

/* The setup guide is deliberately absent from the rail: it is a one-time
   errand, not a place to come back to. It is named in exactly one place —
   the notice at the top of the path — and reached from there. */
export const SIDEBAR: NavSection[] = [
  {
    title: 'Learn',
    items: [
      { to: '/path', label: 'Path', icon: 'path' },
      { to: '/courses', label: 'Courses', icon: 'courses' },
      { to: '/projects', label: 'Projects', icon: 'flag' },
      { to: '/resources', label: 'Resources', icon: 'resources' },
    ],
  },
  {
    title: 'Test',
    items: [
      { to: '/quizzes', label: 'Quizzes', icon: 'quiz' },
      { to: '/assessments', label: 'Assessments', icon: 'assessment' },
    ],
  },
  {
    title: 'Compete',
    items: [
      { to: '/challenges', label: 'Challenges', icon: 'challenge' },
      { to: '/events', label: 'Events', icon: 'events' },
    ],
  },
  {
    title: 'Community',
    items: [
      { to: '/overview', label: 'Overview', icon: 'overview' },
      { to: '/leaderboard', label: 'Leaderboard', icon: 'leaderboard' },
    ],
  },
  {
    title: 'My space',
    items: [
      { to: '/profile', label: 'Profile', icon: 'profile' },
    ],
  },
];

/** Pages the global search can jump to. */
export const SEARCHABLE_PAGES: Array<[label: string, to: string]> = [
  ['Path', '/path'],
  ['Courses', '/courses'],
  ['Projects', '/projects'],
  ['Quizzes', '/quizzes'],
  ['Assessments', '/assessments'],
  ['Community overview', '/overview'],
  ['Challenges', '/challenges'],
  ['Leaderboard', '/leaderboard'],
  ['Events', '/events'],
  ['Notifications', '/notifications'],
  ['Resources', '/resources'],
  ['Write-ups', '/write-ups'],
  ['About', '/about'],
  ['Mentor', '/mentor'],
  ['My space', '/profile'],
];
