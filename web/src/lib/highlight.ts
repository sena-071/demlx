/* ============================================================
   DEMLX — light syntax colouring for lesson code blocks.
   Small on purpose: Python and SQL are the only languages taught.
   ============================================================ */

const PY = /\b(and|as|assert|break|class|continue|def|del|elif|else|except|False|finally|for|from|global|if|import|in|is|lambda|None|nonlocal|not|or|pass|raise|return|True|try|while|with|yield|print|len|range|int|str|float|list|dict|set|tuple|open|sum|min|max|sorted|enumerate|zip|type|input)\b/g;
const SQL = /\b(SELECT|FROM|WHERE|GROUP BY|ORDER BY|HAVING|JOIN|LEFT JOIN|RIGHT JOIN|INNER JOIN|OUTER JOIN|ON|AS|AND|OR|NOT|NULL|IS|IN|LIKE|BETWEEN|LIMIT|OFFSET|INSERT INTO|VALUES|UPDATE|SET|DELETE|CREATE|TABLE|PRIMARY KEY|FOREIGN KEY|REFERENCES|ALTER|DROP|DISTINCT|COUNT|SUM|AVG|MIN|MAX|CASE|WHEN|THEN|ELSE|END|UNION|ALL|WITH|DESC|ASC)\b/gi;

export const escapeHtml = (value: string): string =>
  String(value).replace(/[&<>"']/g, c =>
    ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c] as string));

/** Returns HTML with <span class="tok-*"> wrappers. Input is escaped first. */
export function highlight(code: string, lang = 'text'): string {
  let out = escapeHtml(code);
  const stash: string[] = [];
  /* The placeholder has to be something code can never contain. Spaces round
     the index are not safe: `10 + 3` then looks like a stashed token and the
     restore turns the 10 into stash[10], i.e. "undefined". */
  const keep = (html: string) => `\u0000${stash.push(html) - 1}\u0000`;

  // strings first, then comments, so quoted hashes survive
  out = out.replace(/(&quot;|&#39;)(?:(?!\1)[\s\S])*?\1/g, m => keep(`<span class="tok-s">${m}</span>`));
  if (lang === 'python') {
    out = out.replace(/#[^\n]*/g, m => keep(`<span class="tok-c">${m}</span>`));
    out = out.replace(PY, m => `<span class="tok-k">${m}</span>`);
    out = out.replace(/\b(\d+(?:\.\d+)?)\b/g, '<span class="tok-n">$1</span>');
    out = out.replace(/\b([a-zA-Z_]\w*)(?=\()/g, '<span class="tok-f">$1</span>');
  } else if (lang === 'sql') {
    out = out.replace(/--[^\n]*/g, m => keep(`<span class="tok-c">${m}</span>`));
    out = out.replace(SQL, m => `<span class="tok-k">${m}</span>`);
    out = out.replace(/\b(\d+(?:\.\d+)?)\b/g, '<span class="tok-n">$1</span>');
  }
  return out.replace(/\u0000(\d+)\u0000/g, (whole, i: string) => stash[Number(i)] ?? whole);
}
