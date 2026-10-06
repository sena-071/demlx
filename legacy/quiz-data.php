<?php
/**
 * DELMX — quiz content data layer.
 *
 * Every quiz here corresponds 1:1 to a 'quiz' item inside a course's
 * curriculum in course-data.php (Module Quiz / Final Quiz) — this is
 * intentional: quizzes.php and lesson.php both read from this single
 * source, so a course's module quiz and its catalog entry can never
 * drift out of sync with each other.
 *
 * Matches the quiz_questions / quiz_choices schema designed earlier:
 * each question has an ordered list of choices, with exactly one
 * marked correct via its index — ready to move into those tables
 * once the database is connected.
 */

function getQuizContent(string $quizId): ?array {
    // TODO (DB): SELECT * FROM quiz_questions WHERE quiz_id = :id ORDER BY ordre,
    //            then SELECT * FROM quiz_choices WHERE question_id = :qid ORDER BY ordre.
    $quizzes = [
        // ── Python Foundations ──────────────────────────────────────
        'q1' => [
            'title' => 'Module Quiz: Control Flow',
            'course_id' => 'python-foundations',
            'questions' => [
                [
                    'q' => 'Which keyword starts a conditional block in Python?',
                    'choices' => ['when', 'if', 'check', 'cond'],
                    'correct' => 1, 'difficulty' => 'Beginner',
                    'explanation' => 'if is Python\'s conditional keyword. There is no when, check, or cond keyword in Python.',
                ],
                [
                    'q' => 'What does this print?\nfor i in range(3):\n    print(i)',
                    'choices' => ['1 2 3', '0 1 2', '0 1 2 3', '1 2'],
                    'correct' => 1, 'difficulty' => 'Beginner',
                    'explanation' => 'range(3) generates 0, 1, 2 — it starts at 0 by default and stops one short of the number given, so it never actually reaches 3.',
                ],
                [
                    'q' => 'Which loop keeps running as long as a condition stays True?',
                    'choices' => ['for', 'while', 'loop', 'repeat'],
                    'correct' => 1, 'difficulty' => 'Beginner',
                    'explanation' => 'while re-checks its condition before every iteration and keeps running as long as it evaluates to True. for is built for iterating over a known sequence instead.',
                ],
                [
                    'q' => 'What is a "nested loop"?',
                    'choices' => ['A loop with no body', 'A loop that never ends', 'A loop placed inside the body of another loop', 'A loop that only runs once'],
                    'correct' => 2, 'difficulty' => 'Beginner',
                    'explanation' => 'A nested loop is simply one loop written inside another — the inner loop runs to completion for every single iteration of the outer loop.',
                ],
                [
                    'q' => 'Which keyword lets you check an additional condition after an if that was False?',
                    'choices' => ['elif', 'else if', 'elseif', 'or if'],
                    'correct' => 0, 'difficulty' => 'Beginner',
                    'explanation' => 'Python uses elif — a contraction of "else if" — as its own single keyword. "else if" and "elseif" (as separate/combined words) are not valid Python syntax.',
                ],
                [
                    'q' => 'What is wrong with this loop?\ncount = 0\nwhile count < 5:\n    print(count)',
                    'choices' => ['Nothing — it works correctly', 'count is never updated inside the loop, so it runs forever', 'while can\'t be used with numbers', 'print() can\'t be used inside a while loop'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'Since count is never incremented inside the loop body, the condition count < 5 stays True forever — a classic infinite loop caused by forgetting to update the variable the condition depends on.',
                ],
                [
                    'q' => 'What values does range(1, 4) produce?',
                    'choices' => ['1, 2, 3, 4', '1, 2, 3', '0, 1, 2, 3', '2, 3, 4'],
                    'correct' => 1, 'difficulty' => 'Intermediate',
                    'explanation' => 'range(1, 4) starts at the first argument (1) and stops one short of the second argument (4) — producing 1, 2, 3.',
                ],
                [
                    'q' => 'How many total times does "print(i, j)" run in this nested loop?\nfor i in range(2):\n    for j in range(3):\n        print(i, j)',
                    'choices' => ['2 times', '3 times', '5 times', '6 times'],
                    'correct' => 3, 'difficulty' => 'Advanced',
                    'explanation' => 'The outer loop runs 2 times, and for each of those, the inner loop runs 3 times — 2 × 3 = 6 total executions of the inner print statement.',
                ],
                [
                    'q' => 'When should you generally reach for a for loop instead of a while loop?',
                    'choices' => ['Never — while can always be used instead', 'When you\'re iterating over a known sequence or a fixed number of times', 'Only when working with strings', 'for loops are always slower, so avoid them'],
                    'correct' => 1, 'difficulty' => 'Intermediate',
                    'explanation' => 'for is the natural choice when you\'re iterating over something with a known length (a list, a range, a file\'s lines). while fits better when you don\'t know in advance how many iterations you\'ll need — you\'re waiting for a condition to change.',
                ],
                [
                    'q' => 'A loop meant to process indexes 0 through 9 was written as "for i in range(10):" but a teammate wrote "for i in range(1, 10):" instead. What\'s the bug?',
                    'choices' => ['There is no bug — both are identical', 'The second version skips index 0 entirely', 'The second version includes index 10, which is out of range', 'range() can\'t take two arguments'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'range(1, 10) starts at 1, not 0 — so it silently skips the first item entirely. This is a common off-by-one mistake when the starting index isn\'t what you intended.',
                ],
            ],
        ],
        'q2' => [
            'title' => 'Final Quiz: Functions, Data Structures & Files',
            'course_id' => 'python-foundations',
            'questions' => [
                [
                    'q' => 'What does a function\'s return statement do?',
                    'choices' => ['Prints a value to the screen', 'Sends a value back to whoever called the function', 'Stops the whole program', 'Deletes the function'],
                    'correct' => 1, 'difficulty' => 'Beginner',
                    'explanation' => 'return hands a value back to the code that called the function, so it can be stored, printed, or used in further calculations. It\'s often confused with print(), which only displays a value and doesn\'t give the caller access to it.',
                ],
                [
                    'q' => 'Which data structure holds items in order and allows duplicate values?',
                    'choices' => ['set', 'dict', 'list', 'a variable'],
                    'correct' => 2, 'difficulty' => 'Beginner',
                    'explanation' => 'A list keeps items in the order you added them and allows the same value to appear more than once — unlike a set, which automatically removes duplicates.',
                ],
                [
                    'q' => 'Which data structure stores unique key-value pairs?',
                    'choices' => ['list', 'dictionary', 'set', 'tuple'],
                    'correct' => 1, 'difficulty' => 'Beginner',
                    'explanation' => 'A dictionary maps each key to a value — student_scores["Ali"] = 88 — and every key must be unique, even though values can repeat.',
                ],
                [
                    'q' => 'What makes a tuple different from a list?',
                    'choices' => ['Tuples can\'t hold numbers', 'Tuples are unordered', 'Tuples are immutable — they can\'t be changed after creation', 'Tuples can only hold one item'],
                    'correct' => 2, 'difficulty' => 'Intermediate',
                    'explanation' => 'Tuples and lists are both ordered, but a tuple can\'t be modified once created — no adding, removing, or changing items. This makes tuples a good fit for values that should never accidentally change.',
                ],
                [
                    'q' => 'Which is commonly used to load a CSV file\'s rows as dictionaries in plain Python?',
                    'choices' => ['json.load()', 'csv.DictReader()', 'open.csv()', 'read_csv()'],
                    'correct' => 1, 'difficulty' => 'Intermediate',
                    'explanation' => 'csv.DictReader() reads each row as a dictionary keyed by column name, which is usually more convenient than working with plain index positions.',
                ],
                [
                    'q' => 'What does this function return when called as greet("Sam")?\ndef greet(name, greeting="Hello"):\n    return f"{greeting}, {name}!"',
                    'choices' => ['An error, because greeting wasn\'t provided', '"Hello, Sam!" — greeting falls back to its default value', '"Sam, Hello!"', 'Nothing — the function doesn\'t print anything'],
                    'correct' => 1, 'difficulty' => 'Intermediate',
                    'explanation' => 'greeting="Hello" is a default parameter value — when the caller doesn\'t supply that argument, Python uses the default instead of raising an error.',
                ],
                [
                    'q' => 'What happens when this code runs?\ndef set_score():\n    score = 100\nset_score()\nprint(score)',
                    'choices' => ['It prints 100', 'It raises a NameError — score only exists inside the function, not outside it', 'It prints 0', 'It prints None'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'score is a local variable — it\'s created inside set_score() and destroyed as soon as the function finishes. Trying to access it outside the function raises a NameError, since it was never defined in the outer scope.',
                ],
                [
                    'q' => 'You need to store product names with no duplicates, and you don\'t care about their order. Which data structure fits best?',
                    'choices' => ['list', 'tuple', 'set', 'dictionary'],
                    'correct' => 2, 'difficulty' => 'Intermediate',
                    'explanation' => 'A set automatically enforces uniqueness and doesn\'t preserve insertion order — exactly matching "no duplicates, order doesn\'t matter." A list would allow duplicates; a dictionary needs keys and values, not just a flat collection.',
                ],
                [
                    'q' => 'What does this function return?\ndef get_name_and_age():\n    return "Ali", 22',
                    'choices' => ['Only "Ali" — the 22 is ignored', 'A tuple: ("Ali", 22)', 'A syntax error — functions can only return one value', 'A list: ["Ali", 22]'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'Separating values with a comma after return actually packs them into a tuple automatically. This is how Python functions appear to "return multiple values" — they\'re really returning one tuple containing several values.',
                ],
                [
                    'q' => 'What is the difference between json.load() and json.loads()?',
                    'choices' => ['They are identical', 'json.load() reads from an open file object; json.loads() parses a JSON string already in memory', 'json.loads() only works with lists', 'json.load() is deprecated'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'The "s" in loads() stands for "string" — use json.load(file) when reading directly from an open file, and json.loads(text) when you already have the JSON content as a Python string.',
                ],
                [
                    'q' => 'A script reads a "price" column from a CSV file and tries to add prices together, but gets a TypeError. What\'s the likely cause?',
                    'choices' => ['CSV files can\'t contain numbers', 'Values read from a CSV are strings by default and need to be converted with something like float() before doing math', 'The + operator doesn\'t work in Python', 'The file wasn\'t opened correctly'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'Every value read from a CSV file arrives as plain text (a string), even if it looks like a number. Adding two strings concatenates them instead of summing them, and mixing a string with a real number raises a TypeError — the fix is converting with int() or float() first.',
                ],
                [
                    'q' => 'Which call correctly uses a mix of positional and keyword arguments for def connect(host, port, timeout=30):?',
                    'choices' => ['connect(timeout=10, "localhost", 8080)', 'connect("localhost", 8080, timeout=10)', 'connect(host="localhost", 8080, timeout=10)', 'connect("localhost", timeout=10, 8080)'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'Positional arguments must come before any keyword arguments in a call — "localhost" and 8080 fill host and port by position, then timeout=10 overrides the default by name. Putting a keyword argument before a positional one is a syntax error.',
                ],
                [
                    'q' => 'Which best describes "scope" in the context of a variable defined inside a function?',
                    'choices' => ['How large a number the variable can hold', 'The region of code where that variable name is recognized and accessible', 'How fast the variable can be accessed', 'Whether the variable is a string or a number'],
                    'correct' => 1, 'difficulty' => 'Intermediate',
                    'explanation' => 'Scope determines where a name is visible. A variable created inside a function has local scope — it exists only while that function is running and is invisible to code outside it.',
                ],
                [
                    'q' => 'You need to look up a customer\'s email quickly by their ID, and IDs are always unique. Which structure is the best fit?',
                    'choices' => ['A list of tuples, searched one by one', 'A dictionary keyed by customer ID', 'A set of IDs', 'A single long string'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'A dictionary gives near-instant lookup by key — exactly what "look up quickly by a unique ID" calls for. Searching a list one item at a time works but is far slower as the data grows.',
                ],
                [
                    'q' => 'What is the key difference between a list and a set in Python?',
                    'choices' => ['Lists can hold text, sets can\'t', 'A list keeps order and allows duplicates; a set has no guaranteed order and automatically removes duplicates', 'Sets are always faster to create', 'There is no real difference'],
                    'correct' => 1, 'difficulty' => 'Intermediate',
                    'explanation' => 'This ordering-and-uniqueness distinction is the core reason to choose one over the other: use a list when order and duplicates matter, a set when you only care about unique membership.',
                ],
                [
                    'q' => 'Why might a function that modifies and returns a list be considered risky if the caller doesn\'t expect the original list to change?',
                    'choices' => ['Lists can\'t be passed into functions at all', 'Lists are mutable, so changes made inside the function can affect the original list outside it too', 'Functions always create a full copy of their arguments automatically', 'This never actually happens in Python'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'Unlike numbers and strings, lists are mutable — passing one into a function passes a reference to the same list, not a copy. If the function modifies it in place (like using .append()), that change is visible to the caller too, which can cause confusing bugs if unexpected.',
                ],
            ],
        ],

        // ── SQL Fundamentals ─────────────────────────────────────────
        'sql-q1' => [
            'title' => 'Module Quiz: Aggregating Data',
            'course_id' => 'sql-fundamentals',
            'questions' => [
                [
                    'q' => 'Which function counts the number of rows in a result?',
                    'choices' => ['SUM()', 'COUNT()', 'TOTAL()', 'ROWS()'],
                    'correct' => 1, 'difficulty' => 'Beginner',
                    'explanation' => 'COUNT() counts rows (or non-NULL values in a specific column). SUM() adds up numeric values instead — a common mix-up when you actually just want a row count.',
                ],
                [
                    'q' => 'What does GROUP BY actually do to the rows in a query?',
                    'choices' => ['Sorts rows alphabetically', 'Removes duplicate rows', 'Splits rows into buckets so aggregate functions run once per bucket, not once for the whole table', 'Filters rows before they\'re counted'],
                    'correct' => 2, 'difficulty' => 'Beginner',
                    'explanation' => 'GROUP BY doesn\'t sort or deduplicate on its own — it partitions rows into groups (one per distinct value combination), and every aggregate function in the SELECT then runs separately within each group.',
                ],
                [
                    'q' => 'Which clause filters groups AFTER aggregation has already happened?',
                    'choices' => ['WHERE', 'HAVING', 'FILTER', 'GROUP'],
                    'correct' => 1, 'difficulty' => 'Beginner',
                    'explanation' => 'WHERE filters individual rows before grouping. HAVING filters the grouped results afterward, which is the only place you can filter on an aggregate value like COUNT(*) or AVG(...).',
                ],
                [
                    'q' => 'quizzes has 16 rows spread across 3 distinct stage_id values. How many rows does "SELECT stage_id, COUNT(*) FROM quizzes GROUP BY stage_id" return?',
                    'choices' => ['16 rows — one per quiz', '3 rows — one per distinct stage_id', '1 row — a single grand total', 'The query is invalid without an ORDER BY'],
                    'correct' => 1, 'difficulty' => 'Intermediate',
                    'explanation' => 'GROUP BY collapses each distinct value of stage_id into exactly one output row, with COUNT(*) computed within that group — so the result has as many rows as there are distinct groups, not as many as there are input rows.',
                ],
                [
                    'q' => 'Why does "SELECT titre, difficulte, COUNT(*) FROM quizzes GROUP BY titre" fail (or behave unexpectedly) in strict SQL mode?',
                    'choices' => ['COUNT(*) can\'t be used with GROUP BY', 'titre can\'t be grouped because it\'s text', 'difficulte isn\'t in GROUP BY or wrapped in an aggregate, so SQL doesn\'t know which value to show per group', 'GROUP BY requires at least two columns'],
                    'correct' => 2, 'difficulty' => 'Intermediate',
                    'explanation' => 'Every non-aggregated column in SELECT must also appear in GROUP BY. If titre groups the rows but difficulte doesn\'t, and a group could contain multiple different difficulte values, SQL has no defined way to pick just one — so it\'s rejected (or silently picks an arbitrary one, depending on the database\'s mode).',
                ],
                [
                    'q' => 'You want the average nb_questions per difficulty level, but only for difficulty levels that have more than 2 quizzes. Which clause do you add alongside GROUP BY?',
                    'choices' => ['WHERE COUNT(*) > 2', 'HAVING COUNT(*) > 2', 'FILTER COUNT(*) > 2', 'ORDER BY COUNT(*) > 2'],
                    'correct' => 1, 'difficulty' => 'Intermediate',
                    'explanation' => 'WHERE can\'t reference COUNT(*) because filtering happens before grouping exists yet. HAVING runs after the groups (and their aggregate values) are formed, so it\'s the only clause that can filter on a group\'s count.',
                ],
                [
                    'q' => 'Which function calculates the average of a numeric column?',
                    'choices' => ['AVG()', 'MEAN()', 'MID()', 'CENTER()'],
                    'correct' => 0, 'difficulty' => 'Beginner',
                    'explanation' => 'AVG() is the standard SQL aggregate for the mean of a numeric column. MEAN, MID, and CENTER aren\'t real SQL functions.',
                ],
                [
                    'q' => 'quizzes contains: 2 rows with difficulte=\'Beginner\', 1 row with difficulte=\'Advanced\'. What does "SELECT difficulte, COUNT(*) FROM quizzes GROUP BY difficulte" return?',
                    'choices' => ['One row: (NULL, 3)', 'Two rows: (\'Beginner\', 2) and (\'Advanced\', 1)', 'Three separate rows, one per original row', 'An error, because difficulte has repeated values'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'Each distinct value of difficulte becomes its own group. \'Beginner\' has 2 matching rows, so COUNT(*) is 2 for that group; \'Advanced\' has 1 matching row, so COUNT(*) is 1 for that group — two output rows total.',
                ],
                [
                    'q' => 'Why is "SELECT AVG(nb_questions) AS avg_questions FROM quizzes" preferred over leaving off the AS alias?',
                    'choices' => ['AS is required — the query fails without it', 'Without AS, the result column is literally named AVG(nb_questions), which is awkward for code or reports reading the result', 'AS makes the query run faster', 'AS converts the result to an integer'],
                    'correct' => 1, 'difficulty' => 'Beginner',
                    'explanation' => 'AS is optional syntactically, but skipping it leaves you with a column literally named "AVG(nb_questions)" in your result set — annoying to reference in application code or reports. Aliasing aggregates is a basic readability habit, not a requirement.',
                ],
                [
                    'q' => 'What is the key difference between COUNT(*) and COUNT(some_column)?',
                    'choices' => ['They are always identical', 'COUNT(*) counts all rows including NULLs in that column; COUNT(some_column) skips rows where that column is NULL', 'COUNT(some_column) is faster in every database', 'COUNT(*) only works on numeric columns'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'COUNT(*) counts every row in the group regardless of NULLs. COUNT(some_column) only counts rows where that specific column is non-NULL — a subtle but important difference when a column has missing values.',
                ],
            ],
        ],
        'sql-q2' => [
            'title' => 'Final Quiz: Real-World SQL',
            'course_id' => 'sql-fundamentals',
            'questions' => [
                [
                    'q' => 'Which JOIN returns only rows that match in both tables?',
                    'choices' => ['LEFT JOIN', 'INNER JOIN', 'FULL JOIN', 'CROSS JOIN'],
                    'correct' => 1, 'difficulty' => 'Beginner',
                    'explanation' => 'INNER JOIN is the "only if both sides match" join — any row without a corresponding match on the other side is excluded entirely.',
                ],
                [
                    'q' => 'Which JOIN keeps every row from the left table, even when there\'s no match on the right?',
                    'choices' => ['INNER JOIN', 'RIGHT JOIN', 'LEFT JOIN', 'SELF JOIN'],
                    'correct' => 2, 'difficulty' => 'Beginner',
                    'explanation' => 'LEFT JOIN always keeps every row from the table named first (the "left" table), filling in NULL for any right-table columns that have no match.',
                ],
                [
                    'q' => 'stages has 4 rows. quizzes has 16 rows, with every quiz linked to a stage_id, but one stage (Real Projects) currently has 0 quizzes. How many rows does "SELECT * FROM stages INNER JOIN quizzes ON stages.id = quizzes.stage_id" return?',
                    'choices' => ['20 rows (4 + 16)', '16 rows — Real Projects disappears entirely since it has no match', '4 rows — one per stage', '17 rows'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'INNER JOIN only keeps rows with a match on both sides. Since Real Projects has zero matching quizzes, it contributes zero rows to the result — the other 16 quiz rows each match exactly one stage, giving 16 total rows, not 20.',
                ],
                [
                    'q' => 'Using the same data, how many rows does "SELECT * FROM stages LEFT JOIN quizzes ON stages.id = quizzes.stage_id" return?',
                    'choices' => ['16 rows, same as INNER JOIN', '17 rows — 16 quiz matches, plus one row for Real Projects with NULL quiz columns', '4 rows — one per stage, quizzes ignored', '20 rows'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'LEFT JOIN guarantees every row from stages appears at least once. Real Projects has no matching quiz, so it still appears — just with NULL in every quizzes column — giving 16 matched rows plus 1 unmatched row.',
                ],
                [
                    'q' => 'A join between a "stages" table and a "quizzes" table (where many quizzes belong to one stage) can produce more output rows than the stages table alone. Why?',
                    'choices' => ['This is always a bug and should never happen', 'Each stage row gets repeated once for every matching quiz row — a normal result of a one-to-many relationship', 'JOIN always doubles the row count', 'It only happens with LEFT JOIN, never INNER JOIN'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'This is expected behavior, not a bug: if a stage has 5 quizzes, that stage\'s row appears once per quiz in the joined result — 5 times total. Not anticipating this "row multiplication" is one of the most common sources of surprising duplicate-looking data after a join.',
                ],
                [
                    'q' => 'You wrote "SELECT * FROM stages LEFT JOIN quizzes ON stages.id = quizzes.stage_id WHERE quizzes.difficulte = \'Beginner\'". Why does this silently behave like an INNER JOIN?',
                    'choices' => ['LEFT JOIN and INNER JOIN are actually the same thing', 'The WHERE clause runs after the join and drops the NULL-filled unmatched rows, since NULL never equals \'Beginner\'', 'The query has a syntax error', 'WHERE only works with INNER JOIN'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'This is a classic gotcha: LEFT JOIN preserves unmatched rows with NULL, but then WHERE quizzes.difficulte = \'Beginner\' filters them right back out, since NULL = \'Beginner\' is never true. To keep unmatched rows, that condition needs to move into the ON clause instead.',
                ],
                [
                    'q' => 'What is a subquery?',
                    'choices' => ['A backup copy of a table', 'A complete query nested inside another query', 'A query that only returns errors', 'A query with no FROM clause'],
                    'correct' => 1, 'difficulty' => 'Beginner',
                    'explanation' => 'A subquery is simply a full SELECT statement placed inside another query — often used when a filter or value depends on something that itself needs to be calculated first.',
                ],
                [
                    'q' => 'What does the WITH keyword introduce?',
                    'choices' => ['A comment', 'A Common Table Expression (CTE) — a named, temporary result set for that query', 'A new database', 'A join condition'],
                    'correct' => 1, 'difficulty' => 'Intermediate',
                    'explanation' => 'WITH defines a CTE: a named subquery that exists only for the duration of the query it\'s attached to, making multi-step logic far more readable than deeply nested subqueries.',
                ],
                [
                    'q' => 'When would you prefer a CTE over a plain subquery?',
                    'choices' => ['CTEs are always faster, so always use them', 'When the query has multiple steps and naming each one makes the logic easier to follow', 'Subqueries are deprecated and no longer supported', 'CTEs can only be used with SELECT *'],
                    'correct' => 1, 'difficulty' => 'Intermediate',
                    'explanation' => 'Performance is roughly equivalent in most cases — the real advantage of a CTE is readability: naming each logical step instead of nesting subqueries several levels deep.',
                ],
                [
                    'q' => 'quizzes has an average nb_questions of 10. Which query correctly finds quizzes with MORE questions than that average?',
                    'choices' => [
                        'SELECT titre FROM quizzes WHERE nb_questions > AVG(nb_questions)',
                        'SELECT titre FROM quizzes WHERE nb_questions > (SELECT AVG(nb_questions) FROM quizzes)',
                        'SELECT titre FROM quizzes GROUP BY nb_questions > 10',
                        'SELECT titre FROM quizzes HAVING nb_questions > 10',
                    ],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'AVG() can\'t be used directly in a WHERE clause without grouping — the average has to be computed first, which is exactly what the subquery does, then the outer query compares each row against that single computed value.',
                ],
                [
                    'q' => 'In a LEFT JOIN, what value appears in columns from the right table when there\'s no match?',
                    'choices' => ['0', 'An empty string', 'NULL', 'The query fails'],
                    'correct' => 2, 'difficulty' => 'Beginner',
                    'explanation' => 'Unmatched right-table columns always come back as NULL — not zero, not an empty string. Treating NULL like 0 in later calculations is a common source of bugs.',
                ],
                [
                    'q' => 'Which SQL clause would you add to a query to see only quizzes with more than 10 questions, sorted by title?',
                    'choices' => ['WHERE nb_questions > 10 ORDER BY titre', 'ORDER BY titre WHERE nb_questions > 10', 'HAVING nb_questions > 10 SORT titre', 'FILTER nb_questions > 10 THEN titre'],
                    'correct' => 0, 'difficulty' => 'Beginner',
                    'explanation' => 'WHERE always comes before ORDER BY in a SELECT statement\'s clause order — reversing them is a syntax error.',
                ],
                [
                    'q' => 'What is the purpose of a foreign key like quizzes.stage_id?',
                    'choices' => ['It makes the column impossible to update', 'It links a row in one table to a specific row in another table — the mechanism that makes JOINs meaningful', 'It automatically sorts the table', 'It\'s just a naming convention with no real function'],
                    'correct' => 1, 'difficulty' => 'Intermediate',
                    'explanation' => 'A foreign key stores the primary key value of a related row in another table, creating the relationship that a JOIN\'s ON clause then follows to combine matching rows.',
                ],
                [
                    'q' => 'Which is a good habit when writing a query with three or more joins?',
                    'choices' => ['Cram everything onto a single line to save space', 'Put each JOIN on its own line, so the chain of relationships is easy to read', 'Avoid using table aliases entirely', 'Never comment on why a filter exists'],
                    'correct' => 1, 'difficulty' => 'Intermediate',
                    'explanation' => 'One join per line, consistent capitalization of keywords, and comments on non-obvious conditions all make a multi-table query far easier to debug later — including by you.',
                ],
                [
                    'q' => 'You need every quiz\'s title along with its stage\'s name — a quiz always has exactly one stage. Which join is correct here?',
                    'choices' => ['LEFT JOIN, because some quizzes might not have a stage', 'INNER JOIN, since every quiz always has a matching stage — no unmatched rows are possible', 'CROSS JOIN, to get every combination', 'No join is needed — use a subquery instead'],
                    'correct' => 1, 'difficulty' => 'Intermediate',
                    'explanation' => 'When the relationship is guaranteed (every quiz always has exactly one stage), INNER JOIN and LEFT JOIN return identical results — but INNER JOIN communicates that guarantee clearly to anyone reading the query.',
                ],
                [
                    'q' => 'Which statement about NULL in SQL is TRUE?',
                    'choices' => ['NULL equals NULL, so WHERE column = NULL works as expected', 'NULL represents "unknown" — comparisons with NULL using = never return true, you need IS NULL instead', 'NULL is the same as 0 for numeric columns', 'NULL can only appear in text columns'],
                    'correct' => 1, 'difficulty' => 'Advanced',
                    'explanation' => 'NULL means "unknown," not "empty" or "zero." Any comparison involving = and NULL evaluates to unknown (not true), which is why SQL provides IS NULL / IS NOT NULL specifically for checking it.',
                ],
            ],
        ],

        // ── Data Cleaning with Pandas ─────────────────────────────────
        'pd-q1' => [
            'title' => 'Module Quiz: Handling Messy Data',
            'course_id' => 'data-cleaning-pandas',
            'questions' => [
                ['q' => 'How does pandas represent a missing value?', 'choices' => ['0', 'None (as text)', 'NaN', 'An empty row'], 'correct' => 2],
                ['q' => 'What does df.isna().sum() return?', 'choices' => ['The total number of rows', 'A count of missing values per column', 'The sum of all numeric columns', 'A list of column names'], 'correct' => 1],
                ['q' => 'What does df.dropna() do?', 'choices' => ['Fills missing values with 0', 'Removes rows with missing values', 'Renames missing columns', 'Sorts the DataFrame'], 'correct' => 1],
                ['q' => 'What does df.drop_duplicates() do?', 'choices' => ['Removes all rows', 'Removes columns with missing data', 'Removes exact repeat rows', 'Removes the first row'], 'correct' => 2],
                ['q' => 'A common way to handle a missing numeric value is to fill it with the column\'s...', 'choices' => ['Maximum value', 'Mean or median', 'Row index', 'Column name'], 'correct' => 1],
            ],
        ],
        'pd-q2' => [
            'title' => 'Final Quiz: Shaping Your Data',
            'course_id' => 'data-cleaning-pandas',
            'questions' => [
                ['q' => 'Which syntax selects multiple specific columns as a DataFrame?', 'choices' => ['df["col"]', 'df[["col1", "col2"]]', 'df.col1.col2', 'df(col1, col2)'], 'correct' => 1],
                ['q' => 'What does df.rename(columns={"nom": "name"}) do?', 'choices' => ['Deletes the "nom" column', 'Relabels "nom" to "name" without changing the data', 'Sorts by the "nom" column', 'Creates a new empty column'], 'correct' => 1],
                ['q' => 'How do you filter rows where a column "score" is greater than 90?', 'choices' => ['df.filter(score > 90)', 'df[df["score"] > 90]', 'df.where(90)', 'df["score" > 90]'], 'correct' => 1],
                ['q' => 'How do you create a new column from an existing one?', 'choices' => ['df.new("col")', 'df["new_col"] = ...', 'df.add_column("new_col")', 'You cannot add columns after loading data'], 'correct' => 1],
                ['q' => 'Column-wide operations like df["a"] + df["b"] run...', 'choices' => ['Only on the first row', 'On every row at once, no loop needed', 'Only if you call .apply()', 'Only on numeric columns'], 'correct' => 1],
            ],
        ],

        // ── Building Data Pipelines ────────────────────────────────────
        'dp-q1' => [
            'title' => 'Module Quiz: Extract and Transform',
            'course_id' => 'data-pipelines',
            'questions' => [
                ['q' => 'What does the "E" in ETL stand for?', 'choices' => ['Evaluate', 'Extract', 'Encrypt', 'Export'], 'correct' => 1],
                ['q' => 'Why wrap a file read in try/except in a pipeline?', 'choices' => ['To make the code shorter', 'To fail safely instead of crashing on a missing or bad file', 'It\'s required by Python syntax', 'To skip validation entirely'], 'correct' => 1],
                ['q' => 'What should a transform step do before changing data?', 'choices' => ['Nothing, transforms are always safe', 'Check that the input has the expected shape/columns', 'Delete the original data', 'Skip straight to loading'], 'correct' => 1],
                ['q' => 'What is the purpose of validation in a pipeline?', 'choices' => ['To make the pipeline run faster', 'To catch bad data before it reaches its destination', 'To format the code nicely', 'To rename columns'], 'correct' => 1],
                ['q' => 'Which is a red flag caught by validation?', 'choices' => ['A negative order amount', 'A column named "id"', 'A file that loaded successfully', 'A sorted DataFrame'], 'correct' => 0],
            ],
        ],
        'dp-q2' => [
            'title' => 'Final Quiz: Load and Automate',
            'course_id' => 'data-pipelines',
            'questions' => [
                ['q' => 'What does the "Load" stage of ETL do?', 'choices' => ['Deletes the source data', 'Writes the finished data to its destination', 'Validates the data', 'Extracts raw data'], 'correct' => 1],
                ['q' => 'What does index=False do when saving a DataFrame to CSV?', 'choices' => ['Skips writing pandas\' internal row numbers as a column', 'Deletes the first row', 'Sorts the data', 'Compresses the file'], 'correct' => 0],
                ['q' => 'What is cron commonly used for?', 'choices' => ['Writing SQL queries', 'Scheduling a script to run automatically', 'Cleaning data', 'Visualizing data'], 'correct' => 1],
                ['q' => 'Why is silent, wrong output more dangerous than a crash?', 'choices' => ['It isn\'t — a crash is always worse', 'Nobody notices it, so bad data keeps flowing unnoticed', 'It uses more memory', 'It only happens on weekends'], 'correct' => 1],
                ['q' => 'What should a production pipeline do when a source fails?', 'choices' => ['Ignore it and continue with old data silently', 'Log it clearly and alert someone if needed', 'Delete the destination table', 'Nothing — pipelines never fail'], 'correct' => 1],
            ],
        ],

        // ── Statistics for ML ────────────────────────────────────────
        'st-q1' => [
            'title' => 'Module Quiz: Probability Foundations',
            'course_id' => 'statistics-for-ml',
            'questions' => [
                ['q' => 'Probability is always a number between which two values?', 'choices' => ['-1 and 1', '0 and 1', '0 and 100', '1 and 10'], 'correct' => 1],
                ['q' => 'What does P(A|B) mean?', 'choices' => ['The probability of A and B both never happening', 'The probability of A, given that B already happened', 'The probability of B, given A', 'A is always equal to B'], 'correct' => 1],
                ['q' => 'Is P(A|B) always the same as P(B|A)?', 'choices' => ['Yes, always', 'No, they can be very different', 'Only for even numbers', 'Only in machine learning'], 'correct' => 1],
                ['q' => 'What shape is the normal distribution?', 'choices' => ['A flat line', 'A symmetric bell curve', 'A perfect square', 'Always skewed to one side'], 'correct' => 1],
                ['q' => 'According to the 68-95-99.7 rule, about how much data falls within 1 standard deviation of the mean?', 'choices' => ['50%', '68%', '95%', '99.7%'], 'correct' => 1],
            ],
        ],
        'st-q2' => [
            'title' => 'Final Quiz: Statistics for Model Evaluation',
            'course_id' => 'statistics-for-ml',
            'questions' => [
                ['q' => 'Does a strong correlation between two variables prove one causes the other?', 'choices' => ['Yes, always', 'No — correlation never proves causation on its own', 'Only if correlation is exactly 1', 'Only in small datasets'], 'correct' => 1],
                ['q' => 'What is a "sample" in statistics?', 'choices' => ['The entire population', 'A smaller subset meant to represent a larger population', 'A type of chart', 'A synonym for "mean"'], 'correct' => 1],
                ['q' => 'What is sampling bias?', 'choices' => ['Random noise in the data', 'A sample that systematically favors certain outcomes', 'A sample that is too large', 'A perfectly representative sample'], 'correct' => 1],
                ['q' => 'What does a confidence interval express?', 'choices' => ['A single, perfectly precise number', 'A range of plausible values for an estimate', 'The exact size of a dataset', 'A model\'s accuracy score'], 'correct' => 1],
                ['q' => 'A wider confidence interval usually means...', 'choices' => ['More certainty', 'More uncertainty, often from a smaller sample', 'A calculation error', 'The data is definitely biased'], 'correct' => 1],
            ],
        ],

        // ── Core ML Algorithms ────────────────────────────────────────
        'ca-q1' => [
            'title' => 'Module Quiz: Classification',
            'course_id' => 'core-ml-algorithms',
            'questions' => [
                ['q' => 'What kind of output does a classification model predict?', 'choices' => ['A continuous number', 'A category or label', 'Always a percentage', 'A date'], 'correct' => 1],
                ['q' => 'Despite its name, what type of problem does logistic regression solve?', 'choices' => ['Regression', 'Classification', 'Clustering', 'Sorting'], 'correct' => 1],
                ['q' => 'What does predict_proba() return in scikit-learn?', 'choices' => ['The final class label only', 'A probability for each class', 'The training data', 'An error message'], 'correct' => 1],
                ['q' => 'Why can accuracy alone be misleading?', 'choices' => ['It\'s never a valid metric', 'On imbalanced data, a model can score high while missing the rare, important class', 'It only works for regression', 'It always equals recall'], 'correct' => 1],
                ['q' => 'What does "recall" measure?', 'choices' => ['How fast a model trains', 'Of all actual positives, how many the model correctly caught', 'How many features a model uses', 'The model\'s file size'], 'correct' => 1],
            ],
        ],
        'ca-q2' => [
            'title' => 'Final Quiz: Decision Trees',
            'course_id' => 'core-ml-algorithms',
            'questions' => [
                ['q' => 'How does a decision tree make a prediction?', 'choices' => ['By averaging all training data', 'By branching through a series of yes/no questions', 'By picking a random category', 'By sorting the input alphabetically'], 'correct' => 1],
                ['q' => 'What does a tree try to reduce at each split?', 'choices' => ['File size', 'Impurity — how mixed the categories are', 'Training time only', 'The number of features'], 'correct' => 1],
                ['q' => 'What does max_depth control?', 'choices' => ['The number of training examples', 'How many questions deep the tree can grow', 'The dataset\'s file format', 'The model\'s name'], 'correct' => 1],
                ['q' => 'What is overfitting?', 'choices' => ['When a model trains too quickly', 'When a model memorizes training data instead of learning a general pattern', 'When a model has too few features', 'When a model refuses to run'], 'correct' => 1],
                ['q' => '100% accuracy on training data usually signals...', 'choices' => ['A perfect, trustworthy model', 'Likely overfitting — check performance on unseen data', 'A coding error that always crashes', 'That no more testing is needed'], 'correct' => 1],
            ],
        ],

        // ── Training Your First Model ─────────────────────────────────
        'tm-q1' => [
            'title' => 'Module Quiz: Training and Predicting',
            'course_id' => 'training-first-model',
            'questions' => [
                ['q' => 'What does model.fit(X_train, y_train) do?', 'choices' => ['Makes predictions on new data', 'Trains the model on the training data', 'Deletes the model', 'Scales the features'], 'correct' => 1],
                ['q' => 'What does model.predict() do?', 'choices' => ['Trains the model', 'Generates predictions on new data', 'Deletes old predictions', 'Loads a CSV file'], 'correct' => 1],
                ['q' => 'If you scaled your training data before fitting, what must you do before predicting on new data?', 'choices' => ['Nothing extra is needed', 'Scale the new data the same way first', 'Retrain from scratch every time', 'Skip scaling entirely for new data'], 'correct' => 1],
                ['q' => 'How should you choose which algorithm to try first?', 'choices' => ['Always the most complex one available', 'Start simple, matched to the problem type, then increase complexity if needed', 'Randomly', 'Whichever has the longest name'], 'correct' => 1],
                ['q' => 'Which scikit-learn method is consistent across nearly every model type?', 'choices' => ['.fit()', '.magic()', '.compute()', '.solve()'], 'correct' => 0],
            ],
        ],
        'tm-q2' => [
            'title' => 'Final Quiz: Evaluating and Improving',
            'course_id' => 'training-first-model',
            'questions' => [
                ['q' => 'Why must a model be evaluated on a test set it has never seen?', 'choices' => ['It\'s optional and rarely matters', 'Evaluating on training data looks better than reality, since the model already knows the answers', 'Test sets are only for regression problems', 'It makes training faster'], 'correct' => 1],
                ['q' => 'What is data leakage?', 'choices' => ['A memory error', 'Information from the test set accidentally influencing training', 'A missing file', 'A slow training process'], 'correct' => 1],
                ['q' => 'What does classification_report() provide?', 'choices' => ['Just the accuracy number', 'Precision, recall, and F1 for every class in one call', 'The raw training data', 'A visual chart only'], 'correct' => 1],
                ['q' => 'When iterating on a model, why change one thing at a time?', 'choices' => ['It\'s not necessary — change everything at once for speed', 'So you can tell exactly what caused any improvement or regression', 'Because scikit-learn requires it', 'To make the code longer'], 'correct' => 1],
                ['q' => 'Which is a common early ML mistake?', 'choices' => ['Splitting data into train/test sets', 'Ignoring class imbalance in evaluation', 'Using classification_report()', 'Scaling features consistently'], 'correct' => 1],
            ],
        ],
    ];

    return $quizzes[$quizId] ?? null;
}