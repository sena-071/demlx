import { useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Icon } from '@/components/ui/Icon';
import { SEARCHABLE_PAGES } from '@/data/navigation';
import { useContent } from '@/hooks/useContent';
import { trackLabel } from '@/lib/format';
import type { ContentLibrary } from '@/types';

type HitKind = 'page' | 'course' | 'lesson' | 'quiz';

interface Hit {
  group: 'Pages' | 'Courses' | 'Quizzes' | 'Lessons';
  kind: HitKind;
  label: string;
  to: string;
  tail: string;
  hay: string;
}

const GROUP_RANK: Record<Hit['group'], number> = { Pages: 0, Courses: 1, Quizzes: 2, Lessons: 3 };
const KIND_ICON: Record<HitKind, 'fileLines' | 'courses' | 'book' | 'quiz'> = {
  page: 'fileLines', course: 'courses', lesson: 'book', quiz: 'quiz',
};

function buildIndex(library: ContentLibrary | null): Hit[] {
  const index: Hit[] = SEARCHABLE_PAGES.map(([label, to]) => ({
    group: 'Pages', kind: 'page', label, to, tail: 'page', hay: label.toLowerCase(),
  }));
  if (!library) return index;

  Object.values(library.courses).forEach(c => index.push({
    group: 'Courses', kind: 'course', label: c.title, to: `/courses/${c.id}`,
    tail: trackLabel(c.stage),
    hay: `${c.title} ${c.description} ${(c.skills ?? []).join(' ')} ${(c.tools ?? []).join(' ')}`.toLowerCase(),
  }));
  Object.values(library.lessons).forEach(l => index.push({
    group: 'Lessons', kind: 'lesson', label: l.title, to: `/lessons/${l.id}`,
    tail: library.courses[l.course]?.title ?? '', hay: l.title.toLowerCase(),
  }));
  Object.values(library.quizzes).forEach(q => index.push({
    group: 'Quizzes', kind: 'quiz', label: q.title, to: `/quizzes/${q.id}`,
    tail: q.course_title, hay: `${q.title} ${q.course_title}`.toLowerCase(),
  }));
  return index;
}

/** Highlights the matched run inside a label without dangerouslySetInnerHTML. */
function Marked({ label, query }: { label: string; query: string }) {
  const at = label.toLowerCase().indexOf(query);
  if (at < 0) return <>{label}</>;
  return (
    <>
      {label.slice(0, at)}
      <mark>{label.slice(at, at + query.length)}</mark>
      {label.slice(at + query.length)}
    </>
  );
}

export function GlobalSearch() {
  const { library } = useContent();
  const navigate = useNavigate();
  const [query, setQuery] = useState('');
  const [open, setOpen] = useState(false);
  const [cursor, setCursor] = useState(-1);
  const boxRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const index = useMemo(() => buildIndex(library), [library]);

  const hits = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (q.length < 2) return [];
    return index
      .filter(d => d.hay.includes(q))
      .sort((a, b) => {
        const sa = a.label.toLowerCase().startsWith(q) ? 0 : 1;
        const sb = b.label.toLowerCase().startsWith(q) ? 0 : 1;
        return sa - sb || GROUP_RANK[a.group] - GROUP_RANK[b.group] || a.label.length - b.label.length;
      })
      .slice(0, 8);
  }, [index, query]);

  const q = query.trim().toLowerCase();
  const showPanel = open && q.length >= 2;

  /* "/" focuses search, a click outside closes it */
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const tag = (document.activeElement as HTMLElement | null)?.tagName ?? '';
      if (e.key === '/' && !/^(INPUT|TEXTAREA|SELECT)$/.test(tag)) {
        e.preventDefault();
        inputRef.current?.focus();
        inputRef.current?.select();
      }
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
  }, []);

  const go = (to: string) => {
    setOpen(false);
    setQuery('');
    setCursor(-1);
    navigate(to);
  };

  const move = (step: number) => {
    if (!hits.length) return;
    setCursor(c => (c + step + hits.length) % hits.length);
  };

  let lastGroup = '';

  return (
    <div className="topsearch" role="search" ref={boxRef}>
      <label className="sr" htmlFor="global-search">Search DEMLX</label>
      <Icon name="search" />
      <input
        className="input"
        id="global-search"
        ref={inputRef}
        type="search"
        autoComplete="off"
        role="combobox"
        aria-expanded={showPanel}
        aria-controls="search-results"
        aria-autocomplete="list"
        placeholder="Search courses, lessons, quizzes"
        value={query}
        onChange={e => { setQuery(e.target.value); setCursor(-1); setOpen(true); }}
        onFocus={() => setOpen(true)}
        onKeyDown={e => {
          if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
          else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
          else if (e.key === 'Enter' && cursor >= 0 && hits[cursor]) { e.preventDefault(); go(hits[cursor].to); }
          else if (e.key === 'Escape') { setQuery(''); setOpen(false); inputRef.current?.blur(); }
        }}
      />
      <div className="search-panel" id="search-results" role="listbox" aria-label="Search results" hidden={!showPanel}>
        {hits.length === 0 ? (
          <p className="search-none">Nothing matches “{query.trim()}”.</p>
        ) : (
          hits.map((hit, i) => {
            const header = hit.group !== lastGroup ? hit.group : null;
            lastGroup = hit.group;
            return (
              <div key={`${hit.to}-${i}`}>
                {header ? <p className="search-group">{header}</p> : null}
                <a
                  className="search-item"
                  role="option"
                  href={hit.to}
                  aria-selected={i === cursor}
                  onClick={e => { e.preventDefault(); go(hit.to); }}
                >
                  <Icon name={KIND_ICON[hit.kind]} />
                  <b><Marked label={hit.label} query={q} /></b>
                  {hit.tail ? <span className="tail">{hit.tail}</span> : null}
                </a>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
