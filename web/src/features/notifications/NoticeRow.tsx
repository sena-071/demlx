import { useNavigate } from 'react-router-dom';
import { Icon } from '@/components/ui/Icon';
import { fillName } from '@/data/notifications';
import { notices } from '@/services/notifications';
import type { Notice, NoticeKind } from '@/types';

/** The chip that names the stream a notice came from. */
const KIND_CHIP: Record<NoticeKind, string> = {
  account: 'ACCOUNT',
  release: 'UPDATE',
  event: 'EVENT',
};

/**
 * The date a notice landed, written out rather than counted back from
 * now. Relative ages read well for the last hour and badly after that:
 * "9d" tells a learner nothing they can place.
 */
export function noticeDate(iso: string, locale: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return '';
  return d.toLocaleDateString(locale, { month: 'short', day: 'numeric', year: 'numeric' });
}

/**
 * One notice, in the panel or on the page. `full` drops the two-line
 * clamp and lets the body run, which is the whole reason the page
 * exists; everything else about the row is identical in both places so
 * they cannot drift apart.
 */
export function NoticeRow({ notice, username, locale, full = false, onOpen }: {
  notice: Notice;
  username: string;
  locale: string;
  full?: boolean;
  onOpen?: () => void;
}) {
  const navigate = useNavigate();
  const title = fillName(notice.title, username);

  const open = () => {
    notices.markRead(notice.id);
    if (!notice.to) return;
    onOpen?.();
    navigate(notice.to);
  };

  return (
    <article className={`nrow${notice.read ? '' : ' unread'}${full ? ' nrow-full' : ''}`}>
      <button
        className="nrow-hit"
        type="button"
        aria-label={notice.to ? `${title} — ${notice.action}` : title}
        onClick={open}
      >
        <span className="nrow-chips">
          {notice.read ? null : <span className="chip-new">NEW</span>}
          <span className="chip-kind">{KIND_CHIP[notice.kind]}</span>
          {notice.todo ? <span className="chip-todo">ACTION NEEDED</span> : null}
          <b className="nrow-title">{title}</b>
        </span>

        <p className="nrow-body">{fillName(notice.body, username)}</p>

        <span className="nrow-foot">
          <time dateTime={notice.at} dir="auto">{noticeDate(notice.at, locale)}</time>
          {notice.to ? (
            <span className="nrow-act">{notice.action} <Icon name="arrow" /></span>
          ) : null}
        </span>
      </button>

      <button
        className="nrow-x"
        type="button"
        aria-label={`Dismiss: ${title}`}
        onClick={() => notices.dismiss(notice.id)}
      >
        <Icon name="close" />
      </button>
    </article>
  );
}
