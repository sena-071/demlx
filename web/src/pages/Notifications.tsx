import { useMemo, useState } from 'react';
import { Icon } from '@/components/ui/Icon';
import { Reveal } from '@/components/ui/Reveal';
import { NoticeRow } from '@/features/notifications/NoticeRow';
import { PushCard } from '@/features/notifications/PushCard';
import { useLocale } from '@/hooks/useLocale';
import { useNotices } from '@/hooks/useNotices';
import { usePageTitle } from '@/hooks/usePageTitle';
import { usePreferences } from '@/hooks/usePreferences';
import { useProgress } from '@/hooks/useProgress';
import { groupNotices, notices, unreadCount, visibleNotices } from '@/services/notifications';
import type { Bucket } from '@/services/notifications';
import type { NoticeKind } from '@/types';

type Filter = 'all' | 'unread' | NoticeKind;

const FILTERS: Array<{ value: Filter; label: string }> = [
  { value: 'all', label: 'All' },
  { value: 'unread', label: 'Unread' },
  { value: 'account', label: 'Account' },
  { value: 'release', label: 'Updates' },
  { value: 'event', label: 'Events' },
];

const WHEN: Record<Bucket, string> = {
  today: 'Today',
  week: 'This week',
  earlier: 'Earlier',
};

const EMPTY: Record<Filter, string> = {
  all: 'Account and platform updates land here.',
  unread: 'You have read everything.',
  account: 'Nothing about your account right now.',
  release: 'No platform updates right now.',
  event: 'Nothing on the calendar right now.',
};

/**
 * The whole list, with room the panel does not have: every notice, the
 * body unclipped, and a filter per stream.
 *
 * The rows are the same NoticeRow the bell renders, so reading one here
 * marks it read there, and the two can never say different things.
 */
export default function Notifications() {
  usePageTitle('Notifications');
  const all = useNotices();
  const prefs = usePreferences();
  const profile = useProgress();
  const locale = useLocale();
  const [filter, setFilter] = useState<Filter>('all');

  const username = profile.name.trim() || 'there';
  const list = useMemo(() => visibleNotices(all, prefs), [all, prefs]);
  const unread = unreadCount(list);

  const shown = useMemo(() => {
    if (filter === 'all') return list;
    if (filter === 'unread') return list.filter(n => !n.read);
    return list.filter(n => n.kind === filter);
  }, [list, filter]);

  const groups = useMemo(() => groupNotices(shown), [shown]);

  /* a stream the learner switched off in Settings has no tab worth showing */
  const tabs = FILTERS.filter(f => {
    if (f.value === 'release') return prefs.notifyReleases;
    if (f.value === 'event') return prefs.notifyEvents;
    return true;
  });

  return (
    <div className="wrap">
      <header className="page-head">
        <h1>Notifications</h1>
        <p className="lead mt-m">
          Everything DEMLX has told you, newest first. Opening one takes you where it
          points and marks it read.
        </p>
      </header>

      <div className="nfilters">
        <div className="nfilter-set" role="tablist" aria-label="Filter notifications">
          {tabs.map(tab => {
            const count = tab.value === 'unread' ? unread : null;
            return (
              <button
                className="nfilter"
                key={tab.value}
                role="tab"
                type="button"
                aria-selected={filter === tab.value}
                onClick={() => setFilter(tab.value)}
              >
                {tab.label}
                {count ? <span className="nfilter-n">{count}</span> : null}
              </button>
            );
          })}
        </div>

        <button
          className="btn btn-quiet btn-sm"
          type="button"
          disabled={unread === 0}
          onClick={() => notices.markAllRead()}
        >
          <Icon name="check" /> Mark all as read
        </button>
      </div>

      <PushCard />

      {shown.length === 0 ? (
        <div className="nempty">
          <span className="nempty-glyph" aria-hidden="true"><Icon name="bell" /></span>
          <h2>Nothing here, {username}.</h2>
          <p>{EMPTY[filter]}</p>
        </div>
      ) : (
        groups.map(group => (
          <Reveal as="section" className="ngroup" key={group.bucket}>
            <h2 className="ngroup-when">{WHEN[group.bucket]}</h2>
            {group.items.map(notice => (
              <NoticeRow
                key={notice.id}
                notice={notice}
                username={username}
                locale={locale}
                full
              />
            ))}
          </Reveal>
        ))
      )}
    </div>
  );
}
