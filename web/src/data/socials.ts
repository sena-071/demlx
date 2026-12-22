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

/* The accounts the owner wants listed under "Follow us" on the home page.
   None has a confirmed address yet, so each is shown as pending: no link,
   no guessed handle, no platform home page standing in for an account.
   Put the exact profile or invite URL in `url` when the owner confirms it. */
export const CONTACT_SOCIALS: Pick<Social, 'name' | 'icon' | 'url'>[] = [
  { name: 'Discord', icon: 'discord' },
  { name: 'TikTok', icon: 'tiktok' },
  { name: 'LinkedIn', icon: 'linkedin' },
  { name: 'Facebook', icon: 'facebook' },
  { name: 'YouTube', icon: 'youtube' },
];
