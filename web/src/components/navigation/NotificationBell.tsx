import { useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Icon } from '@/components/ui/Icon';
import { fillName } from '@/data/notifications';
import type { IconName } from '@/data/icons';
import { useNotices } from '@/hooks/useNotices';
import { usePreferences } from '@/hooks/usePreferences';
import { useProgress } from '@/hooks/useProgress';
import { timeAgo } from '@/lib/format';
import { notices, unreadCount, visibleNotices } from '@/services/notifications';
import type { Notice, NoticeKind } from '@/types';

const KIND_ICON: Record<NoticeKind, IconName> = {
  account: 'profile',
  release: 'spark',
  event: 'events',
};

const KIND_LABEL: Record<NoticeKind, string> = {
  account: 'account',
  release: 'update',
  event: 'events',
};

/**
 * The bell in the internal bar. Account and platform notices, addressed
 * to the learner by username, with the unread count on the glyph.
 * The list is local until the API exists — see services/notifications.
 */
export function NotificationBell() {
  const all = useNotices();
  const prefs = usePreferences();
  const profile = useProgress();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const boxRef = useRef<HTMLDivElement>(null);
  const btnRef = useRef<HTMLButtonElement>(null);

  const username = profile.name.trim() || 'there';
  const list = useMemo(() => visibleNotices(all, prefs), [all, prefs]);
  const unread = unreadCount(list);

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

  const openNotice = (notice: Notice) => {
    notices.markRead(notice.id);
    if (!notice.to) return;
    setOpen(false);
    navigate(notice.to);
  };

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
          {unread > 0 ? (
            <button className="notif-clear" type="button" onClick={() => notices.markAllRead()}>
              Mark all read
            </button>
          ) : null}
        </div>

        <div className="notif-list">
          {list.length === 0 ? (
            <p className="notif-none">
              Nothing yet, {username}. Account and platform updates land here.
            </p>
          ) : (
            list.map(notice => {
              const body = (
                <>
                  <span className="notif-glyph"><Icon name={KIND_ICON[notice.kind]} /></span>
                  <span className="notif-copy">
                    <b>{fillName(notice.title, username)}</b>
                    <span className="notif-body">{fillName(notice.body, username)}</span>
                    <span className="notif-meta">
                      {KIND_LABEL[notice.kind]} · {timeAgo(notice.at)}
                    </span>
                  </span>
                  {notice.read ? null : <span className="notif-dot" aria-label="Unread" />}
                </>
              );

              return (
                <button
                  className={`notif${notice.read ? '' : ' unread'}`}
                  key={notice.id}
                  type="button"
                  onClick={() => openNotice(notice)}
                >
                  {body}
                </button>
              );
            })
          )}
        </div>

        <div className="notif-foot">
          <button
            className="notif-clear"
            type="button"
            onClick={() => { setOpen(false); navigate('/profile#settings'); }}
          >
            Notification settings
          </button>
        </div>
      </div>
    </div>
  );
}
