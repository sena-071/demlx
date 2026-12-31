"""Databases and Data Modeling, module 2: modelling a domain and normalising it."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, lesson, quiz

M = ('db-m2', 'Modelling a Domain')

COOP = '''
CREATE TABLE cooperative (
    coop_id   INTEGER PRIMARY KEY,
    name      TEXT NOT NULL UNIQUE,
    wilaya    TEXT NOT NULL
) STRICT;
CREATE TABLE farmer (
    farmer_id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    coop_id   INTEGER NOT NULL REFERENCES cooperative (coop_id)
) STRICT;
CREATE TABLE crop (
    crop_id   INTEGER PRIMARY KEY,
    name      TEXT NOT NULL UNIQUE
) STRICT;
CREATE TABLE plot (
    plot_id   INTEGER PRIMARY KEY,
    farmer_id INTEGER NOT NULL REFERENCES farmer (farmer_id),
    area_ha   REAL NOT NULL CHECK (area_ha > 0)
) STRICT;
CREATE TABLE planting (
    plot_id   INTEGER NOT NULL REFERENCES plot (plot_id),
    crop_id   INTEGER NOT NULL REFERENCES crop (crop_id),
    season    TEXT NOT NULL,
    harvest_kg INTEGER CHECK (harvest_kg >= 0),
    PRIMARY KEY (plot_id, crop_id, season)
) STRICT;
INSERT INTO cooperative VALUES (1, 'Union de Rosso', 'Trarza'), (2, 'Coopérative de Kaédi', 'Gorgol');
INSERT INTO farmer VALUES (1, 'Mamadou Sy', 1), (2, 'Aminata Diop', 1), (3, 'Oumar Kane', 2);
INSERT INTO crop VALUES (1, 'rice'), (2, 'sorghum'), (3, 'onion');
INSERT INTO plot VALUES (10, 1, 2.0), (11, 1, 0.5), (12, 2, 1.5), (13, 3, 3.0);
INSERT INTO planting VALUES
    (10, 1, '2025-wet', 9800), (11, 3, '2025-dry', 6100), (12, 1, '2025-wet', 6900),
    (13, 2, '2025-wet', 2700), (13, 1, '2025-dry', 12600), (10, 1, '2026-wet', NULL);
'''

DBS = {'coop': COOP}

L3 = lesson(
    'db-l3', 'Entities, Relationships and Keys', 'db-m2',
    objectives=[
        'Turn a description of a business into entities, attributes and relationships',
        'Implement one-to-many, one-to-one and many-to-many relationships with foreign keys and junction tables',
        'Read and draw a simple entity-relationship diagram, including cardinality',
        'Query a modelled schema with joins that follow its relationships',
    ],
    prerequisites=['Lessons 1 and 2 of this course'],
    references=[
        ('sqlite-fk', 'Foreign key constraints and composite keys'),
        ('ddia', 'Chapter 2: data models and query languages'),
        ('pg-constraints', 'Foreign keys'),
    ],
    blocks=[
        P('''Before anyone writes CREATE TABLE, someone has to decide which tables there should be. That decision, data
           modelling, shapes everything that follows: which questions are easy to answer, which rules the database can
           enforce, and how painful changes will be in two years. A good model mirrors the real things a business deals
           with and the real relationships between them. A poor one, often a single wide table copied from a spreadsheet,
           works for a month and then fights every new requirement.'''),
        P('''This module models the records of agricultural cooperatives along the Senegal River valley, where rice, sorghum
           and onions are grown in irrigated plots during the wet and dry seasons. The domain is small enough to model
           completely and rich enough to show every kind of relationship. The names and figures are invented for teaching,
           not drawn from any real cooperative.'''),
        H('From a description to entities'),
        P('''Start from how people describe the business, and listen for nouns and verbs. A typical description: cooperatives
           in several wilayas have member farmers; each farmer belongs to one cooperative and farms one or more plots of a
           known area; in each season, a plot is planted with one or more crops, and the harvest of each crop on each plot
           is recorded. The nouns that have their own identity and attributes become entities: cooperative, farmer, plot,
           crop. The facts that connect them become relationships: belongs to, farms, is planted with. Attributes are the
           properties of each entity: a cooperative's name and wilaya, a plot's area.'''),
        TABLE(['Entity', 'Attributes', 'Identified by'], [
            ['cooperative', 'name, wilaya', 'coop_id (name is also unique)'],
            ['farmer', 'full name', 'farmer_id'],
            ['plot', 'area in hectares', 'plot_id'],
            ['crop', 'name', 'crop_id (name is also unique)'],
            ['planting', 'harvest in kilograms', 'the plot, the crop and the season together'],
        ]),
        P('''Planting deserves attention. It started as a verb, a plot is planted with a crop in a season, but it has an
           attribute of its own, the harvest, which belongs neither to the plot nor to the crop but to their combination in
           a season. Relationships that carry data become tables in their own right. Spotting them is one of the main
           skills of modelling.'''),
        H('Cardinality'),
        P('''Cardinality says how many of one entity can relate to how many of another. One-to-many is the most common: one
           cooperative has many farmers, and each farmer belongs to one cooperative. One-to-one is rare: each farmer has at
           most one membership card, for example. Many-to-many is frequent and easily missed: a plot grows many crops over
           the seasons, and each crop grows on many plots. Each kind is implemented differently.'''),
        TABLE(['Relationship', 'Example', 'Implementation'], [
            ['one-to-many', 'cooperative to farmers', 'a foreign key on the many side: farmer.coop_id'],
            ['one-to-one', 'farmer to membership card', 'a foreign key that is also UNIQUE, or shared primary key'],
            ['many-to-many', 'plots and crops', 'a junction table with two foreign keys: planting'],
            ['optional', 'a plot not yet assigned', 'a nullable foreign key'],
        ]),
        P('''Entity-relationship diagrams draw this structure: a box per entity listing its attributes, and lines between
           boxes whose ends show the cardinality. In the common crow's-foot notation, a forked end means many, a bar means
           one, and a circle means zero is allowed. The diagram for this domain reads: one cooperative to many farmers, one
           farmer to many plots, and plots to crops many-to-many through planting. Diagrams are worth drawing before any
           SQL, on paper or in a tool, because they are quick to change and easy to discuss with the people who know the
           business.'''),
        H('Implementing the model'),
        P('''Each entity becomes a table with a surrogate primary key. Each one-to-many relationship becomes a foreign key
           column on the many side. The many-to-many relationship becomes the junction table planting, whose primary key is
           the combination of its foreign keys and the season, which also enforces a business rule: a crop is recorded at
           most once per plot per season. The database for this lesson is already created with that design; its first
           rows are shown below.'''),
        CODE('sql', '''
            SELECT f.full_name, c.name AS cooperative, c.wilaya
            FROM farmer AS f
            JOIN cooperative AS c ON c.coop_id = f.coop_id
            ORDER BY f.farmer_id;
            ''', result='''
            full_name | cooperative | wilaya
            Mamadou Sy | Union de Rosso | Trarza
            Aminata Diop | Union de Rosso | Trarza
            Oumar Kane | Coopérative de Kaédi | Gorgol
            ''', run=True, db='coop'),
        P('''The join follows the one-to-many relationship from farmer to cooperative. Each farmer row carries only the
           cooperative's identifier; the name and wilaya live once, in the cooperative table, and are joined in when needed.
           If the Union de Rosso changes its name, one row changes, and every query sees the new name.'''),
        H('Querying across a many-to-many relationship'),
        P('''Questions that cross the junction table join three or more tables: plots to plantings to crops, then plots to
           farmers. Writing the joins in the order of the relationships, each ON clause matching a foreign key to the key it
           references, keeps long queries readable.'''),
        CODE('sql', '''
            SELECT f.full_name, p.plot_id, p.area_ha, cr.name AS crop, pl.season, pl.harvest_kg,
                   round(pl.harvest_kg / p.area_ha) AS kg_per_ha
            FROM planting AS pl
            JOIN plot AS p ON p.plot_id = pl.plot_id
            JOIN crop AS cr ON cr.crop_id = pl.crop_id
            JOIN farmer AS f ON f.farmer_id = p.farmer_id
            WHERE pl.harvest_kg IS NOT NULL
            ORDER BY pl.season, p.plot_id;
            ''', result='''
            full_name | plot_id | area_ha | crop | season | harvest_kg | kg_per_ha
            Mamadou Sy | 11 | 0.5 | onion | 2025-dry | 6100 | 12200.0
            Oumar Kane | 13 | 3.0 | rice | 2025-dry | 12600 | 4200.0
            Mamadou Sy | 10 | 2.0 | rice | 2025-wet | 9800 | 4900.0
            Aminata Diop | 12 | 1.5 | rice | 2025-wet | 6900 | 4600.0
            Oumar Kane | 13 | 3.0 | sorghum | 2025-wet | 2700 | 900.0
            ''', run=True, db='coop'),
        P('''Plot 13 appears twice, with sorghum in the wet season and rice in the dry season, which the many-to-many design
           handles naturally. The 2026 wet-season planting on plot 10 is excluded because its harvest is NULL: it has been
           planted but not yet harvested. NULL here means unknown so far, not zero, and treating it as zero would make
           yields look terrible. Yield per hectare is computed in the query rather than stored, because it can always be
           derived from harvest and area; storing it would create a value that could disagree with its sources.'''),
        H('Aggregating along relationships'),
        CODE('sql', '''
            SELECT c.name AS cooperative, count(DISTINCT f.farmer_id) AS farmers,
                   sum(pl.harvest_kg) AS rice_kg
            FROM cooperative AS c
            JOIN farmer AS f ON f.coop_id = c.coop_id
            JOIN plot AS p ON p.farmer_id = f.farmer_id
            JOIN planting AS pl ON pl.plot_id = p.plot_id
            JOIN crop AS cr ON cr.crop_id = pl.crop_id AND cr.name = 'rice'
            GROUP BY c.coop_id
            ORDER BY rice_kg DESC;
            ''', result='''
            cooperative | farmers | rice_kg
            Union de Rosso | 2 | 16700
            Coopérative de Kaédi | 1 | 12600
            ''', run=True, db='coop'),
        P('''count(DISTINCT f.farmer_id) matters: after joining to plots and plantings, a farmer appears once per planting,
           and a plain count would count plantings instead of farmers. This fan-out effect, where joining along a
           one-to-many relationship multiplies rows, is the most common source of inflated totals in SQL. Before summing
           across several joins, ask what one row of the joined result represents.'''),
        WARN('''Joining two independent one-to-many relationships of the same parent, for example a farmer's plots and the
           same farmer's loans, multiplies their rows together: three plots and two loans give six rows, and sums over
           either become wrong. Aggregate each relationship separately in a subquery or CTE, then join the results.'''),
        H('One-to-one and optional relationships'),
        P('''A one-to-one relationship is implemented with a foreign key that is also unique, so that each farmer can appear
           at most once. It is used to split rarely needed or sensitive attributes, such as identity documents, into a
           separate table with stricter access. An optional relationship uses a nullable foreign key: a plot whose farmer
           has left the cooperative might be unassigned until it is reallocated. A LEFT JOIN then keeps the rows without a
           match, so that unassigned plots still appear in reports.'''),
        CODE('sql', '''
            CREATE TABLE membership_card (
                card_no   TEXT PRIMARY KEY,
                farmer_id INTEGER NOT NULL UNIQUE REFERENCES farmer (farmer_id),
                issued_on TEXT NOT NULL
            ) STRICT;
            INSERT INTO membership_card VALUES ('RS-0001', 1, '2024-11-02'), ('KD-0031', 3, '2025-01-15');
            INSERT INTO membership_card VALUES ('RS-0002', 1, '2025-06-01');
            SELECT f.full_name, m.card_no
            FROM farmer AS f LEFT JOIN membership_card AS m ON m.farmer_id = f.farmer_id
            ORDER BY f.farmer_id;
            ''', result='''
            IntegrityError: UNIQUE constraint failed: membership_card.farmer_id
            full_name | card_no
            Mamadou Sy | RS-0001
            Aminata Diop | NULL
            Oumar Kane | KD-0031
            ''', run=True, db='coop'),
        P('''The UNIQUE constraint on farmer_id makes the relationship one-to-one: a second card for Mamadou Sy is refused.
           The LEFT JOIN lists Aminata Diop with NULL, revealing a member without a card; an inner join would have dropped
           her silently, a common way for reports to lose people. Choosing between JOIN and LEFT JOIN is a question about
           the relationship's optionality, and the model answers it. When a report's totals seem too low, an inner join
           across an optional relationship is one of the first things to check, before any data is blamed.'''),
        H('Relationships within one table'),
        P('''An entity can relate to other rows of its own table. Extension agents who advise farmers report to supervising
           agents, who are agents too; a district belongs to a wilaya, and in a general model both are administrative
           areas. Such self-referencing relationships use a foreign key that points to the same table's primary key, and
           queries join the table to itself under two aliases. The top of the hierarchy has a NULL reference, so a LEFT
           JOIN keeps it.'''),
        CODE('sql', '''
            CREATE TABLE extension_agent (
                agent_id      INTEGER PRIMARY KEY,
                name          TEXT NOT NULL,
                supervisor_id INTEGER REFERENCES extension_agent (agent_id)
            ) STRICT;
            INSERT INTO extension_agent VALUES (1, 'Fatou Ndiaye', NULL), (2, 'Ely Cheikh', 1), (3, 'Binta Sow', 1),
                (4, 'Yacoub Ba', 2);
            SELECT a.name AS agent, s.name AS supervisor
            FROM extension_agent AS a
            LEFT JOIN extension_agent AS s ON s.agent_id = a.supervisor_id
            ORDER BY a.agent_id;
            ''', result='''
            agent | supervisor
            Fatou Ndiaye | NULL
            Ely Cheikh | Fatou Ndiaye
            Binta Sow | Fatou Ndiaye
            Yacoub Ba | Ely Cheikh
            ''', run=True, db='coop'),
        P('''Each agent row is matched with its supervisor's row. One self-join answers one level of the hierarchy; finding
           everyone under Fatou Ndiaye, however many levels down, needs a recursive query, which module 3 covers with
           recursive common table expressions. The same pattern models product categories, account hierarchies and
           organisation charts of any depth.'''),
        H('Modelling choices that recur'),
        LIST(
            '''Lookup tables versus CHECK lists. A short, stable list of values, such as two account kinds, fits a CHECK
               constraint. A list that grows or has attributes of its own, such as crops with a typical growing season,
               belongs in its own table referenced by a foreign key.''',
            '''Time. Facts that change over time need dates: a farmer who moves to another cooperative should not rewrite
               last year's harvest totals. Record memberships with start and end dates when history matters.''',
            '''Derived values. Do not store what can be computed reliably, such as yield per hectare; compute it in
               queries or views. Store derived values only for measured performance reasons, and keep them in step.''',
            '''Names and identifiers. Use singular table names and name foreign keys after the key they reference,
               farmer_id in every table, so that joins read naturally and USING (farmer_id) works.''',
        ),
        H('Common mistakes'),
        LIST(
            'Modelling a many-to-many relationship as a comma-separated list in one column.',
            'Storing a relationship\'s data, such as a harvest, on one of the entities instead of in a junction table.',
            'Summing across several one-to-many joins and counting rows several times.',
            'Using an inner join where the relationship is optional, silently dropping rows.',
            'Storing derived values that can drift out of step with their sources.',
        ),
        EX('ex1', 'Design a junction table',
           'Model a many-to-many relationship with its own data.',
           '''Farmers attend training sessions, and the cooperative records each farmer's attendance and a score out of 20.
              In the coop database, create a STRICT table session (session_id INTEGER PRIMARY KEY, topic TEXT NOT NULL) and
              a junction table attendance with farmer_id and session_id as foreign keys, a score between 0 and 20, and a
              primary key that prevents recording the same farmer twice for one session. Insert sessions (1, 'drip
              irrigation') and (2, 'seed storage'), attendance (1, 1, 17), (2, 1, 14), (1, 2, 19), then list each topic
              with its number of attendees and average score, ordered by topic.''',
           solution='''
            CREATE TABLE session (session_id INTEGER PRIMARY KEY, topic TEXT NOT NULL) STRICT;
            CREATE TABLE attendance (
                farmer_id  INTEGER NOT NULL REFERENCES farmer (farmer_id),
                session_id INTEGER NOT NULL REFERENCES session (session_id),
                score      INTEGER NOT NULL CHECK (score BETWEEN 0 AND 20),
                PRIMARY KEY (farmer_id, session_id)
            ) STRICT;
            INSERT INTO session VALUES (1, 'drip irrigation'), (2, 'seed storage');
            INSERT INTO attendance VALUES (1, 1, 17), (2, 1, 14), (1, 2, 19);
            SELECT s.topic, count(*) AS attendees, avg(a.score) AS avg_score
            FROM session AS s JOIN attendance AS a ON a.session_id = s.session_id
            GROUP BY s.session_id
            ORDER BY s.topic;
            ''',
           expected='''
            topic | attendees | avg_score
            drip irrigation | 2 | 15.5
            seed storage | 1 | 19.0
            ''',
           hint='The junction table needs PRIMARY KEY (farmer_id, session_id).',
           hints=['The score belongs to the attendance, not to the farmer or the session.'],
           checks=['PRIMARY KEY (farmer_id, session_id)', 'REFERENCES farmer', 'REFERENCES session'],
           lang='sql', db='coop',
           starter='''
            CREATE TABLE session (session_id INTEGER PRIMARY KEY, topic TEXT NOT NULL) STRICT;
            ''',
           explanation='''The composite primary key enforces one attendance record per farmer per session, and the score
              lives in the junction table because it describes the combination.'''),
        EX('ex2', 'Avoid the fan-out',
           'Count correctly after joining along one-to-many relationships.',
           '''In the coop database, list each farmer with the number of plots they farm and the total area, ordered by
              farmer_id. A naive join through planting would count plantings; join only the tables you need.''',
           solution='''
            SELECT f.full_name, count(p.plot_id) AS plots, sum(p.area_ha) AS area_ha
            FROM farmer AS f
            JOIN plot AS p ON p.farmer_id = f.farmer_id
            GROUP BY f.farmer_id
            ORDER BY f.farmer_id;
            ''',
           expected='''
            full_name | plots | area_ha
            Mamadou Sy | 2 | 2.5
            Aminata Diop | 1 | 1.5
            Oumar Kane | 1 | 3.0
            ''',
           hint='Plots and areas live in the plot table; planting is not needed for this question.',
           hints=['Joining planting would repeat plot 10 for each season and inflate both the count and the area.'],
           checks=['JOIN plot', 'GROUP BY f.farmer_id'],
           lang='sql', db='coop',
           starter='''
            SELECT f.full_name
            FROM farmer AS f;
            ''',
           explanation='''Plot 10 has two plantings and plot 13 two as well; joining planting would have counted three plots
              for Mamadou Sy and doubled Oumar Kane's area. Each row of farmer joined to plot represents exactly one
              plot.'''),
        SUMMARY(
            'Derive entities from the nouns of a business description and relationships from its verbs.',
            'One-to-many is a foreign key on the many side; one-to-one adds UNIQUE; many-to-many needs a junction table.',
            'Relationships that carry data, such as a harvest, become tables with composite keys.',
            'Joins follow relationships; beware fan-out when aggregating across one-to-many joins.',
            'Use LEFT JOIN for optional relationships, and compute derived values instead of storing them.',
        ),
    ])

L4 = lesson(
    'db-l4', 'Normalisation and When to Break It', 'db-m2',
    objectives=[
        'Recognise update, insert and delete anomalies in a poorly designed table',
        'Apply the first, second and third normal forms, explaining each in terms of functional dependencies',
        'Decompose a flat spreadsheet into normalised tables without losing information',
        'Explain when and why analytical systems denormalise deliberately, as in star schemas',
    ],
    prerequisites=['Lesson 3 of this course'],
    references=[
        ('ddia', 'Chapter 2: normalisation, denormalisation and joins'),
        ('kimball-techniques', 'Star schemas, fact and dimension tables'),
        ('sqlite-createtable', 'Constraints'),
    ],
    blocks=[
        P('''Most data arrives flat. A cooperative's records live in a spreadsheet with one row per harvest and every detail
           repeated on every row: the farmer's name, the cooperative, its wilaya, the plot's area, the crop. That layout is
           convenient for reading a single row and dangerous for keeping data correct, because the same fact is written in
           many places and can be changed in some of them but not others. Normalisation is the systematic process of
           organising tables so that each fact is stored exactly once. This lesson works through it on a realistic flat
           table, then explains why analytical databases sometimes reverse it on purpose.'''),
        H('A flat table and its anomalies'),
        CODE('sql', '''
            CREATE TABLE harvest_sheet (
                farmer TEXT, cooperative TEXT, wilaya TEXT, plot_id INTEGER, area_ha REAL,
                crops TEXT, season TEXT, harvest_kg INTEGER
            );
            INSERT INTO harvest_sheet VALUES
                ('Mamadou Sy', 'Union de Rosso', 'Trarza', 10, 2.0, 'rice', '2025-wet', 9800),
                ('Mamadou Sy', 'Union de Rosso', 'Trarza', 11, 0.5, 'onion', '2025-dry', 6100),
                ('Aminata Diop', 'Union de Rosso', 'Trarza', 12, 1.5, 'rice', '2025-wet', 6900),
                ('Oumar Kane', 'Coopérative de Kaédi', 'Gorgol', 13, 3.0, 'sorghum, rice', '2025', 15300);
            UPDATE harvest_sheet SET wilaya = 'Trarza ' WHERE farmer = 'Aminata Diop';
            SELECT cooperative, count(DISTINCT wilaya) AS wilaya_spellings FROM harvest_sheet GROUP BY cooperative;
            ''', result='''
            cooperative | wilaya_spellings
            Coopérative de Kaédi | 1
            Union de Rosso | 2
            ''', run=True, chain=True),
        P('''One careless edit, a trailing space typed into one row, and the Union de Rosso is now recorded in two different
           wilayas. This is an update anomaly: a fact stored in several rows must be changed in all of them, and nothing
           enforces that. The table suffers from two more. An insert anomaly: a new cooperative with no harvest yet cannot be
           recorded without inventing a harvest row. A delete anomaly: deleting Oumar Kane's only row also deletes the only
           record that the Coopérative de Kaédi exists. And Oumar Kane's row hides two crops in one cell and merges two
           seasons into one total, so his rice harvest cannot be retrieved at all.'''),
        H('Functional dependencies'),
        P('''Normal forms are defined through functional dependencies. A column B depends functionally on a column A, written
           A → B, if knowing A determines B: each value of A always comes with the same value of B. In the harvest data,
           cooperative → wilaya, because a cooperative is in one wilaya; plot_id → area_ha and plot_id → farmer; farmer →
           cooperative. The harvest depends on the plot, the crop and the season together. Redundancy appears whenever a
           table contains a dependency whose left side is not a key of the table: then the same right-hand value repeats
           for every row sharing the left-hand value, and the copies can disagree.'''),
        TABLE(['Dependency', 'Meaning', 'Where it belongs'], [
            ['cooperative → wilaya', 'each cooperative is in one wilaya', 'cooperative table'],
            ['farmer → cooperative', 'each farmer belongs to one cooperative', 'farmer table'],
            ['plot_id → farmer, area_ha', 'each plot has one farmer and one area', 'plot table'],
            ['(plot_id, crop, season) → harvest_kg', 'one harvest per crop per plot per season', 'planting table'],
        ]),
        H('First normal form'),
        P('''A table is in first normal form when every cell holds a single value and there are no repeating groups. The crops
           cell 'sorghum, rice' violates it: to find all rice harvests, a query must search inside text, and the harvest
           figure no longer belongs to either crop. The fix is one row per crop, with its own harvest, which requires going
           back to the source records for the split. Columns such as crop1, crop2 and crop3 are the same violation in
           disguise. Note that first normal form is about meaning, not storage: a JSON document stored in a cell and never
           queried inside may be acceptable, while a list of identifiers that joins depend on is not.'''),
        H('Second and third normal forms'),
        P('''Second normal form applies to tables with composite keys: every non-key column must depend on the whole key, not
           just part of it. If planting had a column area_ha, it would depend only on plot_id, part of the key (plot_id,
           crop_id, season), and would repeat for every crop and season on that plot. Third normal form adds that non-key
           columns must not depend on other non-key columns: in a farmer table holding wilaya, wilaya depends on the
           cooperative, not on the farmer, so it belongs in the cooperative table. A common summary of the first three normal
           forms is that every non-key attribute must depend on the key, the whole key and nothing but the key.'''),
        TABLE(['Normal form', 'Requirement', 'Violation in the sheet'], [
            ['1NF', 'single values, no repeating groups', "crops = 'sorghum, rice'"],
            ['2NF', 'no dependence on part of a composite key', 'area repeated per crop and season'],
            ['3NF', 'no dependence of non-key columns on each other', 'wilaya stored with every farmer'],
        ]),
        P('''Further normal forms exist, Boyce-Codd normal form and fourth and fifth normal forms, which deal with rarer
           situations such as overlapping candidate keys and independent multi-valued facts. In practice, a design in third
           normal form, built from a clear entity-relationship model like the previous lesson's, is normalised enough for
           transactional systems.'''),
        H('Decomposing the sheet'),
        P('''Normalising the sheet means creating one table per entity and per relationship that carries data, then moving each
           fact to the table whose key determines it. INSERT ... SELECT DISTINCT extracts each entity from the flat rows.
           The decomposition must be lossless: joining the new tables back together must reproduce the original
           information, which is the test that nothing was lost.'''),
        CODE('sql', '''
            UPDATE harvest_sheet SET wilaya = trim(wilaya);
            CREATE TABLE coop_n (coop_id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, wilaya TEXT NOT NULL) STRICT;
            CREATE TABLE farmer_n (farmer_id INTEGER PRIMARY KEY, full_name TEXT NOT NULL UNIQUE,
                                   coop_id INTEGER NOT NULL REFERENCES coop_n (coop_id)) STRICT;
            CREATE TABLE plot_n (plot_id INTEGER PRIMARY KEY, farmer_id INTEGER NOT NULL REFERENCES farmer_n (farmer_id),
                                 area_ha REAL NOT NULL) STRICT;

            INSERT INTO coop_n (name, wilaya) SELECT DISTINCT cooperative, wilaya FROM harvest_sheet ORDER BY cooperative;
            INSERT INTO farmer_n (full_name, coop_id)
                SELECT DISTINCT h.farmer, c.coop_id FROM harvest_sheet AS h JOIN coop_n AS c ON c.name = h.cooperative
                ORDER BY h.farmer;
            INSERT INTO plot_n SELECT DISTINCT h.plot_id, f.farmer_id, h.area_ha
                FROM harvest_sheet AS h JOIN farmer_n AS f ON f.full_name = h.farmer;

            SELECT * FROM coop_n;
            SELECT * FROM farmer_n;
            SELECT * FROM plot_n ORDER BY plot_id;
            ''', result='''
            coop_id | name | wilaya
            1 | Coopérative de Kaédi | Gorgol
            2 | Union de Rosso | Trarza

            farmer_id | full_name | coop_id
            1 | Aminata Diop | 2
            2 | Mamadou Sy | 2
            3 | Oumar Kane | 1

            plot_id | farmer_id | area_ha
            10 | 2 | 2.0
            11 | 2 | 0.5
            12 | 1 | 1.5
            13 | 3 | 3.0
            ''', run=True, chain=True),
        P('''The trailing space had to be cleaned first; otherwise DISTINCT would have produced the Union de Rosso twice, with
           two wilayas, and the UNIQUE constraint on the name would have refused the second. Normalising often surfaces such
           inconsistencies, which is part of its value. Each cooperative's wilaya is now stored once, each farmer's
           cooperative once and each plot's area once. Renaming a cooperative or correcting an area is a single-row update
           that every query sees. The harvests themselves would move into a planting table, after Oumar Kane's combined
           row has been split using the source records, which only the cooperative can provide.'''),
        CODE('sql', '''
            SELECT f.full_name AS farmer, c.name AS cooperative, c.wilaya, p.plot_id, p.area_ha
            FROM plot_n AS p
            JOIN farmer_n AS f ON f.farmer_id = p.farmer_id
            JOIN coop_n AS c ON c.coop_id = f.coop_id
            EXCEPT
            SELECT farmer, cooperative, wilaya, plot_id, area_ha FROM harvest_sheet;
            SELECT count(*) AS rebuilt_rows FROM plot_n;
            ''', result='''
            farmer | cooperative | wilaya | plot_id | area_ha

            rebuilt_rows
            4
            ''', run=True, chain=True),
        P('''EXCEPT returns the rows of the first query that are missing from the second. Its result is empty: joining the
           normalised tables reproduces exactly the farmer, cooperative, wilaya, plot and area combinations of the sheet,
           so the decomposition lost nothing. Checks like this one belong in every migration from a flat file to a
           normalised schema, run in both directions, since EXCEPT only finds rows missing from its second query.'''),
        H('Candidate keys and normal forms'),
        P('''A table can have more than one candidate key, a minimal set of columns that identifies each row: a cooperative is
           identified both by coop_id and by its unique name. One candidate is chosen as the primary key and the others get
           UNIQUE constraints. The normal forms treat all candidate keys alike, which is why stating every real-world
           uniqueness rule as a constraint matters for design as well as for data quality: a dependency on a unique column
           is a dependency on a key, and causes no redundancy.'''),
        H('Semi-structured data'),
        P('''Some data has no fixed shape: the raw payload of a mobile-money API call, the answers to a survey whose questions
           change every season, sensor metadata that varies by device. Forcing such data into columns produces dozens of
           mostly empty columns or constant schema changes. Modern relational databases, SQLite included, can store JSON
           text in a column and query inside it with JSON functions. A pragmatic rule: store the raw document as received,
           in a JSON column, for audit and reprocessing, and extract the fields that queries, joins and constraints depend
           on into proper columns. That keeps the flexibility of documents without giving up the guarantees of the
           relational model where they matter. Module 5 compares this with document databases.'''),
        H('A normalisation checklist'),
        LIST(
            'Can every fact be found in exactly one place? If a fact repeats, which column determines it?',
            'Does every cell hold one value that queries never need to split?',
            'Does every non-key column describe the whole key of its table, and nothing else?',
            'Is every real-world uniqueness rule declared as a primary key or UNIQUE constraint?',
            'Can the original data be rebuilt from the new tables with joins, and has that been checked?',
        ),
        H('When to denormalise'),
        P('''Normalisation optimises for correct writes: each fact stored once, changed once. Analytical workloads have
           different needs. They read huge numbers of rows, rarely update them, and join the same tables in every query.
           Data warehouses therefore often use a deliberately denormalised design, the star schema described by Ralph
           Kimball. A central fact table records measurable events, such as harvests, with numeric measures and foreign keys
           to dimension tables, such as date, crop, plot and cooperative. Dimensions are kept wide and flat: the plot
           dimension may repeat the farmer's name, the cooperative and the wilaya, which a normalised design would split
           into three tables.'''),
        TABLE(['', 'Transactional (OLTP) design', 'Analytical star schema'], [
            ['goal', 'correct, fast small writes', 'fast large reads and aggregations'],
            ['normal form', 'usually third normal form', 'denormalised dimensions around a fact table'],
            ['updates', 'frequent, row by row', 'batch loads, few updates'],
            ['redundancy', 'avoided', 'accepted in dimensions, controlled by the load process'],
            ['example', 'the cooperative\'s membership system', 'a regional harvest reporting warehouse'],
        ]),
        P('''Denormalising is safe in a warehouse because the redundant copies are not edited by hand: the load process
           rebuilds them from the normalised source systems, so they cannot drift. Denormalising a transactional database
           for speed, by contrast, reintroduces every anomaly this lesson described, and should be done only for a measured
           performance problem, with the redundancy kept in step by triggers or application code. Module 5 returns to
           analytical databases and the column stores built for star schemas.'''),
        H('Common mistakes'),
        LIST(
            'Importing a spreadsheet as one table and building an application on it.',
            'Storing lists in cells, or numbered columns such as crop1, crop2 and crop3.',
            'Storing attributes of one entity, such as a cooperative\'s wilaya, on another entity\'s rows.',
            'Normalising without checking that the decomposition is lossless.',
            'Denormalising a transactional database for speed before measuring a real performance problem.',
        ),
        EX('ex1', 'Find the dependency that breaks third normal form',
           'Detect a column that depends on a non-key column.',
           '''The starter creates a table branch_staff in which each staff member's branch city is stored with them. Write a
              query that finds branches recorded with more than one distinct city, returning branch and the number of
              cities, which proves the table has an anomaly.''',
           solution='''
            CREATE TABLE branch_staff (staff TEXT PRIMARY KEY, branch TEXT, branch_city TEXT);
            INSERT INTO branch_staff VALUES ('Mariem', 'B1', 'Nouakchott'), ('Ahmed', 'B1', 'Nouakchott'),
                ('Vatma', 'B2', 'Atar'), ('Sidi', 'B1', 'Nouadhibou');
            SELECT branch, count(DISTINCT branch_city) AS cities
            FROM branch_staff
            GROUP BY branch
            HAVING count(DISTINCT branch_city) > 1;
            ''',
           expected='''
            branch | cities
            B1 | 2
            ''',
           hint='Group by the column that should determine the city, then count distinct cities.',
           hints=['HAVING filters groups after aggregation.'],
           checks=['count(DISTINCT branch_city)', 'HAVING'],
           lang='sql',
           starter='''
            CREATE TABLE branch_staff (staff TEXT PRIMARY KEY, branch TEXT, branch_city TEXT);
            INSERT INTO branch_staff VALUES ('Mariem', 'B1', 'Nouakchott'), ('Ahmed', 'B1', 'Nouakchott'),
                ('Vatma', 'B2', 'Atar'), ('Sidi', 'B1', 'Nouadhibou');
            ''',
           explanation='''branch → branch_city should hold, but branch is not the key of this table, so the city repeats and
              one copy disagrees. Moving branch_city into a branch table keyed by branch removes the anomaly.'''),
        EX('ex2', 'Extract an entity with INSERT ... SELECT DISTINCT',
           'Normalise a repeated attribute into its own table.',
           '''Using the same branch_staff data, but with Sidi's city corrected to Nouakchott, create a STRICT table branch
              (branch TEXT PRIMARY KEY, city TEXT NOT NULL), fill it with INSERT ... SELECT DISTINCT from branch_staff, and
              select all branches ordered by branch.''',
           solution='''
            CREATE TABLE branch_staff (staff TEXT PRIMARY KEY, branch TEXT, branch_city TEXT);
            INSERT INTO branch_staff VALUES ('Mariem', 'B1', 'Nouakchott'), ('Ahmed', 'B1', 'Nouakchott'),
                ('Vatma', 'B2', 'Atar'), ('Sidi', 'B1', 'Nouakchott');
            CREATE TABLE branch (branch TEXT PRIMARY KEY, city TEXT NOT NULL) STRICT;
            INSERT INTO branch SELECT DISTINCT branch, branch_city FROM branch_staff;
            SELECT * FROM branch ORDER BY branch;
            ''',
           expected='''
            branch | city
            B1 | Nouakchott
            B2 | Atar
            ''',
           hint='SELECT DISTINCT branch, branch_city returns one row per branch once the data is consistent.',
           hints=['If the data were still inconsistent, the PRIMARY KEY on branch would refuse the duplicate.'],
           checks=['INSERT INTO branch SELECT DISTINCT'],
           lang='sql',
           starter='''
            CREATE TABLE branch_staff (staff TEXT PRIMARY KEY, branch TEXT, branch_city TEXT);
            INSERT INTO branch_staff VALUES ('Mariem', 'B1', 'Nouakchott'), ('Ahmed', 'B1', 'Nouakchott'),
                ('Vatma', 'B2', 'Atar'), ('Sidi', 'B1', 'Nouakchott');
            ''',
           explanation='''Each branch's city is now stored once. The primary key would have exposed the earlier
              inconsistency by refusing a second row for B1.'''),
        SUMMARY(
            'Flat tables store facts many times, causing update, insert and delete anomalies.',
            'A functional dependency A → B means A determines B; redundancy comes from dependencies on non-keys.',
            '1NF: single values; 2NF: no dependence on part of a key; 3NF: no dependence between non-key columns.',
            'Decompose with INSERT ... SELECT DISTINCT, clean inconsistencies first, and verify the result is lossless.',
            'Warehouses denormalise deliberately into star schemas, rebuilt by loads; transactional systems stay normalised.',
        ),
    ])

LESSONS = [L3, L4]

QUIZ = quiz('db-m2-quiz', 'Module 2 quiz: Modelling a domain', 'db-m2', difficulty='Intermediate', minutes=10, questions=[
    Q('mcq', 'How is a many-to-many relationship between plots and crops implemented?',
      ['A comma-separated crop list on each plot', 'A junction table with foreign keys to both', 'A foreign key on the crop table', 'Two foreign keys on the plot table'], 1,
      '''The junction table can also hold data about the combination, such as the harvest.''',
      ('sqlite-fk', 'Composite foreign keys')),
    Q('scenario', 'A harvest belongs to a plot, a crop and a season together. Where should harvest_kg be stored?',
      ['On the plot table', 'On the crop table', 'In a planting table keyed by plot, crop and season', 'In a separate database'], 2,
      '''An attribute of a relationship belongs in the table that represents the relationship.''',
      ('ddia', 'Many-to-many relationships')),
    Q('mcq', 'What makes a one-to-one relationship between farmer and membership card enforceable?',
      ['A NOT NULL foreign key', 'A foreign key with a UNIQUE constraint', 'A CHECK constraint', 'An index on the card number'], 1,
      '''UNIQUE on the foreign key prevents a farmer from having two cards.''',
      ('pg-constraints', 'Unique constraints')),
    Q('find-the-bug', 'This query should count farmers per cooperative, but the numbers are too high. Why?',
      ['GROUP BY is missing', 'Joining plots and plantings repeats each farmer once per planting; count DISTINCT farmer_id', 'The ORDER BY is wrong', 'Cooperatives cannot be joined to farmers'], 1,
      '''Joining along one-to-many relationships fans out rows; count distinct identifiers.''',
      ('ddia', 'Joins'),
      code='''
        SELECT c.name, count(f.farmer_id) AS farmers
        FROM cooperative c JOIN farmer f ON f.coop_id = c.coop_id
        JOIN plot p ON p.farmer_id = f.farmer_id
        JOIN planting pl ON pl.plot_id = p.plot_id
        GROUP BY c.coop_id;
        ''', lang='sql'),
    Q('true-false', 'True or false: an inner join between farmers and membership cards lists farmers who have no card.',
      ['True', 'False'], 1,
      '''Only a LEFT JOIN keeps farmers without a matching card, with NULL in the card columns.''',
      ('sqlite-fk', 'Foreign keys and joins')),
    Q('mcq', 'Which anomaly occurs when deleting a farmer\'s only harvest row also removes the only record of their cooperative?',
      ['Update anomaly', 'Insert anomaly', 'Delete anomaly', 'Fan-out'], 2,
      '''Facts about different entities stored in one row disappear together.''',
      ('ddia', 'Normalisation')),
    Q('mcq', "A table has columns crop1, crop2 and crop3. Which normal form does it violate?",
      ['First normal form', 'Second normal form', 'Third normal form', 'None'], 0,
      '''Numbered columns are a repeating group, the same violation as a list in one cell.''',
      ('ddia', 'Normalisation')),
    Q('scenario', 'A farmer table stores each farmer\'s cooperative and the cooperative\'s wilaya. What is the issue?',
      ['It breaks first normal form', 'wilaya depends on the cooperative, a non-key column, so the table breaks third normal form', 'farmer_id should be text', 'There is no issue'], 1,
      '''Move wilaya to the cooperative table, where it depends on the key.''',
      ('ddia', 'Normalisation')),
    Q('mcq', 'Why do data warehouses often use denormalised star schemas?',
      ['They never need correct data', 'Analytical queries read many rows and benefit from fewer joins; loads rebuild the redundant copies', 'SQL cannot join many tables', 'Star schemas use less storage'], 1,
      '''Redundancy is safe when the load process, not manual edits, maintains it.''',
      ('kimball-techniques', 'Star schemas')),
    Q('multiple-answer', '''Which are good practices when normalising a spreadsheet? (1) Clean inconsistent spellings first
       (2) Extract entities with INSERT ... SELECT DISTINCT (3) Check that joining the new tables reproduces the original
       data (4) Store yield per hectare as a column to save computation''',
      ['1, 2 and 3', '1 and 4', '2 and 4', 'All four'], 0,
      '''Derived values such as yield can be computed and should not be stored without a measured reason.''',
      ('kimball-techniques', 'Fact tables')),
])
