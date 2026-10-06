<?php
/**
 * DELMX — course-learning data layer.
 *
 * Shared by course.php and lesson.php so the Course → Module → Lesson
 * structure, and the progress-tracking functions, exist in exactly one
 * place. Every "get*" function below is written to be swapped for a real
 * PDO query later without changing its signature or return shape — see
 * the TODO comment in each one.
 *
 * DEMO CONTENT NOTICE: only 'python-foundations' has a full curriculum
 * and two fully-written lessons (Module 1, Lessons 1–2). Everything else
 * intentionally falls through to the "coming soon" empty states required
 * by the spec — never invented filler content.
 */

// ─── Course catalog metadata ────────────────────────────────────────
// Matches the course cards already on courses.php exactly (title, stage,
// icon, description) — nothing here was invented independently of that page.
function getAllCoursesMeta(): array {
    // TODO (DB): SELECT * FROM courses JOIN stages ON courses.stage_id = stages.id
    return [
        'python-foundations' => [
            'id' => 'python-foundations',
            'title' => 'Python Foundations',
            'stage' => 'Data Engineering', 'stage_color' => '#E8291B',
            'icon' => 'fa-brands fa-python',
            'description' => 'The programming foundation every later DELMX course builds on. You\'ll go from zero to comfortable with Python — variables, control flow, functions, and the core data structures — then apply it directly to reading and processing real files, the way a data engineer actually uses the language day to day.',
            'difficulty' => 'Beginner',
            'skills' => ['Python syntax', 'Control flow', 'Functions', 'Data structures', 'File I/O'],
            'tools' => ['Python 3', 'VS Code', 'CSV', 'JSON'],
            'learn' => [
                'Write and reason about core Python syntax confidently',
                'Control program flow with conditionals and loops',
                'Structure reusable logic with functions and scope',
                'Choose the right data structure for the job',
                'Read and process real CSV and JSON files',
            ],
        ],
        'sql-fundamentals' => [
            'id' => 'sql-fundamentals',
            'title' => 'SQL Fundamentals',
            'stage' => 'Data Engineering', 'stage_color' => '#E8291B',
            'icon' => 'fa-solid fa-database',
            'description' => 'Every data engineer speaks SQL. This course takes you from your very first SELECT statement to writing multi-table joins and subqueries with confidence — the exact skill you\'ll use to pull, filter, and combine real data for the rest of DELMX.',
            'difficulty' => 'Beginner',
            'skills' => ['SQL syntax', 'Filtering & sorting', 'Aggregation', 'Joins', 'Subqueries'],
            'tools' => ['MySQL', 'phpMyAdmin'],
            'learn' => [
                'Write SELECT queries to retrieve exactly the data you need',
                'Filter, sort, and aggregate rows with WHERE, ORDER BY, and GROUP BY',
                'Combine data across tables with INNER and LEFT JOIN',
                'Break down complex questions with subqueries and CTEs',
                'Write SQL that\'s not just correct, but readable',
            ],
        ],
        'data-cleaning-pandas' => [
            'id' => 'data-cleaning-pandas',
            'title' => 'Data Cleaning with Pandas',
            'stage' => 'Data Engineering', 'stage_color' => '#E8291B',
            'icon' => 'fa-solid fa-table',
            'description' => 'Real-world data is never ready to use — missing values, duplicate rows, and inconsistent types are the norm, not the exception. This course teaches you pandas, Python\'s core data library, and how to turn messy raw data into something clean and trustworthy.',
            'difficulty' => 'Beginner',
            'skills' => ['pandas', 'Data cleaning', 'Missing data', 'Data types'],
            'tools' => ['Python 3', 'pandas', 'CSV'],
            'learn' => [
                'Load and explore a dataset with pandas DataFrames',
                'Find and handle missing values without losing information you need',
                'Detect and remove duplicate records',
                'Fix inconsistent data types before they cause errors downstream',
                'Reshape a DataFrame with new, filtered, and renamed columns',
            ],
        ],
        'data-pipelines' => [
            'id' => 'data-pipelines',
            'title' => 'Building Data Pipelines',
            'stage' => 'Data Engineering', 'stage_color' => '#E8291B',
            'icon' => 'fa-solid fa-arrows-turn-to-dots',
            'description' => 'Data doesn\'t move on its own. This course covers how to design a pipeline that reliably moves data from a source to a destination — extracting it, transforming it into a usable shape, and loading it somewhere it can be trusted, automatically and repeatably.',
            'difficulty' => 'Intermediate',
            'skills' => ['ETL design', 'Pipeline reliability', 'Scheduling', 'Data validation'],
            'tools' => ['Python 3', 'pandas', 'Cron'],
            'learn' => [
                'Break a data pipeline down into Extract, Transform, and Load stages',
                'Design a pipeline that fails safely instead of silently corrupting data',
                'Validate data at each stage before it moves to the next',
                'Schedule a pipeline to run automatically and repeatably',
                'Reason about where a real pipeline breaks, and how to recover',
            ],
        ],
        'statistics-for-ml' => [
            'id' => 'statistics-for-ml',
            'title' => 'Statistics for ML',
            'stage' => 'Machine Learning', 'stage_color' => '#A466E8',
            'icon' => 'fa-solid fa-chart-line',
            'description' => 'Every machine learning model rests on statistical ideas — averages, spread, probability, distributions. This course builds that intuition from the ground up, in plain language, so the math in later courses feels familiar instead of intimidating.',
            'difficulty' => 'Beginner',
            'skills' => ['Descriptive statistics', 'Probability', 'Distributions', 'Sampling', 'Correlation'],
            'tools' => ['Python 3'],
            'learn' => [
                'Summarize a dataset with mean, median, mode, and standard deviation',
                'Reason about probability, including conditional probability',
                'Recognize the normal distribution and why it shows up everywhere',
                'Tell correlation apart from causation',
                'Understand sampling, bias, and confidence intervals',
            ],
        ],
        'core-ml-algorithms' => [
            'id' => 'core-ml-algorithms',
            'title' => 'Core ML Algorithms',
            'stage' => 'Machine Learning', 'stage_color' => '#A466E8',
            'icon' => 'fa-solid fa-diagram-project',
            'description' => 'The algorithms behind most real-world machine learning aren\'t exotic — they\'re a small set of well-understood tools. This course walks through regression, classification, and decision trees from first principles, building the intuition behind how each one actually works.',
            'difficulty' => 'Intermediate',
            'skills' => ['Regression', 'Classification', 'Decision trees', 'Model evaluation'],
            'tools' => ['Python 3', 'scikit-learn'],
            'learn' => [
                'Explain what regression and classification are actually solving for',
                'Build and interpret a linear regression model',
                'Build and interpret a logistic regression classifier',
                'Understand how a decision tree splits data',
                'Recognize overfitting and why it matters',
            ],
        ],
        'training-first-model' => [
            'id' => 'training-first-model',
            'title' => 'Training Your First Model',
            'stage' => 'Machine Learning', 'stage_color' => '#A466E8',
            'icon' => 'fa-solid fa-brain',
            'description' => 'This is where it all comes together — taking raw data through the full machine learning workflow: preparing it, training a model on it, and honestly evaluating whether that model actually works before you trust it.',
            'difficulty' => 'Intermediate',
            'skills' => ['ML workflow', 'Train/test split', 'Feature scaling', 'Model evaluation'],
            'tools' => ['Python 3', 'scikit-learn', 'pandas'],
            'learn' => [
                'Follow the full ML workflow from raw data to a trained model',
                'Split data into training and test sets correctly',
                'Scale features so a model isn\'t misled by their raw ranges',
                'Fit a model and generate predictions on new data',
                'Measure performance honestly, and recognize common pitfalls that inflate it',
            ],
        ],
    ];
}

function getCourseMeta(string $courseId): ?array {
    return getAllCoursesMeta()[$courseId] ?? null;
}

// ─── Curriculum: Module -> Lessons ──────────────────────────────────
// Returns [] for any course without a written curriculum yet — the page
// must render the "Course content coming soon" state for that, per spec.
function getCourseCurriculum(string $courseId): array {
    // TODO (DB): SELECT * FROM modules WHERE course_id = :id ORDER BY ordre,
    //            then SELECT * FROM lessons WHERE module_id = :module_id ORDER BY ordre.
    // NOTE: lesson/quiz ids are prefixed per course (sql-, pd-, dp-) so they
    // stay globally unique — getLessonContent() looks them up by this id alone.
    switch ($courseId) {
        case 'python-foundations':
            return [
                ['id' => 'm1', 'title' => 'Python Basics', 'lessons' => [
                    ['id' => 'l1', 'title' => 'Introduction to Python', 'type' => 'lesson'],
                    ['id' => 'l2', 'title' => 'Variables and Data Types', 'type' => 'lesson'],
                    ['id' => 'l3', 'title' => 'Operators', 'type' => 'lesson'],
                    ['id' => 'l4', 'title' => 'Input and Output', 'type' => 'lesson'],
                ]],
                ['id' => 'm2', 'title' => 'Control Flow', 'lessons' => [
                    ['id' => 'l5', 'title' => 'Conditional Statements', 'type' => 'lesson'],
                    ['id' => 'l6', 'title' => 'For Loops', 'type' => 'lesson'],
                    ['id' => 'l7', 'title' => 'While Loops', 'type' => 'lesson'],
                    ['id' => 'l8', 'title' => 'Nested Loops', 'type' => 'lesson'],
                    ['id' => 'q1', 'title' => 'Module Quiz', 'type' => 'quiz'],
                ]],
                ['id' => 'm3', 'title' => 'Functions', 'lessons' => [
                    ['id' => 'l9', 'title' => 'Introduction to Functions', 'type' => 'lesson'],
                    ['id' => 'l10', 'title' => 'Parameters and Arguments', 'type' => 'lesson'],
                    ['id' => 'l11', 'title' => 'Return Values', 'type' => 'lesson'],
                    ['id' => 'l12', 'title' => 'Scope', 'type' => 'lesson'],
                ]],
                ['id' => 'm4', 'title' => 'Data Structures', 'lessons' => [
                    ['id' => 'l13', 'title' => 'Lists', 'type' => 'lesson'],
                    ['id' => 'l14', 'title' => 'Tuples', 'type' => 'lesson'],
                    ['id' => 'l15', 'title' => 'Dictionaries', 'type' => 'lesson'],
                    ['id' => 'l16', 'title' => 'Sets', 'type' => 'lesson'],
                ]],
                ['id' => 'm5', 'title' => 'Python for Data Engineering', 'lessons' => [
                    ['id' => 'l17', 'title' => 'Reading Files', 'type' => 'lesson'],
                    ['id' => 'l18', 'title' => 'Working with CSV', 'type' => 'lesson'],
                    ['id' => 'l19', 'title' => 'Introduction to JSON', 'type' => 'lesson'],
                    ['id' => 'l20', 'title' => 'Introduction to Data Processing', 'type' => 'lesson'],
                    ['id' => 'q2', 'title' => 'Final Quiz', 'type' => 'quiz'],
                ]],
            ];

        case 'sql-fundamentals':
            return [
                ['id' => 'm1', 'title' => 'SQL Basics', 'lessons' => [
                    ['id' => 'sql-l1', 'title' => 'What Is a Database?', 'type' => 'lesson'],
                    ['id' => 'sql-l2', 'title' => 'Your First SELECT Query', 'type' => 'lesson'],
                    ['id' => 'sql-l3', 'title' => 'Filtering with WHERE', 'type' => 'lesson'],
                    ['id' => 'sql-l4', 'title' => 'Sorting with ORDER BY', 'type' => 'lesson'],
                ]],
                ['id' => 'm2', 'title' => 'Aggregating Data', 'lessons' => [
                    ['id' => 'sql-l5', 'title' => 'Aggregate Functions', 'type' => 'lesson'],
                    ['id' => 'sql-l6', 'title' => 'Grouping with GROUP BY', 'type' => 'lesson'],
                    ['id' => 'sql-l7', 'title' => 'Filtering Groups with HAVING', 'type' => 'lesson'],
                    ['id' => 'sql-q1', 'title' => 'Module Quiz', 'type' => 'quiz'],
                ]],
                ['id' => 'm3', 'title' => 'Joining Tables', 'lessons' => [
                    ['id' => 'sql-l8', 'title' => 'Understanding Joins', 'type' => 'lesson'],
                    ['id' => 'sql-l9', 'title' => 'INNER JOIN', 'type' => 'lesson'],
                    ['id' => 'sql-l10', 'title' => 'LEFT JOIN', 'type' => 'lesson'],
                    ['id' => 'sql-l11', 'title' => 'Combining Multiple Joins', 'type' => 'lesson'],
                ]],
                ['id' => 'm4', 'title' => 'Real-World SQL', 'lessons' => [
                    ['id' => 'sql-l12', 'title' => 'Subqueries', 'type' => 'lesson'],
                    ['id' => 'sql-l13', 'title' => 'Common Table Expressions', 'type' => 'lesson'],
                    ['id' => 'sql-l14', 'title' => 'Writing Clean, Readable SQL', 'type' => 'lesson'],
                    ['id' => 'sql-q2', 'title' => 'Final Quiz', 'type' => 'quiz'],
                ]],
            ];

        case 'data-cleaning-pandas':
            return [
                ['id' => 'm1', 'title' => 'Getting Started with Pandas', 'lessons' => [
                    ['id' => 'pd-l1', 'title' => 'Introduction to Pandas', 'type' => 'lesson'],
                    ['id' => 'pd-l2', 'title' => 'Loading Data with read_csv', 'type' => 'lesson'],
                    ['id' => 'pd-l3', 'title' => 'Exploring a DataFrame', 'type' => 'lesson'],
                ]],
                ['id' => 'm2', 'title' => 'Handling Messy Data', 'lessons' => [
                    ['id' => 'pd-l4', 'title' => 'Finding Missing Values', 'type' => 'lesson'],
                    ['id' => 'pd-l5', 'title' => 'Handling Missing Values', 'type' => 'lesson'],
                    ['id' => 'pd-l6', 'title' => 'Removing Duplicates', 'type' => 'lesson'],
                    ['id' => 'pd-q1', 'title' => 'Module Quiz', 'type' => 'quiz'],
                ]],
                ['id' => 'm3', 'title' => 'Shaping Your Data', 'lessons' => [
                    ['id' => 'pd-l7', 'title' => 'Selecting and Renaming Columns', 'type' => 'lesson'],
                    ['id' => 'pd-l8', 'title' => 'Filtering Rows', 'type' => 'lesson'],
                    ['id' => 'pd-l9', 'title' => 'Creating New Columns', 'type' => 'lesson'],
                    ['id' => 'pd-q2', 'title' => 'Final Quiz', 'type' => 'quiz'],
                ]],
            ];

        case 'data-pipelines':
            return [
                ['id' => 'm1', 'title' => 'Pipeline Foundations', 'lessons' => [
                    ['id' => 'dp-l1', 'title' => 'What Is a Data Pipeline?', 'type' => 'lesson'],
                    ['id' => 'dp-l2', 'title' => 'The ETL Pattern', 'type' => 'lesson'],
                    ['id' => 'dp-l3', 'title' => 'Sources and Destinations', 'type' => 'lesson'],
                ]],
                ['id' => 'm2', 'title' => 'Extract and Transform', 'lessons' => [
                    ['id' => 'dp-l4', 'title' => 'Extracting Data Reliably', 'type' => 'lesson'],
                    ['id' => 'dp-l5', 'title' => 'Transforming Data Safely', 'type' => 'lesson'],
                    ['id' => 'dp-l6', 'title' => 'Validating Data', 'type' => 'lesson'],
                    ['id' => 'dp-q1', 'title' => 'Module Quiz', 'type' => 'quiz'],
                ]],
                ['id' => 'm3', 'title' => 'Load and Automate', 'lessons' => [
                    ['id' => 'dp-l7', 'title' => 'Loading Data', 'type' => 'lesson'],
                    ['id' => 'dp-l8', 'title' => 'Scheduling a Pipeline', 'type' => 'lesson'],
                    ['id' => 'dp-l9', 'title' => 'Handling Failures', 'type' => 'lesson'],
                    ['id' => 'dp-q2', 'title' => 'Final Quiz', 'type' => 'quiz'],
                ]],
            ];

        case 'statistics-for-ml':
            return [
                ['id' => 'm1', 'title' => 'Descriptive Statistics', 'lessons' => [
                    ['id' => 'st-l1', 'title' => 'Mean, Median, and Mode', 'type' => 'lesson'],
                    ['id' => 'st-l2', 'title' => 'Variance and Standard Deviation', 'type' => 'lesson'],
                    ['id' => 'st-l3', 'title' => 'Distributions and Histograms', 'type' => 'lesson'],
                ]],
                ['id' => 'm2', 'title' => 'Probability Foundations', 'lessons' => [
                    ['id' => 'st-l4', 'title' => 'What Is Probability?', 'type' => 'lesson'],
                    ['id' => 'st-l5', 'title' => 'Conditional Probability', 'type' => 'lesson'],
                    ['id' => 'st-l6', 'title' => 'The Normal Distribution', 'type' => 'lesson'],
                    ['id' => 'st-q1', 'title' => 'Module Quiz', 'type' => 'quiz'],
                ]],
                ['id' => 'm3', 'title' => 'Statistics for Model Evaluation', 'lessons' => [
                    ['id' => 'st-l7', 'title' => 'Correlation vs. Causation', 'type' => 'lesson'],
                    ['id' => 'st-l8', 'title' => 'Sampling and Bias', 'type' => 'lesson'],
                    ['id' => 'st-l9', 'title' => 'Confidence Intervals', 'type' => 'lesson'],
                    ['id' => 'st-q2', 'title' => 'Final Quiz', 'type' => 'quiz'],
                ]],
            ];

        case 'core-ml-algorithms':
            return [
                ['id' => 'm1', 'title' => 'Regression', 'lessons' => [
                    ['id' => 'ca-l1', 'title' => 'What Is Regression?', 'type' => 'lesson'],
                    ['id' => 'ca-l2', 'title' => 'Linear Regression', 'type' => 'lesson'],
                    ['id' => 'ca-l3', 'title' => 'Evaluating Regression Models', 'type' => 'lesson'],
                ]],
                ['id' => 'm2', 'title' => 'Classification', 'lessons' => [
                    ['id' => 'ca-l4', 'title' => 'What Is Classification?', 'type' => 'lesson'],
                    ['id' => 'ca-l5', 'title' => 'Logistic Regression', 'type' => 'lesson'],
                    ['id' => 'ca-l6', 'title' => 'Evaluating Classification Models', 'type' => 'lesson'],
                    ['id' => 'ca-q1', 'title' => 'Module Quiz', 'type' => 'quiz'],
                ]],
                ['id' => 'm3', 'title' => 'Decision Trees', 'lessons' => [
                    ['id' => 'ca-l7', 'title' => 'Introduction to Decision Trees', 'type' => 'lesson'],
                    ['id' => 'ca-l8', 'title' => 'How a Tree Splits Data', 'type' => 'lesson'],
                    ['id' => 'ca-l9', 'title' => 'Overfitting in Trees', 'type' => 'lesson'],
                    ['id' => 'ca-q2', 'title' => 'Final Quiz', 'type' => 'quiz'],
                ]],
            ];

        case 'training-first-model':
            return [
                ['id' => 'm1', 'title' => 'Preparing Your Data', 'lessons' => [
                    ['id' => 'tm-l1', 'title' => 'The ML Workflow', 'type' => 'lesson'],
                    ['id' => 'tm-l2', 'title' => 'Splitting Data: Train and Test', 'type' => 'lesson'],
                    ['id' => 'tm-l3', 'title' => 'Feature Scaling', 'type' => 'lesson'],
                ]],
                ['id' => 'm2', 'title' => 'Training and Predicting', 'lessons' => [
                    ['id' => 'tm-l4', 'title' => 'Choosing a Model', 'type' => 'lesson'],
                    ['id' => 'tm-l5', 'title' => 'Fitting a Model', 'type' => 'lesson'],
                    ['id' => 'tm-l6', 'title' => 'Making Predictions', 'type' => 'lesson'],
                    ['id' => 'tm-q1', 'title' => 'Module Quiz', 'type' => 'quiz'],
                ]],
                ['id' => 'm3', 'title' => 'Evaluating and Improving', 'lessons' => [
                    ['id' => 'tm-l7', 'title' => 'Measuring Model Performance', 'type' => 'lesson'],
                    ['id' => 'tm-l8', 'title' => 'Common Pitfalls', 'type' => 'lesson'],
                    ['id' => 'tm-l9', 'title' => 'Iterating on Your Model', 'type' => 'lesson'],
                    ['id' => 'tm-q2', 'title' => 'Final Quiz', 'type' => 'quiz'],
                ]],
            ];

        default:
            return [];
    }
}

// Flattens the curriculum into an ordered lesson/quiz list — used for
// prev/next navigation and for computing "next incomplete item".
function flattenCurriculum(array $curriculum): array {
    $flat = [];
    foreach ($curriculum as $module) {
        foreach ($module['lessons'] as $item) {
            $flat[] = ['module_id' => $module['id'], 'module_title' => $module['title']] + $item;
        }
    }
    return $flat;
}

function findItemInCurriculum(array $curriculum, string $itemId): ?array {
    foreach (flattenCurriculum($curriculum) as $item) {
        if ($item['id'] === $itemId) return $item;
    }
    return null;
}

// ─── Lesson content ─────────────────────────────────────────────────
// A lesson's body is a list of typed content blocks so the renderer stays
// generic across every lesson/course — see renderLessonBlock() below.
// Returns null for any lesson without written content -> "coming soon".
function getLessonContent(string $lessonId): ?array {
    // TODO (DB): SELECT blocks_json FROM lesson_content WHERE lesson_id = :id
    //            (or a normalized lesson_blocks table, ordered by `ordre`).
    $content = [
        'l1' => [
            ['type' => 'paragraph', 'text' => "Python is one of the most widely used programming languages in data work — readable, flexible, and backed by a massive ecosystem of libraries for exactly the kind of data engineering and machine learning you'll be doing throughout DELMX."],
            ['type' => 'heading', 'text' => 'Why Python for data?'],
            ['type' => 'paragraph', 'text' => "Its syntax reads close to plain English, which means you spend your energy on the problem instead of fighting the language. That's exactly why it's become the default choice for data pipelines, analysis, and machine learning."],
            ['type' => 'list', 'items' => [
                'Readable syntax that stays out of your way',
                'A huge ecosystem: pandas, requests, SQLAlchemy, and more',
                'Works the same across data engineering, ML, and MLOps',
            ]],
            ['type' => 'tip', 'text' => 'You do not need any prior programming experience for this course — we start from the very first line of code.'],
            ['type' => 'heading', 'text' => 'Your first line of code'],
            ['type' => 'paragraph', 'text' => "Every Python programmer's first program prints a message to the screen. Here's yours:"],
            ['type' => 'code', 'lang' => 'python', 'code' => "print(\"Hello, DELMX!\")"],
            ['type' => 'paragraph', 'text' => "That single line calls Python's built-in print() function, which displays whatever you pass it. Run it, and you'll see:"],
            ['type' => 'code', 'lang' => 'text', 'code' => "Hello, DELMX!"],
            ['type' => 'warning', 'text' => 'Python is case-sensitive. Print("...") with a capital P will raise an error — it has to be lowercase print().'],
            ['type' => 'exercise', 'id' => 'ex1',
                'title' => 'Print your own message',
                'description' => 'Practice using print() with a message of your own.',
                'instructions' => "Write a single line of code that prints the text: I'm learning Python.",
                'starter_code' => "# Write your code below\n",
                'expected_output' => "I'm learning Python.",
                'hint' => "Use print() and put your text inside quotes, exactly like the example above.",
                'solution' => "print(\"I'm learning Python.\")",
            ],
            ['type' => 'summary', 'items' => [
                "Python is the primary language used across DELMX's Data Engineering and Machine Learning paths.",
                'print() displays output to the screen and is the fastest way to check your code as you learn.',
                'Python is case-sensitive — keywords and function names must be typed exactly.',
            ]],
        ],
        'l2' => [
            ['type' => 'paragraph', 'text' => 'A variable is a name that points to a value stored in memory. Instead of repeating a raw value everywhere, you give it a name once and reuse that name — which is exactly what makes real programs maintainable.'],
            ['type' => 'code', 'lang' => 'python', 'code' => "course_name = \"Python Foundations\"\nlesson_number = 2\nis_beginner_friendly = True"],
            ['type' => 'heading', 'text' => 'The core data types'],
            ['type' => 'paragraph', 'text' => "Every value in Python has a type. The four you'll use constantly are:"],
            ['type' => 'table', 'headers' => ['Type', 'Example', 'Used for'], 'rows' => [
                ['str (string)', '"data engineer"', 'Text'],
                ['int (integer)', '2026', 'Whole numbers'],
                ['float', '3.14', 'Decimal numbers'],
                ['bool (boolean)', 'True / False', 'Yes/no, on/off logic'],
            ]],
            ['type' => 'tip', 'text' => "You can check any value's type with Python's built-in type() function — type(3.14) returns <class 'float'>."],
            ['type' => 'heading', 'text' => 'Naming variables'],
            ['type' => 'list', 'items' => [
                'Use lowercase words separated by underscores: total_rows, not TotalRows',
                'Names must start with a letter or underscore, never a number',
                'Pick names that describe what the value actually is',
            ]],
            ['type' => 'exercise', 'id' => 'ex2',
                'title' => 'Store and print a variable',
                'description' => 'Create a variable and print it in the same program.',
                'instructions' => 'Create a variable named student_name, set it to your name as a string, then print it.',
                'starter_code' => "# Create your variable below, then print it\n",
                'expected_output' => '(your name)',
                'hint' => 'student_name = "..." on one line, then print(student_name) on the next.',
                'solution' => "student_name = \"Alex\"\nprint(student_name)",
            ],
            ['type' => 'summary', 'items' => [
                'Variables store values under a reusable name.',
                'The four core types are str, int, float, and bool.',
                'Consistent, descriptive naming makes code easier to read later — including by you.',
            ]],
        ],
        'l3' => [
            ['type' => 'paragraph', 'text' => "Operators are the symbols Python uses to do work on values — add numbers, compare them, combine conditions. You've already used one without naming it: the = in a variable assignment isn't math, it's an operator that means \"store this value under this name.\""],
            ['type' => 'heading', 'text' => 'Arithmetic operators'],
            ['type' => 'code', 'lang' => 'python', 'code' => "total = 10 + 3      # 13\ndifference = 10 - 3  # 7\nproduct = 10 * 3     # 30\nquotient = 10 / 3    # 3.333...\nfloor_div = 10 // 3  # 3  (drops the remainder)\nremainder = 10 % 3   # 1  (just the remainder)\npower = 10 ** 2       # 100"],
            ['type' => 'tip', 'text' => "// and % show up constantly in real code — // for whole-number division (like splitting items into equal batches) and % for checking things like \"is this number even?\" (n % 2 == 0)."],
            ['type' => 'heading', 'text' => 'Comparison and logical operators'],
            ['type' => 'paragraph', 'text' => "Comparison operators (==, !=, >, <, >=, <=) always produce a boolean — True or False. Logical operators (and, or, not) combine those booleans into a single decision."],
            ['type' => 'code', 'lang' => 'python', 'code' => "age = 20\nhas_id = True\n\ncan_enter = age >= 18 and has_id\nprint(can_enter)  # True"],
            ['type' => 'warning', 'text' => "== checks equality; = assigns a value. Writing if x = 5 instead of if x == 5 is one of the most common beginner mistakes — Python will raise a syntax error and point you right at it."],
            ['type' => 'exercise', 'id' => 'ex3',
                'title' => 'Combine comparisons',
                'description' => 'Practice combining comparison and logical operators.',
                'instructions' => 'Create two variables, score = 75 and attendance = 90. Print True if score is at least 60 AND attendance is at least 80, otherwise print False.',
                'starter_code' => "score = 75\nattendance = 90\n# Write your code below\n",
                'expected_output' => 'True',
                'hint' => 'print(score >= 60 and attendance >= 80)',
                'solution' => "score = 75\nattendance = 90\nprint(score >= 60 and attendance >= 80)",
            ],
            ['type' => 'summary', 'items' => [
                'Arithmetic operators (+, -, *, /, //, %, **) work on numbers.',
                'Comparison operators always produce True or False.',
                'and, or, and not combine boolean values into a single decision.',
                'Don\'t confuse = (assignment) with == (equality check).',
            ]],
        ],
        'l4' => [
            ['type' => 'paragraph', 'text' => "So far, every value in your programs has been hardcoded directly into the code. input() lets a program ask the person running it for information while it's running, instead."],
            ['type' => 'code', 'lang' => 'python', 'code' => "name = input(\"What's your name? \")\nprint(\"Hello, \" + name + \"!\")"],
            ['type' => 'warning', 'text' => "input() always returns a string, even if someone types a number. age = input(\"Age: \") followed by age + 5 raises a TypeError — you need age = int(input(\"Age: \")) to convert it first."],
            ['type' => 'code', 'lang' => 'python', 'code' => "age = int(input(\"How old are you? \"))\nprint(\"Next year you'll be\", age + 1)"],
            ['type' => 'tip', 'text' => 'print() can take multiple values separated by commas, and it automatically adds a space between them — no manual string concatenation needed.'],
            ['type' => 'exercise', 'id' => 'ex4',
                'title' => 'Ask and respond',
                'description' => 'Practice reading input and converting its type.',
                'instructions' => 'Ask the user for a number using input(), convert it to an integer, then print that number multiplied by 2.',
                'starter_code' => "# Write your code below\n",
                'expected_output' => 'The entered number, doubled.',
                'hint' => 'Wrap input() in int(), then multiply by 2 before printing.',
                'solution' => "number = int(input(\"Enter a number: \"))\nprint(number * 2)",
            ],
            ['type' => 'summary', 'items' => [
                'input() pauses a program and waits for the user to type something.',
                'input() always returns a string — convert it with int() or float() before doing math.',
                'print() accepts multiple comma-separated values and spaces them automatically.',
            ]],
        ],
        'l5' => [
            ['type' => 'paragraph', 'text' => "Conditional statements let a program make decisions — running different code depending on whether something is True or False. This is what turns a program from a fixed sequence of steps into something that actually responds to its data."],
            ['type' => 'code', 'lang' => 'python', 'code' => "temperature = 15\n\nif temperature > 25:\n    print(\"It's warm.\")\nelif temperature > 10:\n    print(\"It's mild.\")\nelse:\n    print(\"It's cold.\")"],
            ['type' => 'paragraph', 'text' => "Python checks each condition top to bottom and runs the first block whose condition is True — the rest are skipped entirely, even if they'd also be True."],
            ['type' => 'warning', 'text' => "Indentation isn't just style in Python — it's how the language knows which lines belong inside the if block. Mixing tabs and spaces, or indenting inconsistently, causes an IndentationError."],
            ['type' => 'exercise', 'id' => 'ex5',
                'title' => 'Grade a score',
                'description' => 'Practice chaining if/elif/else.',
                'instructions' => 'Given score = 82, print "A" if score >= 90, "B" if score >= 80, "C" if score >= 70, otherwise "F".',
                'starter_code' => "score = 82\n# Write your code below\n",
                'expected_output' => 'B',
                'hint' => 'Use if/elif/elif/else, checking from highest threshold to lowest.',
                'solution' => "score = 82\nif score >= 90:\n    print(\"A\")\nelif score >= 80:\n    print(\"B\")\nelif score >= 70:\n    print(\"C\")\nelse:\n    print(\"F\")",
            ],
            ['type' => 'summary', 'items' => [
                'if/elif/else lets a program branch based on conditions.',
                'Only the first matching branch runs — the rest are skipped.',
                'Consistent indentation is required, not optional, in Python.',
            ]],
        ],
        'l6' => [
            ['type' => 'paragraph', 'text' => "A for loop repeats a block of code once for every item in a sequence — a range of numbers, the characters in a string, or the items in a list."],
            ['type' => 'code', 'lang' => 'python', 'code' => "for i in range(5):\n    print(i)\n# Prints 0, 1, 2, 3, 4"],
            ['type' => 'paragraph', 'text' => "A for loop can iterate over more than just numbers — anything you can go through item by item works:"],
            ['type' => 'code', 'lang' => 'python', 'code' => "languages = [\"Python\", \"SQL\", \"JavaScript\"]\nfor language in languages:\n    print(language)"],
            ['type' => 'tip', 'text' => "enumerate() gives you both the index and the value at once — for i, lang in enumerate(languages): — useful whenever you need to know an item's position, not just its value."],
            ['type' => 'exercise', 'id' => 'ex6',
                'title' => 'Sum with a loop',
                'description' => 'Use a for loop to accumulate a total.',
                'instructions' => 'Given numbers = [4, 8, 15, 16, 23], use a for loop to add them all up and print the total.',
                'starter_code' => "numbers = [4, 8, 15, 16, 23]\ntotal = 0\n# Write your loop below\n",
                'expected_output' => '66',
                'hint' => 'Loop through numbers, adding each one to total as you go.',
                'solution' => "numbers = [4, 8, 15, 16, 23]\ntotal = 0\nfor n in numbers:\n    total += n\nprint(total)",
            ],
            ['type' => 'summary', 'items' => [
                'A for loop repeats code once per item in a sequence.',
                'range(n) is a common sequence to loop over, but strings and lists work too.',
                'enumerate() gives both index and value during iteration.',
            ]],
        ],
        'l7' => [
            ['type' => 'paragraph', 'text' => "A while loop keeps running as long as a condition stays True — useful when you don't know in advance exactly how many times you'll need to repeat something."],
            ['type' => 'code', 'lang' => 'python', 'code' => "count = 0\nwhile count < 5:\n    print(count)\n    count += 1"],
            ['type' => 'warning', 'text' => "If the condition never becomes False, the loop runs forever — always double check that something inside the loop actually moves it toward ending, like count += 1 above."],
            ['type' => 'paragraph', 'text' => "while loops are common for input validation — repeating until the user provides something acceptable:"],
            ['type' => 'code', 'lang' => 'python', 'code' => "answer = \"\"\nwhile answer != \"yes\":\n    answer = input(\"Type 'yes' to continue: \")"],
            ['type' => 'exercise', 'id' => 'ex7',
                'title' => 'Countdown',
                'description' => 'Build a countdown using a while loop.',
                'instructions' => 'Starting from n = 3, print n, then decrease it by 1, repeating until n reaches 0. Then print "Liftoff!".',
                'starter_code' => "n = 3\n# Write your loop below\n",
                'expected_output' => '3 2 1 Liftoff!',
                'hint' => 'while n > 0: print n, then subtract 1. After the loop ends, print "Liftoff!".',
                'solution' => "n = 3\nwhile n > 0:\n    print(n)\n    n -= 1\nprint(\"Liftoff!\")",
            ],
            ['type' => 'summary', 'items' => [
                'A while loop repeats as long as its condition is True.',
                'Forgetting to update the condition variable causes an infinite loop.',
                'while loops fit naturally when the number of repetitions isn\'t known in advance.',
            ]],
        ],
        'l8' => [
            ['type' => 'paragraph', 'text' => "A nested loop is simply a loop written inside another loop's body. The inner loop runs to completion for every single iteration of the outer one — which is exactly what makes them useful for working with grids, pairs, and tables."],
            ['type' => 'code', 'lang' => 'python', 'code' => "for row in range(3):\n    for col in range(3):\n        print(f\"({row}, {col})\", end=\" \")\n    print()  # move to a new line after each row"],
            ['type' => 'paragraph', 'text' => "This prints every (row, col) pair in a 3x3 grid — the outer loop picks a row, and for each row the inner loop walks through every column."],
            ['type' => 'warning', 'text' => "Nested loops multiply, not add: a loop of 10 inside a loop of 10 runs the inner code 100 times, not 20. This matters a lot once you're processing larger real datasets."],
            ['type' => 'exercise', 'id' => 'ex8',
                'title' => 'Multiplication pairs',
                'description' => 'Practice a nested loop.',
                'instructions' => 'Using two nested loops, print the product of i and j for i in range(1, 3) and j in range(1, 3) — four lines total, formatted like "1 x 1 = 1".',
                'starter_code' => "# Write your nested loop below\n",
                'expected_output' => "1 x 1 = 1\n1 x 2 = 2\n2 x 1 = 2\n2 x 2 = 4",
                'hint' => 'for i in range(1, 3): for j in range(1, 3): print(f"{i} x {j} = {i*j}")',
                'solution' => "for i in range(1, 3):\n    for j in range(1, 3):\n        print(f\"{i} x {j} = {i*j}\")",
            ],
            ['type' => 'summary', 'items' => [
                'A nested loop is a loop inside another loop\'s body.',
                'The inner loop fully completes for every single outer iteration.',
                'Nested loop iteration counts multiply — an outer 10 and inner 10 means 100 total runs.',
            ]],
        ],
        'l9' => [
            ['type' => 'paragraph', 'text' => "A function is a named, reusable block of code — write the logic once, then call it by name as many times as you need instead of copy-pasting the same lines everywhere."],
            ['type' => 'code', 'lang' => 'python', 'code' => "def greet():\n    print(\"Hello there!\")\n\ngreet()\ngreet()  # calling it again runs the same code"],
            ['type' => 'paragraph', 'text' => "def marks the start of a function definition. The code inside only runs when the function is actually called — defining it doesn't execute anything by itself."],
            ['type' => 'tip', 'text' => 'If you find yourself writing very similar code more than twice, that\'s usually a sign it belongs in a function instead.'],
            ['type' => 'exercise', 'id' => 'ex9',
                'title' => 'Write your first function',
                'description' => 'Define and call a simple function.',
                'instructions' => 'Define a function called say_hello that prints "Hello, DELMX!", then call it.',
                'starter_code' => "# Define your function below\n",
                'expected_output' => 'Hello, DELMX!',
                'hint' => 'def say_hello(): followed by an indented print() line, then call say_hello() below it.',
                'solution' => "def say_hello():\n    print(\"Hello, DELMX!\")\n\nsay_hello()",
            ],
            ['type' => 'summary', 'items' => [
                'A function is a named, reusable block of code, defined with def.',
                'Defining a function doesn\'t run it — calling it by name does.',
                'Repeated code is a strong signal it should become a function.',
            ]],
        ],
        'l10' => [
            ['type' => 'paragraph', 'text' => "Parameters let a function accept input, making it flexible instead of hardcoded to one fixed behavior. Arguments are the actual values you pass in when calling it."],
            ['type' => 'code', 'lang' => 'python', 'code' => "def greet(name):\n    print(f\"Hello, {name}!\")\n\ngreet(\"Sam\")   # \"name\" is the parameter, \"Sam\" is the argument\ngreet(\"Ali\")"],
            ['type' => 'paragraph', 'text' => "A function can take multiple parameters, and parameters can have default values used whenever the caller doesn't supply that argument:"],
            ['type' => 'code', 'lang' => 'python', 'code' => "def greet(name, greeting=\"Hello\"):\n    print(f\"{greeting}, {name}!\")\n\ngreet(\"Sam\")              # Hello, Sam!\ngreet(\"Ali\", \"Welcome\")   # Welcome, Ali!"],
            ['type' => 'warning', 'text' => "Parameters with default values must come after parameters without defaults in the function definition — def f(a=1, b): is a syntax error."],
            ['type' => 'exercise', 'id' => 'ex10',
                'title' => 'Add default parameters',
                'description' => 'Practice using a default parameter value.',
                'instructions' => 'Write a function power(base, exponent=2) that prints base raised to exponent. Call it once with just a base of 5, and once with base=2, exponent=3.',
                'starter_code' => "# Write your function below\n",
                'expected_output' => '25 8',
                'hint' => 'Use base ** exponent inside the function.',
                'solution' => "def power(base, exponent=2):\n    print(base ** exponent)\n\npower(5)\npower(2, 3)",
            ],
            ['type' => 'summary', 'items' => [
                'Parameters are placeholders defined in the function; arguments are the real values passed in.',
                'Default parameter values are used when the caller doesn\'t supply that argument.',
                'Parameters with defaults must be listed after parameters without defaults.',
            ]],
        ],
        'l11' => [
            ['type' => 'paragraph', 'text' => "return sends a value back out of a function to whoever called it — very different from print(), which only displays something and gives the caller nothing to work with afterward."],
            ['type' => 'code', 'lang' => 'python', 'code' => "def add(a, b):\n    return a + b\n\nresult = add(3, 4)\nprint(result * 2)  # 14 — we can use the returned value further"],
            ['type' => 'warning', 'text' => "A function with no return statement returns None automatically. Trying to use that result — like result * 2 when result is None — raises a TypeError."],
            ['type' => 'paragraph', 'text' => "return also immediately exits the function — any code written after it inside that function never runs."],
            ['type' => 'exercise', 'id' => 'ex11',
                'title' => 'Return instead of print',
                'description' => 'Practice returning a value instead of printing inside the function.',
                'instructions' => 'Write a function is_even(n) that returns True if n is even, False otherwise. Then print(is_even(10)).',
                'starter_code' => "# Write your function below\n",
                'expected_output' => 'True',
                'hint' => 'return n % 2 == 0',
                'solution' => "def is_even(n):\n    return n % 2 == 0\n\nprint(is_even(10))",
            ],
            ['type' => 'summary', 'items' => [
                'return sends a value back to the caller; print() only displays it.',
                'A function without return implicitly returns None.',
                'return also immediately ends the function\'s execution.',
            ]],
        ],
        'l12' => [
            ['type' => 'paragraph', 'text' => "Scope determines where in your code a variable name is actually recognized. A variable created inside a function is local — it exists only while that function runs, and is invisible everywhere else."],
            ['type' => 'code', 'lang' => 'python', 'code' => "def set_score():\n    score = 100  # local to this function\n\nset_score()\nprint(score)  # NameError: score doesn't exist out here"],
            ['type' => 'paragraph', 'text' => "Variables defined outside any function, at the top level of your script, have global scope and are visible everywhere — including inside functions (for reading, though changing them requires the global keyword, which is rarely needed as a beginner)."],
            ['type' => 'tip', 'text' => 'Keeping variables local to the functions that need them (rather than relying on globals) makes code far easier to reason about — a function\'s behavior doesn\'t depend on hidden state elsewhere in the program.'],
            ['type' => 'exercise', 'id' => 'ex12',
                'title' => 'Spot the scope error',
                'description' => 'Fix code that tries to access a local variable from outside its function.',
                'instructions' => 'This code fails: def compute(): total = 10 + 5\\ncompute()\\nprint(total). Rewrite it so compute() returns total, and print the returned value instead.',
                'starter_code' => "def compute():\n    total = 10 + 5\n    # fix this function\n\n# fix this call\n",
                'expected_output' => '15',
                'hint' => 'Add return total inside the function, then print(compute()).',
                'solution' => "def compute():\n    total = 10 + 5\n    return total\n\nprint(compute())",
            ],
            ['type' => 'summary', 'items' => [
                'A local variable only exists inside the function where it was created.',
                'Global variables, defined at the top level, are visible everywhere.',
                'Returning a value is the standard way to get data out of a function\'s local scope.',
            ]],
        ],
        'l13' => [
            ['type' => 'paragraph', 'text' => "A list stores multiple values in a single ordered, changeable collection — one of the most-used data structures in everyday Python code."],
            ['type' => 'code', 'lang' => 'python', 'code' => "courses = [\"Python\", \"SQL\", \"Pandas\"]\nprint(courses[0])      # \"Python\" — indexing starts at 0\ncourses.append(\"Pipelines\")\nprint(len(courses))    # 4"],
            ['type' => 'table', 'headers' => ['Operation', 'Example'], 'rows' => [
                ['Access by index', 'courses[0]'],
                ['Add an item', 'courses.append(\"Pipelines\")'],
                ['Remove an item', 'courses.remove(\"SQL\")'],
                ['Check length', 'len(courses)'],
            ]],
            ['type' => 'warning', 'text' => "Indexing starts at 0, not 1 — courses[3] is the fourth item. Accessing an index that doesn't exist (like courses[10] on a 4-item list) raises an IndexError."],
            ['type' => 'exercise', 'id' => 'ex13',
                'title' => 'Build and modify a list',
                'description' => 'Practice creating and updating a list.',
                'instructions' => 'Create a list scores = [70, 85, 90]. Append 100 to it, then print the length of the list.',
                'starter_code' => "# Write your code below\n",
                'expected_output' => '4',
                'hint' => 'scores.append(100), then print(len(scores)).',
                'solution' => "scores = [70, 85, 90]\nscores.append(100)\nprint(len(scores))",
            ],
            ['type' => 'summary', 'items' => [
                'A list is an ordered, changeable collection that allows duplicates.',
                'Indexing starts at 0; out-of-range indexes raise an IndexError.',
                '.append() adds an item; .remove() deletes a specific value.',
            ]],
        ],
        'l14' => [
            ['type' => 'paragraph', 'text' => "A tuple looks like a list, but once created, it can\'t be changed — no adding, removing, or replacing items. That immutability is exactly the point: it signals \"this data shouldn't change.\""],
            ['type' => 'code', 'lang' => 'python', 'code' => "coordinates = (40.7, -74.0)\nprint(coordinates[0])   # 40.7\n\ncoordinates[0] = 41.0   # TypeError: tuples can't be modified"],
            ['type' => 'tip', 'text' => 'Tuples are a natural fit for fixed groupings that belong together and shouldn\'t drift apart — coordinates, RGB color values, or a function returning multiple related values.'],
            ['type' => 'exercise', 'id' => 'ex14',
                'title' => 'Unpack a tuple',
                'description' => 'Practice unpacking tuple values into separate variables.',
                'instructions' => 'Given point = (3, 7), unpack it into two variables x and y, then print them as "x=3, y=7".',
                'starter_code' => "point = (3, 7)\n# Write your code below\n",
                'expected_output' => 'x=3, y=7',
                'hint' => 'x, y = point unpacks both values at once.',
                'solution' => "point = (3, 7)\nx, y = point\nprint(f\"x={x}, y={y}\")",
            ],
            ['type' => 'summary', 'items' => [
                'A tuple is ordered like a list, but immutable — it can\'t be changed after creation.',
                'Tuples are well suited to fixed groupings of related values.',
                'Tuple unpacking lets you assign each value to its own variable in one line.',
            ]],
        ],
        'l15' => [
            ['type' => 'paragraph', 'text' => "A dictionary stores data as key-value pairs, letting you look up a value instantly by a meaningful name instead of a numeric position."],
            ['type' => 'code', 'lang' => 'python', 'code' => "student = {\"name\": \"Ali\", \"score\": 88}\nprint(student[\"name\"])   # \"Ali\"\n\nstudent[\"score\"] = 92    # update an existing key\nstudent[\"grade\"] = \"A\"   # add a new key"],
            ['type' => 'warning', 'text' => "Accessing a key that doesn't exist — student[\"age\"] when \"age\" was never set — raises a KeyError. Use student.get(\"age\") instead if a missing key should return None rather than crash."],
            ['type' => 'code', 'lang' => 'python', 'code' => "for key, value in student.items():\n    print(key, \"->\", value)"],
            ['type' => 'exercise', 'id' => 'ex15',
                'title' => 'Build a dictionary',
                'description' => 'Practice creating and reading from a dictionary.',
                'instructions' => 'Create a dictionary book = {"title": "Learn Python", "pages": 320}. Print the title, then print the number of pages plus 10.',
                'starter_code' => "# Write your code below\n",
                'expected_output' => "Learn Python\n330",
                'hint' => 'book["title"] and book["pages"] + 10',
                'solution' => "book = {\"title\": \"Learn Python\", \"pages\": 320}\nprint(book[\"title\"])\nprint(book[\"pages\"] + 10)",
            ],
            ['type' => 'summary', 'items' => [
                'A dictionary maps unique keys to values for fast, named lookups.',
                'Accessing a missing key with [] raises a KeyError; .get() returns None instead.',
                '.items() lets you loop over both keys and values together.',
            ]],
        ],
        'l16' => [
            ['type' => 'paragraph', 'text' => "A set stores only unique values with no guaranteed order — perfect for the exact situation where duplicates don't make sense and order doesn't matter."],
            ['type' => 'code', 'lang' => 'python', 'code' => "tags = {\"python\", \"sql\", \"python\", \"pandas\"}\nprint(tags)          # {'python', 'sql', 'pandas'} — the duplicate is gone\nprint(len(tags))     # 3"],
            ['type' => 'paragraph', 'text' => "Sets also support fast membership checks and set operations like union and intersection, which come up often when comparing two collections:"],
            ['type' => 'code', 'lang' => 'python', 'code' => "beginner_skills = {\"python\", \"sql\"}\nadvanced_skills = {\"sql\", \"pandas\", \"pipelines\"}\n\nprint(beginner_skills & advanced_skills)  # {'sql'} — the intersection"],
            ['type' => 'tip', 'text' => "\"in\" checks are typically much faster on a set than on a list, especially for large collections — one more reason to reach for a set when you only care about membership, not order."],
            ['type' => 'exercise', 'id' => 'ex16',
                'title' => 'Deduplicate a list',
                'description' => 'Use a set to remove duplicates from a list.',
                'instructions' => 'Given values = [1, 2, 2, 3, 3, 3], convert it to a set and print the number of unique values.',
                'starter_code' => "values = [1, 2, 2, 3, 3, 3]\n# Write your code below\n",
                'expected_output' => '3',
                'hint' => 'set(values) converts a list to a set; then use len().',
                'solution' => "values = [1, 2, 2, 3, 3, 3]\nunique_values = set(values)\nprint(len(unique_values))",
            ],
            ['type' => 'summary', 'items' => [
                'A set holds only unique values and has no guaranteed order.',
                'Set operations like & (intersection) and | (union) compare two sets directly.',
                'Membership checks (in) are generally faster on sets than on lists.',
            ]],
        ],
        'l17' => [
            ['type' => 'paragraph', 'text' => "Reading files is where Python programs stop working only with data you've typed directly into the code, and start working with real information stored on disk."],
            ['type' => 'code', 'lang' => 'python', 'code' => "file = open(\"notes.txt\", \"r\")\ncontent = file.read()\nfile.close()\nprint(content)"],
            ['type' => 'warning', 'text' => "Forgetting file.close() can leave a file locked or lead to data not being fully written. The with statement below handles closing automatically, even if an error occurs — which is why it's the standard, safer way to work with files."],
            ['type' => 'code', 'lang' => 'python', 'code' => "with open(\"notes.txt\", \"r\") as file:\n    content = file.read()\n# file is automatically closed here, even if an error happened above"],
            ['type' => 'tip', 'text' => 'file.readlines() gives you a list of lines instead of one big string — often more convenient when you need to process a file line by line.'],
            ['type' => 'summary', 'items' => [
                'open() gives access to a file; always close it when done, or use with to do that automatically.',
                'The with statement is the standard, safer pattern for file handling.',
                '.read() returns the whole file as one string; .readlines() returns a list of lines.',
            ]],
        ],
        'l18' => [
            ['type' => 'paragraph', 'text' => "CSV (comma-separated values) is one of the most common formats for tabular data — spreadsheets, database exports, and reports are all frequently shared this way. Python's built-in csv module reads them without needing any external library."],
            ['type' => 'code', 'lang' => 'python', 'code' => "import csv\n\nwith open(\"students.csv\", \"r\") as file:\n    reader = csv.reader(file)\n    for row in reader:\n        print(row)   # each row is a list of strings"],
            ['type' => 'paragraph', 'text' => "csv.DictReader is often more convenient — it reads each row as a dictionary keyed by the header row, so you access columns by name instead of a numeric position:"],
            ['type' => 'code', 'lang' => 'python', 'code' => "with open(\"students.csv\", \"r\") as file:\n    reader = csv.DictReader(file)\n    for row in reader:\n        print(row[\"name\"], row[\"score\"])"],
            ['type' => 'warning', 'text' => "Every value read from a CSV is a plain string, even numbers — row[\"score\"] + 5 raises a TypeError until you convert it with int(row[\"score\"]) or float(row[\"score\"])."],
            ['type' => 'summary', 'items' => [
                'csv.reader() reads each row as a plain list of strings.',
                'csv.DictReader() reads each row as a dictionary keyed by column name — often more readable.',
                'CSV values always arrive as strings and need explicit conversion for math.',
            ]],
        ],
        'l19' => [
            ['type' => 'paragraph', 'text' => "JSON (JavaScript Object Notation) is the standard format for structured, nested data — used constantly for API responses and configuration files. It maps naturally onto Python's dictionaries and lists."],
            ['type' => 'code', 'lang' => 'python', 'code' => "import json\n\nwith open(\"config.json\", \"r\") as file:\n    data = json.load(file)\n\nprint(data[\"course_name\"])"],
            ['type' => 'paragraph', 'text' => "If the JSON is already a Python string (rather than sitting in a file), json.loads() (with an \"s\" for \"string\") parses it the same way:"],
            ['type' => 'code', 'lang' => 'python', 'code' => "text = '{\"name\": \"Ali\", \"active\": true}'\ndata = json.loads(text)\nprint(data[\"name\"])   # Ali"],
            ['type' => 'tip', 'text' => "JSON's true/false and null become Python's True/False and None automatically once parsed — you don't need to convert them by hand."],
            ['type' => 'summary', 'items' => [
                'json.load() reads JSON from an open file; json.loads() parses a JSON string already in memory.',
                'Parsed JSON objects become Python dictionaries; JSON arrays become lists.',
                'JSON\'s true/false/null map automatically to Python\'s True/False/None.',
            ]],
        ],
        'l20' => [
            ['type' => 'paragraph', 'text' => "This lesson pulls together everything from this course — variables, control flow, functions, and data structures — into the kind of small, real data-processing task you'll do constantly as a data engineer: read raw data, clean it, and produce a summary."],
            ['type' => 'code', 'lang' => 'python', 'code' => "import csv\n\ntotal = 0\ncount = 0\n\nwith open(\"scores.csv\", \"r\") as file:\n    reader = csv.DictReader(file)\n    for row in reader:\n        total += int(row[\"score\"])\n        count += 1\n\naverage = total / count\nprint(f\"Average score: {average:.1f}\")"],
            ['type' => 'paragraph', 'text' => "Notice how this combines a for loop, a running total (a pattern from earlier lessons), a dictionary-per-row from CSV reading, and a type conversion — none of it is new, it's just composed together."],
            ['type' => 'tip', 'text' => 'Real data processing almost always follows this shape: loop through records, extract and convert what you need, accumulate or transform it, then report a result — you\'ll see this exact pattern again and again in the courses ahead.'],
            ['type' => 'exercise', 'id' => 'ex20',
                'title' => 'Filter and count',
                'description' => 'Combine a loop, a condition, and a counter.',
                'instructions' => 'Given scores = [55, 82, 91, 40, 76], count how many scores are 70 or above and print that count.',
                'starter_code' => "scores = [55, 82, 91, 40, 76]\ncount = 0\n# Write your loop below\n",
                'expected_output' => '3',
                'hint' => 'Loop through scores; if a score is >= 70, add 1 to count.',
                'solution' => "scores = [55, 82, 91, 40, 76]\ncount = 0\nfor score in scores:\n    if score >= 70:\n        count += 1\nprint(count)",
            ],
            ['type' => 'summary', 'items' => [
                'Real data processing typically combines loops, conditionals, and accumulation.',
                'Reading data (CSV/JSON), converting types, and computing a summary is a pattern you\'ll reuse constantly.',
                'This closes out Python Foundations — the next courses apply these exact building blocks to SQL, pandas, and real pipelines.',
            ]],
        ],

        // ── SQL Fundamentals ────────────────────────────────────────
        'sql-l1' => [
            ['type' => 'paragraph', 'text' => "A database is an organized collection of data stored so it can be reliably searched, filtered, and updated. Instead of scattering information across spreadsheets and files, a database keeps it in structured tables — and SQL (Structured Query Language) is how you talk to it."],
            ['type' => 'heading', 'text' => 'Tables, rows, and columns'],
            ['type' => 'list', 'items' => [
                'A table holds one kind of thing — a students table, an orders table, a products table.',
                'Each row is one record — one student, one order.',
                'Each column is one attribute of that record — a name, an email, a price.',
            ]],
            ['type' => 'tip', 'text' => 'Think of a table like a spreadsheet with strict rules: every row has the same columns, and every column has a defined type of data.'],
            ['type' => 'summary', 'items' => [
                'A database stores structured data in tables made of rows and columns.',
                'SQL is the language used to read from and write to that data.',
                'This structure is what makes filtering, joining, and aggregating data fast and reliable.',
            ]],
        ],
        'sql-l2' => [
            ['type' => 'paragraph', 'text' => 'Every SQL query that reads data starts with SELECT. It tells the database which columns you want, and FROM tells it which table to get them from.'],
            ['type' => 'code', 'lang' => 'sql', 'code' => "SELECT *\nFROM students;"],
            ['type' => 'paragraph', 'text' => "The * means \"every column.\" In practice, you'll usually want specific columns instead:"],
            ['type' => 'code', 'lang' => 'sql', 'code' => "SELECT nom, email\nFROM students;"],
            ['type' => 'tip', 'text' => "Naming exact columns instead of using * is faster and makes your intent clear to anyone reading the query later."],
            ['type' => 'exercise', 'id' => 'sql-ex2',
                'title' => 'Write your first SELECT',
                'description' => 'Practice selecting specific columns from a table.',
                'instructions' => 'Write a query that selects the titre and difficulte columns from a table named quizzes.',
                'starter_code' => "-- Write your query below\n",
                'expected_output' => 'A table showing only the titre and difficulte columns.',
                'hint' => 'SELECT column_one, column_two FROM table_name;',
                'solution' => "SELECT titre, difficulte\nFROM quizzes;",
            ],
            ['type' => 'summary', 'items' => [
                'SELECT chooses the columns; FROM chooses the table.',
                'Naming specific columns is clearer and faster than SELECT *.',
            ]],
        ],
        'sql-l3' => [
            ['type' => 'paragraph', 'text' => 'WHERE filters which rows come back, based on a condition. Without it, a query returns every row in the table.'],
            ['type' => 'code', 'lang' => 'sql', 'code' => "SELECT titre, difficulte\nFROM quizzes\nWHERE difficulte = 'Advanced';"],
            ['type' => 'table', 'headers' => ['Operator', 'Meaning'], 'rows' => [
                ['=', 'Equal to'],
                ['!= or <>', 'Not equal to'],
                ['>, <, >=, <=', 'Greater/less than (or equal)'],
                ['LIKE', 'Pattern match (with % as a wildcard)'],
                ['IN (...)', 'Matches any value in a list'],
            ]],
            ['type' => 'warning', 'text' => "Text values need quotes ('Advanced'); numbers don't (progres_pct > 50)."],
            ['type' => 'exercise', 'id' => 'sql-ex3',
                'title' => 'Filter with WHERE',
                'description' => 'Write a query that filters rows by a condition.',
                'instructions' => "Select the titre from quizzes where nb_questions is greater than 10.",
                'starter_code' => "-- Write your query below\n",
                'expected_output' => 'Only quizzes with more than 10 questions.',
                'hint' => 'WHERE nb_questions > 10',
                'solution' => "SELECT titre\nFROM quizzes\nWHERE nb_questions > 10;",
            ],
            ['type' => 'summary', 'items' => [
                'WHERE filters rows before they\'re returned.',
                'Text values are quoted; numbers are not.',
                'LIKE and IN give you flexible pattern and list matching.',
            ]],
        ],
        'sql-l4' => [
            ['type' => 'paragraph', 'text' => 'ORDER BY controls the order results come back in — ascending by default, or descending with DESC.'],
            ['type' => 'code', 'lang' => 'sql', 'code' => "SELECT titre, duree_min\nFROM quizzes\nORDER BY duree_min DESC;"],
            ['type' => 'tip', 'text' => 'You can sort by more than one column: ORDER BY stage_id, titre sorts by stage first, then alphabetically within each stage.'],
            ['type' => 'exercise', 'id' => 'sql-ex4',
                'title' => 'Sort your results',
                'description' => 'Combine WHERE and ORDER BY in one query.',
                'instructions' => "Select titre and difficulte from quizzes where difficulte = 'Beginner', sorted by titre alphabetically.",
                'starter_code' => "-- Write your query below\n",
                'expected_output' => 'Beginner quizzes, sorted A-Z by title.',
                'hint' => 'Add ORDER BY titre after your WHERE clause.',
                'solution' => "SELECT titre, difficulte\nFROM quizzes\nWHERE difficulte = 'Beginner'\nORDER BY titre;",
            ],
            ['type' => 'summary', 'items' => [
                'ORDER BY sorts results; ASC (default) or DESC.',
                'WHERE and ORDER BY can be combined in the same query, in that order.',
            ]],
        ],
        'sql-l5' => [
            ['type' => 'paragraph', 'text' => "Aggregate functions collapse many rows into a single summary value — how many, what total, what average."],
            ['type' => 'table', 'headers' => ['Function', 'Returns'], 'rows' => [
                ['COUNT(*)', 'Number of rows'],
                ['SUM(column)', 'Total of a numeric column'],
                ['AVG(column)', 'Average of a numeric column'],
                ['MIN(column) / MAX(column)', 'Smallest / largest value'],
            ]],
            ['type' => 'code', 'lang' => 'sql', 'code' => "SELECT COUNT(*) AS total_quizzes\nFROM quizzes;"],
            ['type' => 'tip', 'text' => 'AS renames the result column — without it, you\'d just see a column literally named COUNT(*).'],
            ['type' => 'exercise', 'id' => 'sql-ex5',
                'title' => 'Aggregate a column',
                'description' => 'Compute a single summary value.',
                'instructions' => 'Write a query that returns the average nb_questions across all quizzes, named avg_questions.',
                'starter_code' => "-- Write your query below\n",
                'expected_output' => 'One row, one number: the average.',
                'hint' => 'SELECT AVG(column) AS alias FROM table;',
                'solution' => "SELECT AVG(nb_questions) AS avg_questions\nFROM quizzes;",
            ],
            ['type' => 'summary', 'items' => [
                'Aggregate functions summarize many rows into one value.',
                'AS gives that summary column a readable name.',
            ]],
        ],
        'sql-l6' => [
            ['type' => 'paragraph', 'text' => "GROUP BY splits rows into buckets before aggregating — instead of one total for the whole table, you get one total per bucket."],
            ['type' => 'code', 'lang' => 'sql', 'code' => "SELECT stage_id, COUNT(*) AS quiz_count\nFROM quizzes\nGROUP BY stage_id;"],
            ['type' => 'paragraph', 'text' => "This returns one row per stage_id, each with its own count — instead of a single count for every quiz."],
            ['type' => 'warning', 'text' => "Every column in SELECT that isn't inside an aggregate function must also appear in GROUP BY, or the query is invalid."],
            ['type' => 'exercise', 'id' => 'sql-ex6',
                'title' => 'Group and count',
                'description' => 'Get a count per group instead of one grand total.',
                'instructions' => 'Write a query that returns difficulte and the count of quizzes for each difficulty level.',
                'starter_code' => "-- Write your query below\n",
                'expected_output' => 'One row per difficulty level, with its count.',
                'hint' => 'GROUP BY difficulte, and COUNT(*) in the SELECT.',
                'solution' => "SELECT difficulte, COUNT(*) AS total\nFROM quizzes\nGROUP BY difficulte;",
            ],
            ['type' => 'summary', 'items' => [
                'GROUP BY buckets rows before aggregate functions run on them.',
                'Every non-aggregated SELECT column must appear in GROUP BY.',
            ]],
        ],
        'sql-l7' => [
            ['type' => 'paragraph', 'text' => "HAVING filters groups after aggregation — the same way WHERE filters rows before it. You can't use WHERE to filter on an aggregate result; that's exactly what HAVING is for."],
            ['type' => 'code', 'lang' => 'sql', 'code' => "SELECT difficulte, COUNT(*) AS total\nFROM quizzes\nGROUP BY difficulte\nHAVING COUNT(*) > 3;"],
            ['type' => 'table', 'headers' => ['', 'WHERE', 'HAVING'], 'rows' => [
                ['Filters', 'Individual rows', 'Grouped results'],
                ['Runs', 'Before grouping', 'After grouping'],
                ['Can use aggregates?', 'No', 'Yes'],
            ]],
            ['type' => 'summary', 'items' => [
                'WHERE filters rows before grouping; HAVING filters groups after.',
                'Use HAVING whenever your filter condition involves an aggregate like COUNT or AVG.',
            ]],
        ],
        'sql-l8' => [
            ['type' => 'paragraph', 'text' => 'Real data is split across multiple tables to avoid repeating information — a joins clause is how you bring related tables back together in a single query.'],
            ['type' => 'list', 'items' => [
                'INNER JOIN — only rows that match in both tables',
                'LEFT JOIN — every row from the left table, matched data where it exists',
                '(RIGHT JOIN and FULL JOIN exist too, but INNER and LEFT cover the vast majority of real queries)',
            ]],
            ['type' => 'tip', 'text' => 'A join always needs an ON clause telling SQL which columns connect the two tables — usually a shared ID.'],
            ['type' => 'summary', 'items' => [
                'Joins combine rows from two tables based on a matching column.',
                'INNER JOIN keeps only matches; LEFT JOIN keeps everything from the left table.',
            ]],
        ],
        'sql-l9' => [
            ['type' => 'paragraph', 'text' => 'INNER JOIN returns only the rows where the join condition matches in both tables.'],
            ['type' => 'code', 'lang' => 'sql', 'code' => "SELECT quizzes.titre, stages.titre AS stage_name\nFROM quizzes\nINNER JOIN stages ON quizzes.stage_id = stages.id;"],
            ['type' => 'paragraph', 'text' => "This returns every quiz alongside the name of the stage it belongs to — quizzes with no matching stage_id simply don't appear."],
            ['type' => 'exercise', 'id' => 'sql-ex9',
                'title' => 'Join two tables',
                'description' => 'Combine data from quizzes and stages.',
                'instructions' => 'Write an INNER JOIN between quizzes and stages on stage_id, selecting quizzes.titre and stages.titre.',
                'starter_code' => "-- Write your query below\n",
                'expected_output' => 'Each quiz title paired with its stage name.',
                'hint' => 'INNER JOIN stages ON quizzes.stage_id = stages.id',
                'solution' => "SELECT quizzes.titre, stages.titre\nFROM quizzes\nINNER JOIN stages ON quizzes.stage_id = stages.id;",
            ],
            ['type' => 'summary', 'items' => [
                'INNER JOIN keeps only rows with a match on both sides.',
                'The ON clause defines what "matching" means.',
            ]],
        ],
        'sql-l10' => [
            ['type' => 'paragraph', 'text' => "LEFT JOIN keeps every row from the left (first) table, whether or not it has a match — unmatched columns from the right table come back as NULL."],
            ['type' => 'code', 'lang' => 'sql', 'code' => "SELECT stages.titre, quizzes.titre AS quiz_title\nFROM stages\nLEFT JOIN quizzes ON quizzes.stage_id = stages.id;"],
            ['type' => 'paragraph', 'text' => "This lists every stage — even one with zero quizzes yet — with quiz_title showing NULL where there's nothing to match."],
            ['type' => 'warning', 'text' => "If you use LEFT JOIN but then filter on a right-table column with WHERE, you can accidentally turn it back into an INNER JOIN — check your NULL handling."],
            ['type' => 'summary', 'items' => [
                'LEFT JOIN never drops rows from the left table.',
                'Unmatched right-table columns come back as NULL, not missing rows.',
            ]],
        ],
        'sql-l11' => [
            ['type' => 'paragraph', 'text' => "Real questions often need more than two tables. You can chain multiple joins in a single query, one after another."],
            ['type' => 'code', 'lang' => 'sql', 'code' => "SELECT eleves.nom, quizzes.titre, stages.titre AS stage_name\nFROM user_quiz_attempts\nINNER JOIN eleves ON user_quiz_attempts.user_id = eleves.id\nINNER JOIN quizzes ON user_quiz_attempts.quiz_id = quizzes.id\nINNER JOIN stages ON quizzes.stage_id = stages.id;"],
            ['type' => 'tip', 'text' => 'Give each join its own line — it makes the chain of relationships far easier to read and debug than one long line.'],
            ['type' => 'summary', 'items' => [
                'Joins can be chained to pull data across three or more related tables.',
                'One join per line keeps a multi-table query readable.',
            ]],
        ],
        'sql-l12' => [
            ['type' => 'paragraph', 'text' => "A subquery is a query nested inside another one — useful when a filter depends on a value you need to calculate first."],
            ['type' => 'code', 'lang' => 'sql', 'code' => "SELECT titre\nFROM quizzes\nWHERE nb_questions > (\n    SELECT AVG(nb_questions) FROM quizzes\n);"],
            ['type' => 'paragraph', 'text' => "The inner query calculates the average; the outer query uses that single number as its filter — all in one statement."],
            ['type' => 'tip', 'text' => 'A subquery that returns a single value can be used almost anywhere a literal number or string would go.'],
            ['type' => 'summary', 'items' => [
                'A subquery is a complete query nested inside another one.',
                'It\'s especially useful when a filter depends on a computed value.',
            ]],
        ],
        'sql-l13' => [
            ['type' => 'paragraph', 'text' => "A Common Table Expression (CTE) names a subquery upfront with WITH, so the main query can read cleanly, especially once a question needs several steps."],
            ['type' => 'code', 'lang' => 'sql', 'code' => "WITH quiz_averages AS (\n    SELECT stage_id, AVG(nb_questions) AS avg_q\n    FROM quizzes\n    GROUP BY stage_id\n)\nSELECT stages.titre, quiz_averages.avg_q\nFROM quiz_averages\nINNER JOIN stages ON stages.id = quiz_averages.stage_id;"],
            ['type' => 'tip', 'text' => 'Think of a CTE as a temporary, named table that only exists for the duration of that one query.'],
            ['type' => 'summary', 'items' => [
                'WITH defines a CTE — a named, reusable subquery.',
                'CTEs make multi-step logic far more readable than deeply nested subqueries.',
            ]],
        ],
        'sql-l14' => [
            ['type' => 'paragraph', 'text' => "SQL that works isn't the same as SQL that's easy to maintain. A few small habits make a big difference once queries get longer than a few lines."],
            ['type' => 'list', 'items' => [
                'Write keywords in UPPERCASE (SELECT, FROM, WHERE) to separate them visually from your data',
                'Put each clause (SELECT, FROM, WHERE, JOIN, GROUP BY) on its own line',
                'Always alias long or repeated table names for readability',
                'Comment on any WHERE condition whose reason isn\'t obvious',
            ]],
            ['type' => 'summary', 'items' => [
                'Consistent formatting makes a query far easier to debug later — including by you.',
                'A query someone else can read quickly is a query they can trust and reuse.',
            ]],
        ],

        // ── Data Cleaning with Pandas ────────────────────────────────
        'pd-l1' => [
            ['type' => 'paragraph', 'text' => "pandas is Python's core library for working with tabular data — the same kind of rows-and-columns data you'd see in a spreadsheet or a database table. Its central object is the DataFrame."],
            ['type' => 'code', 'lang' => 'python', 'code' => "import pandas as pd\n\ndata = {\"name\": [\"Ali\", \"Sara\"], \"score\": [88, 95]}\ndf = pd.DataFrame(data)\nprint(df)"],
            ['type' => 'tip', 'text' => 'pd is the near-universal convention for importing pandas — you\'ll see it in almost every real-world script.'],
            ['type' => 'summary', 'items' => [
                'pandas represents tabular data as a DataFrame — rows and columns, like a spreadsheet.',
                'import pandas as pd is the standard way it\'s imported everywhere.',
            ]],
        ],
        'pd-l2' => [
            ['type' => 'paragraph', 'text' => 'Real data almost always starts life in a file. read_csv() is the most common way to load it into a DataFrame.'],
            ['type' => 'code', 'lang' => 'python', 'code' => "import pandas as pd\n\ndf = pd.read_csv(\"students.csv\")\nprint(df.head())"],
            ['type' => 'paragraph', 'text' => ".head() shows just the first 5 rows by default — a quick way to sanity-check that the file loaded the way you expected."],
            ['type' => 'warning', 'text' => "read_csv() assumes commas separate values by default. A file that actually uses semicolons or tabs needs sep=\";\" or sep=\"\\t\"."],
            ['type' => 'exercise', 'id' => 'pd-ex2',
                'title' => 'Load and preview a CSV',
                'description' => 'Practice loading a file and checking its shape.',
                'instructions' => 'Load a file named "orders.csv" into a DataFrame called df, then print the first 5 rows.',
                'starter_code' => "import pandas as pd\n\n# Load the file below\n",
                'expected_output' => 'The first 5 rows of orders.csv.',
                'hint' => 'pd.read_csv("orders.csv") returns a DataFrame — assign it to df, then call df.head().',
                'solution' => "import pandas as pd\n\ndf = pd.read_csv(\"orders.csv\")\nprint(df.head())",
            ],
            ['type' => 'summary', 'items' => [
                'read_csv() loads a CSV file into a DataFrame.',
                '.head() previews the first rows to sanity-check the load.',
            ]],
        ],
        'pd-l3' => [
            ['type' => 'paragraph', 'text' => "Before cleaning anything, you need to understand what you're working with — how many rows, what columns exist, and what type each one is."],
            ['type' => 'table', 'headers' => ['Method', 'Shows'], 'rows' => [
                ['df.shape', '(rows, columns) as a tuple'],
                ['df.columns', 'The list of column names'],
                ['df.info()', 'Column types and non-null counts'],
                ['df.describe()', 'Summary statistics for numeric columns'],
            ]],
            ['type' => 'code', 'lang' => 'python', 'code' => "print(df.shape)\nprint(df.info())"],
            ['type' => 'tip', 'text' => 'Always run df.info() right after loading a new file — it\'s the fastest way to spot missing values and wrong data types before they cause problems.'],
            ['type' => 'summary', 'items' => [
                '.shape, .columns, .info(), and .describe() are your first stops with any new dataset.',
                'Understanding a dataset\'s shape and types comes before any cleaning.',
            ]],
        ],
        'pd-l4' => [
            ['type' => 'paragraph', 'text' => 'Missing data shows up as NaN in pandas. Before deciding what to do about it, you need to find out where it actually is.'],
            ['type' => 'code', 'lang' => 'python', 'code' => "print(df.isna().sum())"],
            ['type' => 'paragraph', 'text' => ".isna() marks every cell True/False for missing, and .sum() adds those up per column — giving you a missing-value count for the whole DataFrame at a glance."],
            ['type' => 'exercise', 'id' => 'pd-ex4',
                'title' => 'Count missing values',
                'description' => 'Find out how much data is missing, column by column.',
                'instructions' => 'Given a DataFrame df, print the count of missing values in each column.',
                'starter_code' => "# Write your code below\n",
                'expected_output' => 'A count of missing values per column.',
                'hint' => 'df.isna().sum()',
                'solution' => "print(df.isna().sum())",
            ],
            ['type' => 'summary', 'items' => [
                'Missing values appear as NaN in pandas.',
                'df.isna().sum() shows exactly how much is missing, per column.',
            ]],
        ],
        'pd-l5' => [
            ['type' => 'paragraph', 'text' => "Once you know where missing values are, you have two main options: drop them, or fill them in with a reasonable value."],
            ['type' => 'code', 'lang' => 'python', 'code' => "# Drop rows with any missing values\ndf_clean = df.dropna()\n\n# Or fill missing values with something specific\ndf[\"score\"] = df[\"score\"].fillna(df[\"score\"].mean())"],
            ['type' => 'warning', 'text' => "dropna() silently deletes rows — always check df.shape before and after to know exactly how much data you lost."],
            ['type' => 'tip', 'text' => 'Filling with the column mean/median is common for numeric data; for categories, filling with the most frequent value or a clear label like "Unknown" often makes more sense.'],
            ['type' => 'summary', 'items' => [
                'dropna() removes rows with missing values; fillna() replaces them instead.',
                'The right choice depends on how much data you can afford to lose.',
            ]],
        ],
        'pd-l6' => [
            ['type' => 'paragraph', 'text' => 'Duplicate rows quietly skew counts, sums, and averages. pandas makes them easy to find and remove.'],
            ['type' => 'code', 'lang' => 'python', 'code' => "print(df.duplicated().sum())\n\ndf_clean = df.drop_duplicates()"],
            ['type' => 'tip', 'text' => 'You can check duplicates based on specific columns only — df.duplicated(subset=["email"]) — useful when two rows differ slightly but really represent the same record.'],
            ['type' => 'summary', 'items' => [
                '.duplicated() flags exact repeat rows; .drop_duplicates() removes them.',
                'subset= lets you define "duplicate" based on specific columns.',
            ]],
        ],
        'pd-l7' => [
            ['type' => 'paragraph', 'text' => 'Real datasets often have more columns than you need, or names that don\'t match your project\'s conventions. Both are easy to fix.'],
            ['type' => 'code', 'lang' => 'python', 'code' => "df_subset = df[[\"nom\", \"email\"]]\n\ndf = df.rename(columns={\"nom\": \"name\"})"],
            ['type' => 'tip', 'text' => 'rename() returns a new DataFrame by default — reassign it back to df (or use inplace=True) or your change won\'t stick.'],
            ['type' => 'summary', 'items' => [
                'Double brackets df[[...]] select a subset of columns as a DataFrame.',
                'rename(columns={...}) relabels columns without touching the data itself.',
            ]],
        ],
        'pd-l8' => [
            ['type' => 'paragraph', 'text' => "Filtering rows in pandas uses a boolean condition inside square brackets — the same idea as SQL's WHERE, expressed in Python."],
            ['type' => 'code', 'lang' => 'python', 'code' => "high_scorers = df[df[\"score\"] > 90]"],
            ['type' => 'paragraph', 'text' => "df[\"score\"] > 90 produces a column of True/False values; passing that back into df[...] keeps only the rows where it's True."],
            ['type' => 'exercise', 'id' => 'pd-ex8',
                'title' => 'Filter rows by condition',
                'description' => 'Select rows matching a condition.',
                'instructions' => 'Given a DataFrame df with a column "difficulte", create a new DataFrame beginner_quizzes containing only rows where difficulte equals "Beginner".',
                'starter_code' => "# Write your code below\n",
                'expected_output' => 'A DataFrame with only Beginner-difficulty rows.',
                'hint' => 'df[df["difficulte"] == "Beginner"]',
                'solution' => "beginner_quizzes = df[df[\"difficulte\"] == \"Beginner\"]",
            ],
            ['type' => 'summary', 'items' => [
                'A boolean condition inside df[...] filters rows.',
                'Combine conditions with & (and) / | (or), each wrapped in parentheses.',
            ]],
        ],
        'pd-l9' => [
            ['type' => 'paragraph', 'text' => "New columns are usually built from existing ones — a calculation, a category, or a flag derived from other data."],
            ['type' => 'code', 'lang' => 'python', 'code' => "df[\"score_pct\"] = df[\"score\"] / df[\"max_score\"] * 100\ndf[\"passed\"] = df[\"score_pct\"] >= 60"],
            ['type' => 'tip', 'text' => "Operations on whole columns run on every row at once — no loop needed. This is one of pandas' biggest advantages over plain Python."],
            ['type' => 'summary', 'items' => [
                'Assigning to a new column name creates it: df["new_col"] = ...',
                'Column-wide math and comparisons apply to every row automatically.',
            ]],
        ],

        // ── Building Data Pipelines ──────────────────────────────────
        'dp-l1' => [
            ['type' => 'paragraph', 'text' => "A data pipeline is a repeatable process that moves data from where it's produced to where it's needed — automatically, and the same way every time. Instead of manually re-running a script whenever new data shows up, a pipeline does it for you."],
            ['type' => 'list', 'items' => [
                'A source — where the raw data comes from (an API, a database, a file drop)',
                'A process — what happens to the data along the way',
                'A destination — where the finished data ends up, ready to be used',
            ]],
            ['type' => 'tip', 'text' => 'Everything you\'ve learned in Python Foundations, SQL, and pandas comes together here — a pipeline is really just those skills, automated and made reliable.'],
            ['type' => 'summary', 'items' => [
                'A pipeline moves data from a source to a destination, automatically and repeatably.',
                'It\'s built from three parts: source, process, destination.',
            ]],
        ],
        'dp-l2' => [
            ['type' => 'paragraph', 'text' => 'ETL — Extract, Transform, Load — is the classic pattern almost every data pipeline follows, in that order.'],
            ['type' => 'table', 'headers' => ['Stage', 'What happens'], 'rows' => [
                ['Extract', 'Pull raw data from the source'],
                ['Transform', 'Clean, reshape, and validate it'],
                ['Load', 'Write the finished data to its destination'],
            ]],
            ['type' => 'tip', 'text' => 'Keeping these stages separate — rather than one giant function — makes a pipeline far easier to test and debug when something breaks.'],
            ['type' => 'summary', 'items' => [
                'ETL breaks a pipeline into three clear stages: Extract, Transform, Load.',
                'Separating the stages makes each one independently testable.',
            ]],
        ],
        'dp-l3' => [
            ['type' => 'paragraph', 'text' => "Every pipeline needs to know exactly where data comes from and where it's going. Both can take many forms."],
            ['type' => 'list', 'items' => [
                'Sources: a CSV file drop, a REST API, a production database, a message queue',
                'Destinations: a data warehouse, an analytics database, another API, a file for another team',
            ]],
            ['type' => 'warning', 'text' => "A source you don't control (like a third-party API) can change format without warning — a pipeline that assumes it never will is a pipeline waiting to break."],
            ['type' => 'summary', 'items' => [
                'Sources and destinations can be files, APIs, databases, or queues.',
                'External sources are the least predictable part of a pipeline — plan for change.',
            ]],
        ],
        'dp-l4' => [
            ['type' => 'paragraph', 'text' => "Extracting data reliably means more than just \"read the file.\" It means handling the case where the file is missing, empty, or in the wrong format."],
            ['type' => 'code', 'lang' => 'python', 'code' => "import pandas as pd\n\ntry:\n    df = pd.read_csv(\"daily_orders.csv\")\nexcept FileNotFoundError:\n    print(\"No file found for today — skipping this run.\")\n    df = None"],
            ['type' => 'tip', 'text' => 'A pipeline that crashes loudly on a bad extract is far better than one that silently continues with corrupted or empty data.'],
            ['type' => 'summary', 'items' => [
                'Reliable extraction anticipates failure — missing files, empty files, wrong formats.',
                'try/except lets a pipeline fail safely instead of crashing the whole process.',
            ]],
        ],
        'dp-l5' => [
            ['type' => 'paragraph', 'text' => "Transforming data safely means never assuming the input looks exactly the way you expect. Check before you change."],
            ['type' => 'code', 'lang' => 'python', 'code' => "required_columns = [\"order_id\", \"amount\", \"date\"]\nmissing = [c for c in required_columns if c not in df.columns]\n\nif missing:\n    raise ValueError(f\"Missing expected columns: {missing}\")"],
            ['type' => 'tip', 'text' => 'Failing immediately with a clear error is much easier to debug than a transform that silently produces wrong numbers three steps later.'],
            ['type' => 'summary', 'items' => [
                'Check that input data has the shape you expect before transforming it.',
                'A clear, early error beats a silent, wrong result.',
            ]],
        ],
        'dp-l6' => [
            ['type' => 'paragraph', 'text' => 'Validation is a checkpoint: before data moves to the next stage, confirm it actually makes sense.'],
            ['type' => 'code', 'lang' => 'python', 'code' => "assert df[\"amount\"].min() >= 0, \"Found a negative order amount\"\nassert df[\"date\"].notna().all(), \"Found a missing date\""],
            ['type' => 'list', 'items' => [
                'Are required columns present?',
                'Are value ranges realistic (no negative prices, no future birthdates)?',
                'Is the row count in a sane ballpark compared to a typical run?',
            ]],
            ['type' => 'summary', 'items' => [
                'Validation catches bad data before it reaches its destination.',
                'A handful of well-chosen assertions can catch most real-world data problems.',
            ]],
        ],
        'dp-l7' => [
            ['type' => 'paragraph', 'text' => "Loading is writing the finished data to its destination — often a database table, sometimes another file or an API."],
            ['type' => 'code', 'lang' => 'python', 'code' => "df.to_csv(\"cleaned_orders.csv\", index=False)"],
            ['type' => 'tip', 'text' => 'index=False skips writing pandas\' internal row numbers as a column — almost always what you want when saving a clean output file.'],
            ['type' => 'summary', 'items' => [
                'Loading writes transformed data to its final destination.',
                'The destination format depends entirely on who or what consumes the data next.',
            ]],
        ],
        'dp-l8' => [
            ['type' => 'paragraph', 'text' => "A pipeline that only runs when someone remembers to click a button isn't really automated. Scheduling is what makes it truly hands-off."],
            ['type' => 'code', 'lang' => 'text', 'code' => "# Example cron schedule: run every day at 2:00 AM\n0 2 * * * python /path/to/pipeline.py"],
            ['type' => 'paragraph', 'text' => "This is a cron expression — a common way to schedule scripts to run automatically on Linux-based servers, without any manual step."],
            ['type' => 'summary', 'items' => [
                'Scheduling turns a script into a truly automated pipeline.',
                'cron is a widely-used way to run a script on a fixed schedule.',
            ]],
        ],
        'dp-l9' => [
            ['type' => 'paragraph', 'text' => "Pipelines fail — a source goes down, a file is malformed, a network call times out. The difference between a fragile pipeline and a reliable one is how it handles that moment."],
            ['type' => 'list', 'items' => [
                'Log what happened, with enough detail to diagnose it later',
                'Fail loudly rather than silently continuing with bad or partial data',
                'Where possible, retry transient failures (a timed-out network call) before giving up',
                'Alert a human when a failure needs attention',
            ]],
            ['type' => 'warning', 'text' => "The most dangerous kind of pipeline failure isn't a crash — it's one that keeps running and silently produces wrong data that nobody notices."],
            ['type' => 'summary', 'items' => [
                'A production pipeline needs logging, clear failure states, and alerting.',
                'Silent, wrong output is worse than a loud crash.',
            ]],
        ],

        // ── Statistics for ML ────────────────────────────────────────
        'st-l1' => [
            ['type' => 'paragraph', 'text' => "Before a machine learning model can find patterns in data, you need a way to describe that data in the first place. Mean, median, and mode are the three most basic ways to answer a simple question: \"where's the center of this data?\" — and each answers it a little differently."],
            ['type' => 'heading', 'text' => 'Mean: the average'],
            ['type' => 'paragraph', 'text' => "The mean is the sum of all values divided by how many there are. It's what most people mean by \"average.\""],
            ['type' => 'code', 'lang' => 'python', 'code' => "scores = [72, 85, 90, 88, 76]\nmean = sum(scores) / len(scores)\nprint(mean)  # 82.2"],
            ['type' => 'heading', 'text' => 'Median: the middle value'],
            ['type' => 'paragraph', 'text' => "The median is the middle value when everything is sorted. If there's an even number of values, it's the average of the two middle ones. Unlike the mean, the median isn't dragged around by extreme values."],
            ['type' => 'code', 'lang' => 'python', 'code' => "sorted_scores = sorted(scores)  # [72, 76, 85, 88, 90]\nmedian = sorted_scores[2]        # 85 (the middle value)"],
            ['type' => 'heading', 'text' => 'Mode: the most common value'],
            ['type' => 'paragraph', 'text' => "The mode is simply whichever value appears most often. It's most useful for categorical data — the most common product ordered, the most common browser used — rather than continuous numbers."],
            ['type' => 'warning', 'text' => "A single very large or very small value (an outlier) can pull the mean far from where most of the data actually sits. If a dataset has extreme outliers, the median usually represents \"typical\" better than the mean does."],
            ['type' => 'tip', 'text' => "A quick way to sanity-check outliers: if the mean and median are very different, that's a signal something unusual is happening in the data."],
            ['type' => 'exercise', 'id' => 'st-ex1a',
                'title' => 'Compute the mean',
                'description' => 'Calculate the mean of a small dataset.',
                'instructions' => 'Given quiz_scores = [60, 75, 80, 95, 100], calculate and print the mean.',
                'starter_code' => "quiz_scores = [60, 75, 80, 95, 100]\n# Write your code below\n",
                'expected_output' => '82.0',
                'hint' => 'sum(quiz_scores) / len(quiz_scores)',
                'solution' => "quiz_scores = [60, 75, 80, 95, 100]\nmean = sum(quiz_scores) / len(quiz_scores)\nprint(mean)",
            ],
            ['type' => 'exercise', 'id' => 'st-ex1b',
                'title' => 'Find the median',
                'description' => 'Find the middle value of a sorted dataset.',
                'instructions' => 'Given the same quiz_scores list, sort it and print the median (the middle value).',
                'starter_code' => "quiz_scores = [60, 75, 80, 95, 100]\n# Write your code below\n",
                'expected_output' => '80',
                'hint' => 'sorted(quiz_scores) gives you an ordered list; with 5 values, the middle one is at index 2.',
                'solution' => "quiz_scores = [60, 75, 80, 95, 100]\nsorted_scores = sorted(quiz_scores)\nmedian = sorted_scores[2]\nprint(median)",
            ],
            ['type' => 'summary', 'items' => [
                'Mean is the sum divided by the count — sensitive to outliers.',
                'Median is the middle value — resistant to outliers.',
                'Mode is the most frequent value — most useful for categories.',
                'When mean and median disagree strongly, suspect outliers in the data.',
            ]],
        ],
        'st-l2' => [
            ['type' => 'paragraph', 'text' => "Knowing the center of your data (the mean) only tells half the story. Variance and standard deviation tell you the other half: how spread out the data actually is around that center."],
            ['type' => 'paragraph', 'text' => "Two datasets can have the exact same mean but look completely different — one tightly clustered, one wildly scattered. Variance is what captures that difference."],
            ['type' => 'code', 'lang' => 'python', 'code' => "scores = [72, 85, 90, 88, 76]\nmean = sum(scores) / len(scores)\n\nsquared_diffs = [(x - mean) ** 2 for x in scores]\nvariance = sum(squared_diffs) / len(squared_diffs)\nprint(variance)"],
            ['type' => 'paragraph', 'text' => "Standard deviation is just the square root of variance — and it's used far more often in practice, because it's back in the same units as the original data (variance is in squared units, which is hard to interpret intuitively)."],
            ['type' => 'code', 'lang' => 'python', 'code' => "import math\nstd_dev = math.sqrt(variance)\nprint(std_dev)"],
            ['type' => 'tip', 'text' => 'A small standard deviation means values cluster tightly around the mean; a large one means they\'re spread widely. This single number is one of the fastest ways to understand how "noisy" a feature is before feeding it into a model.'],
            ['type' => 'exercise', 'id' => 'st-ex2',
                'title' => 'Compute standard deviation',
                'description' => 'Measure how spread out a dataset is.',
                'instructions' => 'Given values = [10, 12, 23, 23, 16, 23, 21, 16], compute the mean, then the variance, then the standard deviation.',
                'starter_code' => "import math\nvalues = [10, 12, 23, 23, 16, 23, 21, 16]\n# Write your code below\n",
                'expected_output' => 'Approximately 4.9',
                'hint' => 'mean -> squared differences -> average them for variance -> square root for standard deviation.',
                'solution' => "import math\nvalues = [10, 12, 23, 23, 16, 23, 21, 16]\nmean = sum(values) / len(values)\nvariance = sum((x - mean) ** 2 for x in values) / len(values)\nstd_dev = math.sqrt(variance)\nprint(std_dev)",
            ],
            ['type' => 'summary', 'items' => [
                'Variance measures how spread out data is around the mean.',
                'Standard deviation is the square root of variance, in the same units as the data.',
                'Two datasets can share a mean but have very different spreads.',
            ]],
        ],
        'st-l3' => [
            ['type' => 'paragraph', 'text' => "A distribution describes the overall shape of a dataset — not just its center or spread, but how values are arranged across the whole range. A histogram is the most common way to see that shape."],
            ['type' => 'paragraph', 'text' => "A histogram groups values into buckets (called bins) and shows how many values fall into each one as a bar. Instead of scrolling through thousands of raw numbers, you see the overall shape at a glance."],
            ['type' => 'list', 'items' => [
                'A symmetric, bell-shaped distribution is roughly balanced around its center',
                'A skewed distribution has a longer tail on one side — like income data, which is usually skewed by a few very high earners',
                'A bimodal distribution has two separate peaks — often a sign the data actually contains two different groups mixed together',
            ]],
            ['type' => 'tip', 'text' => "Always look at a histogram of a new feature before modeling with it. A shape you didn't expect often reveals a data quality issue or a genuinely important pattern."],
            ['type' => 'summary', 'items' => [
                'A histogram shows the overall shape of a dataset by grouping values into bins.',
                'Shape reveals things a single number like the mean can\'t — skew, multiple groups, outliers.',
                'Checking a distribution\'s shape is a standard early step before modeling.',
            ]],
        ],
        'st-l4' => [
            ['type' => 'paragraph', 'text' => "Probability measures how likely something is to happen, on a scale from 0 (impossible) to 1 (certain). It's the mathematical foundation underneath how classification models make decisions — a model doesn't just say \"yes\" or \"no,\" it estimates a probability and picks the more likely outcome."],
            ['type' => 'code', 'lang' => 'text', 'code' => "P(event) = (number of favorable outcomes) / (total number of possible outcomes)"],
            ['type' => 'paragraph', 'text' => "For example, if 3 out of 10 students in a dataset failed a quiz, the probability of a randomly chosen student having failed is 3/10 = 0.3, or 30%."],
            ['type' => 'tip', 'text' => 'When a model says "85% confident this is spam," that 0.85 is a probability estimate — the exact same concept you\'re learning here, just produced by a trained model instead of a simple count.'],
            ['type' => 'summary', 'items' => [
                'Probability is a number between 0 and 1 describing how likely an event is.',
                'It\'s the mathematical language behind every classification model\'s confidence score.',
            ]],
        ],
        'st-l5' => [
            ['type' => 'paragraph', 'text' => "Conditional probability answers a more specific question: given that we already know something happened, how likely is a related event? It's written P(A|B) — \"the probability of A, given B.\""],
            ['type' => 'paragraph', 'text' => "For example: the probability a random student passes a quiz might be 70%. But the probability a student passes given they completed all the practice labs might be much higher — say 90%. That extra information changes the estimate."],
            ['type' => 'code', 'lang' => 'text', 'code' => "P(passed | completed labs) = P(passed AND completed labs) / P(completed labs)"],
            ['type' => 'warning', 'text' => "P(A|B) is not the same as P(B|A). The probability it rained given the ground is wet is very different from the probability the ground is wet given it rained. Mixing these up is one of the most common statistical mistakes."],
            ['type' => 'tip', 'text' => "This exact idea — updating a probability once you have more information — is the foundation of an entire family of ML algorithms called Naive Bayes classifiers."],
            ['type' => 'summary', 'items' => [
                'Conditional probability updates a probability estimate based on known information.',
                'P(A|B) and P(B|A) are generally different — don\'t confuse the direction.',
            ]],
        ],
        'st-l6' => [
            ['type' => 'paragraph', 'text' => "The normal distribution — the classic symmetric \"bell curve\" — shows up constantly in nature and in data: heights, measurement errors, test scores, and much more all tend to cluster this way."],
            ['type' => 'paragraph', 'text' => "It's defined by just two numbers: the mean (where the peak sits) and the standard deviation (how wide the curve is). A huge portion of statistics — and many ML techniques — assume data is at least roughly normal, which is why recognizing it matters."],
            ['type' => 'list', 'items' => [
                'About 68% of values fall within 1 standard deviation of the mean',
                'About 95% fall within 2 standard deviations',
                'About 99.7% fall within 3 standard deviations',
            ]],
            ['type' => 'tip', 'text' => 'This is often called the "68-95-99.7 rule" — a fast way to estimate how unusual a given value is, just from the mean and standard deviation, without any complex calculation.'],
            ['type' => 'summary', 'items' => [
                'The normal distribution is a symmetric bell curve defined by mean and standard deviation.',
                'The 68-95-99.7 rule estimates how much data falls within 1, 2, and 3 standard deviations.',
                'Many statistical and ML methods assume data is roughly normal.',
            ]],
        ],
        'st-l7' => [
            ['type' => 'paragraph', 'text' => "Correlation measures how strongly two variables move together — but it never proves that one causes the other. This distinction matters enormously once you start interpreting a model's results."],
            ['type' => 'paragraph', 'text' => "Correlation ranges from -1 to 1: close to 1 means they rise together, close to -1 means one rises as the other falls, and close to 0 means little relationship at all."],
            ['type' => 'warning', 'text' => "Ice cream sales and drowning incidents are strongly correlated — but ice cream doesn't cause drowning. Both simply rise in summer. This is the single most common trap in interpreting data: mistaking a shared cause for a direct one."],
            ['type' => 'tip', 'text' => 'Whenever you find a strong correlation, ask: is there a third factor that could explain both? That question alone catches most spurious correlations.'],
            ['type' => 'summary', 'items' => [
                'Correlation measures how strongly two variables move together, from -1 to 1.',
                'Correlation never proves causation on its own.',
                'A hidden third factor can explain a correlation without either variable causing the other.',
            ]],
        ],
        'st-l8' => [
            ['type' => 'paragraph', 'text' => "You almost never have data on an entire population — instead, you work with a sample, a smaller subset meant to represent the whole. How that sample was collected determines whether your conclusions actually generalize."],
            ['type' => 'paragraph', 'text' => "Bias creeps in whenever a sample systematically favors certain outcomes over others — not randomly, but in a consistent, misleading direction."],
            ['type' => 'list', 'items' => [
                'Survey only people who visit your website, and you miss everyone who doesn\'t — survivorship bias',
                'Collect training data only from one region, and a model learns that region\'s patterns as if they were universal',
                'Let users opt in to a study, and you tend to hear disproportionately from the most engaged, not the average user',
            ]],
            ['type' => 'warning', 'text' => "A biased sample doesn't just add noise — it can point your entire conclusion in the wrong direction, no matter how much data you collect."],
            ['type' => 'summary', 'items' => [
                'A sample is a subset of data meant to represent a larger population.',
                'Bias happens when a sample systematically favors certain outcomes.',
                'More data doesn\'t fix bias — a biased collection process needs to be fixed at the source.',
            ]],
        ],
        'st-l9' => [
            ['type' => 'paragraph', 'text' => "A single number from a sample — like a mean — is just an estimate, not a guarantee about the whole population. A confidence interval expresses that uncertainty as a range instead of one fixed number."],
            ['type' => 'paragraph', 'text' => "For example: \"the average session length is 4.2 minutes\" sounds precise. \"We're 95% confident the true average is between 3.8 and 4.6 minutes\" is more honest about what the data can actually tell you."],
            ['type' => 'tip', 'text' => "A wider confidence interval means more uncertainty — often because the sample is small. Collecting more data typically narrows the interval, giving a more precise estimate."],
            ['type' => 'summary', 'items' => [
                'A confidence interval expresses a range of plausible values, not a single fixed number.',
                'It communicates how much uncertainty a sample-based estimate actually carries.',
                'Wider intervals generally mean less data or more natural variability.',
            ]],
        ],

        // ── Core ML Algorithms ───────────────────────────────────────
        'ca-l1' => [
            ['type' => 'paragraph', 'text' => "Regression is how a model predicts a continuous number — a price, a temperature, a score — rather than a category. If the question is \"how much?\" or \"how many?\", you're almost certainly looking at a regression problem."],
            ['type' => 'paragraph', 'text' => "At its core, regression looks for a mathematical relationship between input features and a numeric output, then uses that relationship to predict outputs for new, unseen inputs."],
            ['type' => 'list', 'items' => [
                'Predicting a house price from its size, location, and age — regression',
                'Predicting whether an email is spam — not regression, that\'s classification',
                'Predicting how many minutes a delivery will take — regression',
            ]],
            ['type' => 'tip', 'text' => 'A fast way to tell regression and classification apart: if you could plot the answer on a number line with infinite possible values, it\'s regression. If the answer is one of a fixed set of labels, it\'s classification.'],
            ['type' => 'summary', 'items' => [
                'Regression predicts a continuous numeric value.',
                'It looks for a mathematical relationship between features and that value.',
                'The nature of the output — number vs. category — determines whether a problem is regression or classification.',
            ]],
        ],
        'ca-l2' => [
            ['type' => 'paragraph', 'text' => "Linear regression is the simplest, most widely used regression algorithm — it assumes the relationship between inputs and the output can be approximated by a straight line (or a flat plane, with more than one input)."],
            ['type' => 'code', 'lang' => 'text', 'code' => "y = m*x + b\n\n# y = predicted value\n# x = input feature\n# m = slope (how much y changes per unit of x)\n# b = intercept (the baseline value when x = 0)"],
            ['type' => 'paragraph', 'text' => "Training a linear regression model means finding the values of m and b that make the line fit the actual data as closely as possible. In practice, you don't calculate this by hand — a library does it for you:"],
            ['type' => 'code', 'lang' => 'python', 'code' => "from sklearn.linear_model import LinearRegression\n\nmodel = LinearRegression()\nmodel.fit(X_train, y_train)\n\nprediction = model.predict(X_test)"],
            ['type' => 'warning', 'text' => "Linear regression assumes a roughly linear relationship. If the real pattern curves sharply, a straight line will systematically miss — always plot your data first to sanity-check that assumption."],
            ['type' => 'exercise', 'id' => 'ca-ex2',
                'title' => 'Understand the linear equation',
                'description' => 'Practice interpreting slope and intercept.',
                'instructions' => 'Given the equation y = 2.5*x + 10, what is the predicted y when x = 4? Write code that computes it.',
                'starter_code' => "x = 4\n# Write your code below\n",
                'expected_output' => '20.0',
                'hint' => 'y = m*x + b -> 2.5 * 4 + 10',
                'solution' => "x = 4\ny = 2.5 * x + 10\nprint(y)",
            ],
            ['type' => 'summary', 'items' => [
                'Linear regression fits a straight-line relationship between inputs and a numeric output.',
                'The model learns a slope and an intercept from training data.',
                'It assumes the underlying relationship is roughly linear — check that assumption first.',
            ]],
        ],
        'ca-l3' => [
            ['type' => 'paragraph', 'text' => "A trained regression model is only useful if you can honestly measure how good its predictions are. A few metrics are standard for this."],
            ['type' => 'table', 'headers' => ['Metric', 'What it measures'], 'rows' => [
                ['MAE (Mean Absolute Error)', 'Average size of the prediction errors, ignoring direction'],
                ['MSE (Mean Squared Error)', 'Like MAE, but squares errors first — punishes large mistakes more'],
                ['R² (R-squared)', 'How much of the variation in the output the model actually explains, from 0 to 1'],
            ]],
            ['type' => 'code', 'lang' => 'python', 'code' => "from sklearn.metrics import mean_absolute_error, r2_score\n\nmae = mean_absolute_error(y_test, prediction)\nr2 = r2_score(y_test, prediction)"],
            ['type' => 'tip', 'text' => 'MAE is easy to explain to a non-technical audience ("predictions are off by $12,000 on average"). R² is better for comparing different models against each other on the same problem.'],
            ['type' => 'summary', 'items' => [
                'MAE and MSE measure the size of prediction errors; MSE penalizes big mistakes more.',
                'R² measures how much of the output\'s variation the model explains, from 0 to 1.',
                'Always check evaluation metrics before trusting a model\'s predictions.',
            ]],
        ],
        'ca-l4' => [
            ['type' => 'paragraph', 'text' => "Classification is how a model predicts a category instead of a number — spam or not spam, pass or fail, which of five product categories an item belongs to."],
            ['type' => 'list', 'items' => [
                'Binary classification — exactly two possible categories (spam / not spam)',
                'Multi-class classification — three or more categories, but each example belongs to only one (which of 5 product types)',
            ]],
            ['type' => 'tip', 'text' => 'A classification model doesn\'t just output a label directly — internally, it estimates a probability for each possible category, then picks the one with the highest probability.'],
            ['type' => 'summary', 'items' => [
                'Classification predicts which category something belongs to.',
                'Binary classification has two possible outcomes; multi-class has three or more.',
                'Under the hood, a classifier estimates a probability for each category.',
            ]],
        ],
        'ca-l5' => [
            ['type' => 'paragraph', 'text' => "Despite the name, logistic regression is a classification algorithm, not a regression one — the \"regression\" refers to how it's trained, not what it predicts. It's one of the most widely used classifiers because it's simple, fast, and easy to interpret."],
            ['type' => 'paragraph', 'text' => "Instead of fitting a straight line like linear regression, logistic regression fits an S-shaped curve that squeezes any input into a probability between 0 and 1."],
            ['type' => 'code', 'lang' => 'python', 'code' => "from sklearn.linear_model import LogisticRegression\n\nmodel = LogisticRegression()\nmodel.fit(X_train, y_train)\n\nprobabilities = model.predict_proba(X_test)\nlabels = model.predict(X_test)"],
            ['type' => 'tip', 'text' => 'predict_proba() gives you the raw probability (useful when you need to know how confident the model is), while predict() gives you the final label after applying a threshold — usually 0.5.'],
            ['type' => 'exercise', 'id' => 'ca-ex5',
                'title' => 'Interpret a probability threshold',
                'description' => 'Practice converting a probability into a final class label.',
                'instructions' => 'Given probability = 0.72 and a threshold of 0.5, write code that prints "spam" if the probability is above the threshold, otherwise "not spam".',
                'starter_code' => "probability = 0.72\nthreshold = 0.5\n# Write your code below\n",
                'expected_output' => 'spam',
                'hint' => 'Use an if statement comparing probability to threshold.',
                'solution' => "probability = 0.72\nthreshold = 0.5\nif probability > threshold:\n    print(\"spam\")\nelse:\n    print(\"not spam\")",
            ],
            ['type' => 'summary', 'items' => [
                'Logistic regression predicts a probability, then applies a threshold to get a class label.',
                'It\'s widely used for binary classification because it\'s simple, fast, and interpretable.',
            ]],
        ],
        'ca-l6' => [
            ['type' => 'paragraph', 'text' => "\"Accuracy\" alone can be dangerously misleading for classification — especially when one category is much rarer than the other. A model that always predicts \"not fraud\" can be 99% accurate on a dataset where fraud is rare, while being completely useless."],
            ['type' => 'table', 'headers' => ['Metric', 'Answers'], 'rows' => [
                ['Accuracy', 'What fraction of predictions were correct overall?'],
                ['Precision', 'Of everything predicted positive, how much actually was?'],
                ['Recall', 'Of everything that was actually positive, how much did we catch?'],
                ['F1 Score', 'A balance between precision and recall, in one number'],
            ]],
            ['type' => 'warning', 'text' => "For a rare, high-stakes category like fraud or disease detection, recall usually matters more than accuracy — missing a real case is often far more costly than a false alarm."],
            ['type' => 'summary', 'items' => [
                'Accuracy alone can mislead badly on imbalanced categories.',
                'Precision and recall each tell a different, important part of the story.',
                'Which metric matters most depends on the real-world cost of each type of mistake.',
            ]],
        ],
        'ca-l7' => [
            ['type' => 'paragraph', 'text' => "A decision tree makes predictions by asking a series of yes/no questions about the data, branching at each one, until it reaches a final answer — much like a flowchart you could actually read."],
            ['type' => 'paragraph', 'text' => "For example, predicting whether a customer will churn might start with \"Have they contacted support in the last 30 days?\", then branch into more specific questions depending on the answer."],
            ['type' => 'tip', 'text' => 'Unlike logistic regression, a decision tree\'s decisions are directly readable by a human — which makes it a common choice whenever a model\'s reasoning needs to be explained, not just its prediction.'],
            ['type' => 'summary', 'items' => [
                'A decision tree predicts by branching through a series of yes/no questions.',
                'Its logic is directly interpretable, unlike many other model types.',
            ]],
        ],
        'ca-l8' => [
            ['type' => 'paragraph', 'text' => "At each branch, a decision tree needs to choose which question splits the data best — the one that most cleanly separates one category from another."],
            ['type' => 'paragraph', 'text' => "It measures this using a concept called impurity: a perfectly \"pure\" split puts all of one category on one side and all of another on the other side. The tree tries every possible split and picks the one that reduces impurity the most."],
            ['type' => 'code', 'lang' => 'python', 'code' => "from sklearn.tree import DecisionTreeClassifier\n\nmodel = DecisionTreeClassifier(max_depth=4)\nmodel.fit(X_train, y_train)"],
            ['type' => 'tip', 'text' => 'max_depth limits how many questions deep the tree can go — a useful control you\'ll need in the very next lesson.'],
            ['type' => 'summary', 'items' => [
                'A tree picks each split to reduce "impurity" — how mixed the categories are.',
                'It tries many possible splits and keeps the one that separates categories best.',
            ]],
        ],
        'ca-l9' => [
            ['type' => 'paragraph', 'text' => "A decision tree with no limits will keep splitting until it perfectly separates every single training example — which sounds ideal, but is actually a serious problem called overfitting."],
            ['type' => 'paragraph', 'text' => "An overfit tree hasn't learned a general pattern — it's memorized the exact training data, including its noise and quirks. It performs perfectly on data it's already seen, and poorly on anything new."],
            ['type' => 'warning', 'text' => "100% accuracy on training data is a red flag, not a success — it usually means the model has memorized rather than learned. Always check performance on data the model has never seen."],
            ['type' => 'list', 'items' => [
                'Limit max_depth so the tree can\'t grow indefinitely',
                'Require a minimum number of samples before allowing a split',
                'Evaluate on a separate test set the tree never saw during training',
            ]],
            ['type' => 'summary', 'items' => [
                'Overfitting means a model memorized training data instead of learning a general pattern.',
                'An unrestricted decision tree is especially prone to overfitting.',
                'Limiting tree depth and evaluating on unseen data are the standard defenses.',
            ]],
        ],

        // ── Training Your First Model ────────────────────────────────
        'tm-l1' => [
            ['type' => 'paragraph', 'text' => "Every machine learning project — no matter which algorithm you eventually use — follows roughly the same workflow. Knowing the shape of this workflow up front makes every individual step much easier to understand."],
            ['type' => 'list', 'items' => [
                '1. Collect and clean the data',
                '2. Split the data into training and test sets',
                '3. Choose and train a model on the training set',
                '4. Make predictions on the test set',
                '5. Evaluate those predictions honestly',
                '6. Iterate — adjust the data, features, or model, and repeat',
            ]],
            ['type' => 'tip', 'text' => "Notice cleaning and preparing data comes first, and typically takes the most time — real-world ML work is often 80% data preparation and 20% modeling."],
            ['type' => 'summary', 'items' => [
                'Every ML project follows a similar workflow: prepare, split, train, predict, evaluate, iterate.',
                'Data preparation usually takes far more effort than the modeling step itself.',
            ]],
        ],
        'tm-l2' => [
            ['type' => 'paragraph', 'text' => "If you evaluate a model on the same data it was trained on, you're not really testing anything — the model has already seen the answers. Splitting data into a training set and a separate test set is what makes evaluation meaningful."],
            ['type' => 'code', 'lang' => 'python', 'code' => "from sklearn.model_selection import train_test_split\n\nX_train, X_test, y_train, y_test = train_test_split(\n    X, y, test_size=0.2, random_state=42\n)"],
            ['type' => 'paragraph', 'text' => "test_size=0.2 sets aside 20% of the data purely for evaluation. random_state fixes the random shuffling, so your split — and your results — are reproducible each time you run the code."],
            ['type' => 'warning', 'text' => "Never look at test set performance while you're still tuning your model, and never train on it, even accidentally. The moment test data influences your choices, it stops honestly measuring how the model performs on truly unseen data."],
            ['type' => 'exercise', 'id' => 'tm-ex2',
                'title' => 'Split a dataset',
                'description' => 'Practice creating a train/test split.',
                'instructions' => 'Using train_test_split, split X and y into training and test sets with 25% held out for testing, using random_state=1.',
                'starter_code' => "from sklearn.model_selection import train_test_split\n\n# X and y are already defined\n# Write your code below\n",
                'expected_output' => 'X_train, X_test, y_train, y_test defined correctly.',
                'hint' => 'test_size=0.25, random_state=1',
                'solution' => "from sklearn.model_selection import train_test_split\n\nX_train, X_test, y_train, y_test = train_test_split(\n    X, y, test_size=0.25, random_state=1\n)",
            ],
            ['type' => 'summary', 'items' => [
                'Splitting data into train/test sets is what makes evaluation meaningful.',
                'The test set must stay untouched until final evaluation.',
                'random_state makes a split reproducible.',
            ]],
        ],
        'tm-l3' => [
            ['type' => 'paragraph', 'text' => "Many models are sensitive to the raw scale of their input features. If one feature ranges from 0-1 and another ranges from 0-100,000, the larger-scale feature can unfairly dominate the model's decisions — not because it's actually more important, but purely because of its size."],
            ['type' => 'code', 'lang' => 'python', 'code' => "from sklearn.preprocessing import StandardScaler\n\nscaler = StandardScaler()\nX_train_scaled = scaler.fit_transform(X_train)\nX_test_scaled = scaler.transform(X_test)"],
            ['type' => 'warning', 'text' => "Notice fit_transform() on the training data, but only transform() on the test data. Fitting the scaler on test data would leak information from the test set into training — exactly the kind of subtle mistake that makes results look better than they really are."],
            ['type' => 'tip', 'text' => 'StandardScaler rescales each feature to have a mean of 0 and a standard deviation of 1 — putting every feature on a comparable footing before training.'],
            ['type' => 'summary', 'items' => [
                'Feature scaling puts features on a comparable scale so none unfairly dominates.',
                'Fit the scaler only on training data, then apply it to the test set — never fit on test data.',
            ]],
        ],
        'tm-l4' => [
            ['type' => 'paragraph', 'text' => "With prepared data in hand, the next decision is which algorithm to try. There's rarely a single \"correct\" choice up front — the right approach is usually to start simple, and only move to something more complex if it doesn't perform well enough."],
            ['type' => 'list', 'items' => [
                'Predicting a number? Start with linear regression.',
                'Predicting a category? Start with logistic regression.',
                'Need an interpretable model you can explain to someone non-technical? A decision tree.',
            ]],
            ['type' => 'tip', 'text' => 'A simple model that\'s well understood almost always beats a complex model nobody can explain or trust — start simple, and add complexity only when there\'s a clear reason to.'],
            ['type' => 'summary', 'items' => [
                'Match the algorithm to the type of problem — number prediction vs. category prediction.',
                'Start with the simplest reasonable model before reaching for something more complex.',
            ]],
        ],
        'tm-l5' => [
            ['type' => 'paragraph', 'text' => "Fitting a model is the step where it actually learns — it looks at your training features and their known answers, and adjusts its internal parameters to capture the relationship between them."],
            ['type' => 'code', 'lang' => 'python', 'code' => "from sklearn.linear_model import LogisticRegression\n\nmodel = LogisticRegression()\nmodel.fit(X_train_scaled, y_train)"],
            ['type' => 'paragraph', 'text' => "After .fit() runs, the model object now holds everything it learned — you don't need to manually track any numbers yourself. It's ready to make predictions on new data."],
            ['type' => 'tip', 'text' => 'The exact same .fit(X_train, y_train) pattern works across almost every scikit-learn model — regression, classification, or otherwise — which is exactly why learning the workflow matters more than memorizing any one algorithm.'],
            ['type' => 'summary', 'items' => [
                '.fit() is the step where a model learns from training data.',
                'The fit() interface is consistent across nearly every scikit-learn model.',
            ]],
        ],
        'tm-l6' => [
            ['type' => 'paragraph', 'text' => "Once a model is trained, generating predictions on new data is straightforward — but it's important to run it on data prepared the exact same way the training data was."],
            ['type' => 'code', 'lang' => 'python', 'code' => "predictions = model.predict(X_test_scaled)\nprint(predictions[:5])"],
            ['type' => 'warning', 'text' => "If you scaled training data before fitting, you must scale new data the same way before predicting — feeding a model raw, unscaled data after training it on scaled data will silently produce wrong predictions."],
            ['type' => 'summary', 'items' => [
                '.predict() generates predictions on new data using what the model learned.',
                'New data must go through the exact same preparation steps as the training data.',
            ]],
        ],
        'tm-l7' => [
            ['type' => 'paragraph', 'text' => "A model's predictions are only as trustworthy as the evaluation behind them. This lesson brings together the metrics from Core ML Algorithms — applying them for real, on your own trained model's output."],
            ['type' => 'code', 'lang' => 'python', 'code' => "from sklearn.metrics import accuracy_score, classification_report\n\naccuracy = accuracy_score(y_test, predictions)\nprint(accuracy)\nprint(classification_report(y_test, predictions))"],
            ['type' => 'tip', 'text' => 'classification_report() prints precision, recall, and F1 for every category in one call — usually the fastest way to get a complete picture of a classifier\'s performance.'],
            ['type' => 'summary', 'items' => [
                'Evaluation metrics turn raw predictions into an honest picture of model quality.',
                'classification_report() is a fast way to see multiple metrics at once.',
            ]],
        ],
        'tm-l8' => [
            ['type' => 'paragraph', 'text' => "A few mistakes show up again and again in early ML projects — knowing them in advance saves hours of confused debugging later."],
            ['type' => 'list', 'items' => [
                'Data leakage — information from the test set accidentally influencing training (like fitting a scaler on the full dataset before splitting)',
                'Evaluating on training data — always looks better than reality, because the model has already seen the answers',
                'Ignoring class imbalance — a 99% "accurate" model can be worthless if one class is rare',
                'Comparing models on different train/test splits — an unfair comparison, since the splits themselves affect the score',
            ]],
            ['type' => 'warning', 'text' => "Data leakage is the most dangerous of these, because it's invisible in your results — everything will look great right up until the model meets truly new data and performs far worse than expected."],
            ['type' => 'summary', 'items' => [
                'Data leakage, training-set evaluation, and class imbalance are the most common early ML mistakes.',
                'These mistakes tend to make results look better than they really are — always double-check.',
            ]],
        ],
        'tm-l9' => [
            ['type' => 'paragraph', 'text' => "Your first trained model is rarely your best one. Iteration — trying a change, re-evaluating, and comparing — is how a working model becomes a good one."],
            ['type' => 'list', 'items' => [
                'Try a different algorithm and compare metrics on the same test set',
                'Engineer new features from the ones you already have',
                'Adjust a model\'s settings, like a decision tree\'s max_depth',
                'Collect more or cleaner training data, if the issue traces back to the data itself',
            ]],
            ['type' => 'tip', 'text' => 'Change one thing at a time. If you adjust the model, the features, and the data all at once, you won\'t know which change actually caused any improvement — or regression — you see.'],
            ['type' => 'summary', 'items' => [
                'Iteration — trying changes and re-evaluating — is a normal, expected part of ML work.',
                'Change one variable at a time so you can actually attribute any improvement to its cause.',
            ]],
        ],
    ];

    return $content[$lessonId] ?? null;
}

// ─── Student progress (null-safe: works before any DB is connected) ──
function getUserCourseState(?PDO $pdo, ?int $eleve_id, string $courseId): array {
    // TODO (DB): SELECT statut, progres_pct FROM user_course_progress
    //            WHERE user_id = :eleve_id AND course_id = :courseId
    //            (course_id resolved from the courses table's slug/cle column).
    if (!$pdo || !$eleve_id) {
        return ['statut' => 'not_started', 'progres_pct' => 0, 'completed_items' => []];
    }
    return ['statut' => 'not_started', 'progres_pct' => 0, 'completed_items' => [] /* SELECT reference_id FROM user_activity_log ... */];
}

function getNextIncompleteItem(array $curriculum, array $completedItemIds): ?array {
    foreach (flattenCurriculum($curriculum) as $item) {
        if (!in_array($item['id'], $completedItemIds, true)) {
            return $item;
        }
    }
    return null; // Every item completed.
}

// ─── Shared course-navigation sidebar (used by both course.php and
// lesson.php, so the module/lesson list markup exists in exactly one
// place) ───────────────────────────────────────────────────────────
function renderCourseNavList(array $curriculum, array $completedItemIds, ?string $currentItemId, string $courseId): void {
    foreach ($curriculum as $mi => $module) {
        $moduleItems = $module['lessons'];
        $moduleDone = count(array_filter($moduleItems, fn($i) => in_array($i['id'], $completedItemIds, true)));
        $moduleTotal = count($moduleItems);
        $hasCurrent = $currentItemId !== null && in_array($currentItemId, array_column($moduleItems, 'id'), true);
        ?>
        <div class="cn-module <?= $hasCurrent ? 'is-open' : '' ?>">
          <button type="button" class="cn-module-head">
            <span class="cn-module-num"><?= str_pad((string) ($mi + 1), 2, '0', STR_PAD_LEFT) ?></span>
            <span class="cn-module-title"><?= htmlspecialchars($module['title']) ?></span>
            <span class="cn-module-count"><?= $moduleDone ?>/<?= $moduleTotal ?></span>
            <i class="fa-solid fa-chevron-down cn-chevron"></i>
          </button>
          <div class="cn-module-body">
            <?php foreach ($moduleItems as $item):
                $isDone = in_array($item['id'], $completedItemIds, true);
                $isCurrent = $item['id'] === $currentItemId;
                $icon = $item['type'] === 'quiz' ? 'fa-circle-question' : ($isDone ? 'fa-circle-check' : 'fa-circle-play');
                $stateClass = $isCurrent ? 'is-current' : ($isDone ? 'is-done' : '');
            ?>
              <a href="lesson.php?course=<?= urlencode($courseId) ?>&id=<?= urlencode($item['id']) ?>" class="cn-item <?= $stateClass ?>">
                <i class="fa-solid <?= $icon ?> cn-item-icon"></i>
                <span class="cn-item-title"><?= htmlspecialchars($item['title']) ?></span>
              </a>
            <?php endforeach; ?>
          </div>
        </div>
        <?php
    }
}