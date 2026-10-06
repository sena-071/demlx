/* Reference documentation and datasets linked from the lessons. */

export interface ResourceLink {
  title: string;
  note: string;
  url: string;
  source: string;
}

export interface ResourceGroup {
  title: string;
  note: string;
  links: ResourceLink[];
}

export const RESOURCE_GROUPS: ResourceGroup[] = [
  {
    title: 'Python',
    note: 'The language every course leans on.',
    links: [
      { title: 'The Python Tutorial', note: 'The official walkthrough of the language, from syntax to modules.', url: 'https://docs.python.org/3/tutorial/', source: 'docs.python.org' },
      { title: 'Built-in Functions', note: 'Every function available without importing anything.', url: 'https://docs.python.org/3/library/functions.html', source: 'docs.python.org' },
      { title: 'PEP 8 style guide', note: 'How Python code is conventionally formatted, and why.', url: 'https://peps.python.org/pep-0008/', source: 'peps.python.org' },
    ],
  },
  {
    title: 'SQL and databases',
    note: 'Where the tables actually live.',
    links: [
      { title: 'PostgreSQL tutorial', note: 'A solid, standards-first introduction to querying.', url: 'https://www.postgresql.org/docs/current/tutorial.html', source: 'postgresql.org' },
      { title: 'SQLite: SQL syntax', note: 'Compact reference for the database that needs no server.', url: 'https://www.sqlite.org/lang.html', source: 'sqlite.org' },
      { title: 'MySQL reference manual', note: 'Function and syntax reference for MySQL and MariaDB.', url: 'https://dev.mysql.com/doc/refman/8.4/en/', source: 'dev.mysql.com' },
    ],
  },
  {
    title: 'Data handling',
    note: 'The tools between raw files and clean tables.',
    links: [
      { title: 'pandas user guide', note: 'DataFrames, indexing, joins, missing data, the lot.', url: 'https://pandas.pydata.org/docs/user_guide/index.html', source: 'pandas.pydata.org' },
      { title: 'NumPy basics', note: 'Arrays and vectorised maths underneath pandas.', url: 'https://numpy.org/doc/stable/user/absolute_beginners.html', source: 'numpy.org' },
      { title: 'Apache Airflow concepts', note: 'How scheduled pipelines are modelled as DAGs.', url: 'https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/index.html', source: 'airflow.apache.org' },
    ],
  },
  {
    title: 'Machine learning',
    note: 'Models, metrics, and the honest way to measure them.',
    links: [
      { title: 'scikit-learn user guide', note: 'Algorithms, pipelines and model selection, with examples.', url: 'https://scikit-learn.org/stable/user_guide.html', source: 'scikit-learn.org' },
      { title: 'Model evaluation', note: 'Choosing a metric that matches the problem you have.', url: 'https://scikit-learn.org/stable/modules/model_evaluation.html', source: 'scikit-learn.org' },
      { title: 'Matplotlib quick start', note: 'Plotting results so other people can read them.', url: 'https://matplotlib.org/stable/users/explain/quick_start.html', source: 'matplotlib.org' },
    ],
  },
  {
    title: 'Data to practise on',
    note: 'Real, messy, public datasets.',
    links: [
      { title: 'NYC Open Data', note: 'City data with all the inconsistencies of the real world.', url: 'https://opendata.cityofnewyork.us/', source: 'cityofnewyork.us' },
      { title: 'UCI Machine Learning Repository', note: 'The classic benchmark datasets used in teaching.', url: 'https://archive.ics.uci.edu/', source: 'archive.ics.uci.edu' },
      { title: 'Our World in Data', note: 'Well-documented global datasets with sources attached.', url: 'https://ourworldindata.org/', source: 'ourworldindata.org' },
    ],
  },
];;
