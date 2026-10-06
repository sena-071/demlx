/* resources: official documentation and public datasets */
import { el, $ } from '../store.js';
import { observeReveals } from '../app.js';

const GROUPS = [
  {
    title: 'Python',
    note: 'The language every course leans on.',
    links: [
      { t: 'The Python Tutorial', d: 'The official walkthrough of the language, from syntax to modules.', u: 'https://docs.python.org/3/tutorial/', s: 'docs.python.org' },
      { t: 'Built-in Functions', d: 'Every function available without importing anything.', u: 'https://docs.python.org/3/library/functions.html', s: 'docs.python.org' },
      { t: 'PEP 8 style guide', d: 'How Python code is conventionally formatted, and why.', u: 'https://peps.python.org/pep-0008/', s: 'peps.python.org' },
    ],
  },
  {
    title: 'SQL and databases',
    note: 'Where the tables actually live.',
    links: [
      { t: 'PostgreSQL tutorial', d: 'A solid, standards-first introduction to querying.', u: 'https://www.postgresql.org/docs/current/tutorial.html', s: 'postgresql.org' },
      { t: 'SQLite: SQL syntax', d: 'Compact reference for the database that needs no server.', u: 'https://www.sqlite.org/lang.html', s: 'sqlite.org' },
      { t: 'MySQL reference manual', d: 'Function and syntax reference for MySQL and MariaDB.', u: 'https://dev.mysql.com/doc/refman/8.4/en/', s: 'dev.mysql.com' },
    ],
  },
  {
    title: 'Data handling',
    note: 'The tools between raw files and clean tables.',
    links: [
      { t: 'pandas user guide', d: 'DataFrames, indexing, joins, missing data, the lot.', u: 'https://pandas.pydata.org/docs/user_guide/index.html', s: 'pandas.pydata.org' },
      { t: 'NumPy basics', d: 'Arrays and vectorised maths underneath pandas.', u: 'https://numpy.org/doc/stable/user/absolute_beginners.html', s: 'numpy.org' },
      { t: 'Apache Airflow concepts', d: 'How scheduled pipelines are modelled as DAGs.', u: 'https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/index.html', s: 'airflow.apache.org' },
    ],
  },
  {
    title: 'Machine learning',
    note: 'Models, metrics, and the honest way to measure them.',
    links: [
      { t: 'scikit-learn user guide', d: 'Algorithms, pipelines and model selection, with examples.', u: 'https://scikit-learn.org/stable/user_guide.html', s: 'scikit-learn.org' },
      { t: 'Model evaluation', d: 'Choosing a metric that matches the problem you have.', u: 'https://scikit-learn.org/stable/modules/model_evaluation.html', s: 'scikit-learn.org' },
      { t: 'Matplotlib quick start', d: 'Plotting results so other people can read them.', u: 'https://matplotlib.org/stable/users/explain/quick_start.html', s: 'matplotlib.org' },
    ],
  },
  {
    title: 'Data to practise on',
    note: 'Real, messy, public datasets.',
    links: [
      { t: 'NYC Open Data', d: 'City data with all the inconsistencies of the real world.', u: 'https://opendata.cityofnewyork.us/', s: 'cityofnewyork.us' },
      { t: 'UCI Machine Learning Repository', d: 'The classic benchmark datasets used in teaching.', u: 'https://archive.ics.uci.edu/', s: 'archive.ics.uci.edu' },
      { t: 'Our World in Data', d: 'Well-documented global datasets with sources attached.', u: 'https://ourworldindata.org/', s: 'ourworldindata.org' },
    ],
  },
];

const host = $('#res-groups');
const arrow = '<i class="fa-solid fa-arrow-up-right-from-square ic" aria-hidden="true"></i>';

GROUPS.forEach((g, i) => {
  host.append(el('section', { class: 'reveal', style: 'margin-bottom:44px' },
    el('div', { class: 'row-between', style: 'align-items:baseline' },
      el('div', { class: 'row', style: 'gap:12px;align-items:baseline' },
        el('span', { class: 'spec' }, el('span', { class: 'idx', text: String(i + 1).padStart(2, '0') })),
        el('h2', { style: 'font-size:20px', text: g.title }),
      ),
      el('span', { class: 'spec', text: g.note }),
    ),
    el('div', { class: 'mt-m', style: 'border-top:1px solid var(--line)' },
      ...g.links.map(l => el('a', { class: 'link-row', href: l.u, target: '_blank', rel: 'noopener noreferrer' },
        el('span', {},
          el('span', { class: 'ttl', text: l.t }),
          el('span', { class: 'small muted', style: 'display:block;margin-top:4px', text: l.d }),
        ),
        el('span', { class: 'row', style: 'gap:10px' },
          el('span', { class: 'src', text: l.s }),
          el('span', { class: 'go', html: arrow }),
        ),
      )),
    ),
  ));
});

observeReveals(host);
