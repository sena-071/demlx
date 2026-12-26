import { useEffect } from 'react';
import { canonical } from '@/data/site';

function setHead(selector: string, attr: 'href' | 'content', value: string) {
  const el = document.head.querySelector(selector);
  if (el) el.setAttribute(attr, value);
}

/**
 * Keeps the document title in the DEMLX house format, and the canonical
 * address and sharing card on the official domain (demlx.tech) for the
 * page being shown, whichever host serves it.
 */
export function usePageTitle(title: string) {
  useEffect(() => {
    document.title = `${title} · DEMLX`;
    const url = canonical(window.location.pathname);
    setHead('link[rel="canonical"]', 'href', url);
    setHead('meta[property="og:url"]', 'content', url);
    setHead('meta[property="og:title"]', 'content', document.title);
  }, [title]);
}
