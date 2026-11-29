import { useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Icon } from '@/components/ui/Icon';
import { NoticeRow } from '@/features/notifications/NoticeRow';
import { PushCard } from '@/features/notifications/PushCard';
import { useLocale } from '@/hooks/useLocale';
import { useNotices } from '@/hooks/useNotices';
import { usePreferences } from '@/hooks/usePreferences';
import { useProgress } from '@/hooks/useProgress';
import { notices, unreadCount, visibleNotices } from '@/services/notifications';

/** How many fit in the panel before it is worth going to the page. */
const PREVIEW = 6;

/**
 * The bell in the internal bar: the most recent notices, the opt-in for
 * browser alerts, and a way through to the whole list.
 *
 * The rows themselves are NoticeRow, shared with the page, so the two
 * surfaces cannot drift. The list is local until the API exists — see
 * services/notifications.
 */
export function NotificationBell() {
  const all = useNotices();
  const prefs = usePreferences();
  const profile = useProgress();
  const locale = useLocale();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const boxRef = useRef<HTMLDivElement>(null);
  const btnRef = useRef<HTMLButtonElement>(null);

  const username = profile.name.trim() || 'there';
  const list = useMemo(() => visibleNotices(all, prefs), [all, prefs]);
  const unread = unreadCount(list);
  const shown = list.slice(0, PREVIEW);

  /* Escape closes and hands focus back; a click outside just closes */
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== 'Escape') return;
      setOpen(false);
      btnRef.current?.focus();
    };
    const onClick = (e: MouseEvent) => {
      if (!boxRef.current?.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener('keydown', onKey);
    document.addEventListener('click', onClick);
    return () => {
      document.removeEventListener('keydown', onKey);
      document.removeEventListener('click', onClick);
    };
  }, [open]);

  return (
    <div className="bellbox" ref={boxRef}>
      <button
        className={`icon-btn bell-btn${unread ? ' has-unread' : ''}`}
        id="bell-btn"
        ref={btnRef}
        type="button"
        aria-label={unread ? `Notifications, ${unread} unread` : 'Notifications'}
        aria-expanded={open}
        aria-controls="bell-panel"
        aria-haspopup="true"
        onClick={() => setOpen(v => !v)}
      >
        <Icon name="bell" />
        {unread > 0 ? <span className="bell-count" aria-hidden="true">{unread > 9 ? '9+' : unread}</span> : null}
      </button>

      <div
        className="notif-panel"
        id="bell-panel"
        role="group"
        aria-labelledby="bell-title"
        hidden={!open}
      >
        <div className="notif-head">
          <h2 id="bell-title">Notifications</h2>
          {unread > 0 ? <span className="notif-unread">{unread} unread</span> : null}
        </div>

        <div className="notif-list">
          <PushCard />

          {shown.length === 0 ? (
            <p className="notif-none">
              Nothing yet, {username}. Account and platform updates land here.
            </p>
          ) : (
            shown.map(notice => (
              <NoticeRow
                key={notice.id}
                notice={notice}
                username={username}
                locale={locale}
                onOpen={() => setOpen(false)}
              />
            ))
          )}
        </div>

        <div className="notif-foot">
          <button
            className="notif-link"
            type="button"
            disabled={unread === 0}
            onClick={() => notices.markAllRead()}
          >
            Mark all as read
          </button>
          <button
            className="notif-link notif-all"
            type="button"
            onClick={() => { setOpen(false); navigate('/notifications'); }}
          >
            See all notifications
          </button>
        </div>
      </div>
    </div>
  );
}
