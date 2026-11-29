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
  /* The placeholder has to be something code can never contain, AND something
     the later passes cannot match. A plain decimal index fails the second
     test: the number pass below wraps the index itself in a <span>, which
     breaks the placeholder so the stashed string never comes back and the
     reader sees a bare digit where their code had a string. So the index is
     written with private-use characters, which are neither digits, word
     characters nor letters, and therefore invisible to every pass. */
  const DIGITS = '';
  const enc = (n: number) => String(n).replace(/\d/g, d => DIGITS[Number(d)]);
  const dec = (s: string) => s.replace(/[-]/g, c =>
    String(c.charCodeAt(0) - 0xE000));
  const keep = (html: string) => `\u0000${enc(stash.push(html) - 1)}\u0000`;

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
  /* Strings are stashed before comments, so a comment containing a quote has
     a placeholder nested inside its own stashed HTML. replace() does not
     rescan what it inserts, so one pass would leave that inner placeholder in
     the output and the quoted text would simply disappear. Repeat until no
     placeholder is left; the stash only ever shrinks, so this terminates. */
  for (let pass = 0; pass <= stash.length && out.includes('\u0000'); pass += 1) {
    out = out.replace(/\u0000([-]+)\u0000/g,
      (whole, i: string) => stash[Number(dec(i))] ?? whole);
  }
  return out;
}
