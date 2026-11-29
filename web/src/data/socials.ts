/* ============================================================
   DEMLX — where to find us
   `url` is the honest part: an account that exists has one, an account
   that does not is marked pending rather than given a button that only
   raises a toast. The card reads differently in each case.
   ============================================================ */

import type { IconName } from '@/data/icons';

export interface Social {
  name: string;
  icon: IconName;
  /** the public handle, when there is an account to point at */
  handle?: string;
  /** omitted until the account is live */
  url?: string;
  note: string;
}

export const SOCIALS: Social[] = [
  {
    name: 'Instagram',
    icon: 'instagram',
    handle: '@del_xm',
    url: 'https://www.instagram.com/del_xm',
    note: 'The short version: what a lesson looks like from the inside.',
  },
  {
    name: 'LinkedIn',
    icon: 'linkedin',
    note: 'Releases, write-ups and what we are building next.',
  },
  {
    name: 'TikTok',
    icon: 'tiktok',
    note: 'Small explainers, one idea at a time.',
  },
];
