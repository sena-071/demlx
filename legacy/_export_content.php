<?php
/**
 * Read-only export of the legacy content arrays into JSON for the new frontend.
 * Touches no database and writes only into frontend/assets/data.
 */
require_once __DIR__ . '/course-data.php';
require_once __DIR__ . '/quiz-data.php';

$out = __DIR__ . '/../frontend/assets/data';
if (!is_dir($out)) {
    mkdir($out, 0777, true);
}

$courses = getAllCoursesMeta();
$catalog = [];
$curricula = [];
$lessons = [];

foreach ($courses as $id => $meta) {
    $curriculum = getCourseCurriculum($id);
    $curricula[$id] = $curriculum;

    $lessonCount = 0;
    $quizCount = 0;
    foreach ($curriculum as $module) {
        foreach ($module['lessons'] as $item) {
            if (($item['type'] ?? 'lesson') === 'quiz') {
                $quizCount++;
                continue;
            }
            $lessonCount++;
            $content = getLessonContent($item['id']);
            if ($content) {
                $lessons[$item['id']] = [
                    'id' => $item['id'],
                    'title' => $item['title'],
                    'course' => $id,
                    'module' => $module['id'],
                    'blocks' => $content,
                ];
            }
        }
    }
    $meta['module_count'] = count($curriculum);
    $meta['lesson_count'] = $lessonCount;
    $meta['quiz_count'] = $quizCount;
    $catalog[$id] = $meta;
}

$quizIndex = json_decode(file_get_contents(__DIR__ . '/quiz-data.json'), true);
$quizzes = [];
foreach ($quizIndex['quizzes'] as $row) {
    $content = getQuizContent($row['id']);
    if ($content) {
        $quizzes[$row['id']] = $row + $content;
    }
}

$write = static function (string $file, array $data) use ($out): void {
    file_put_contents(
        $out . '/' . $file,
        json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE)
    );
    echo str_pad($file, 22), number_format(filesize($out . '/' . $file)), " bytes\n";
};

$write('courses.json', $catalog);
$write('curricula.json', $curricula);
$write('lessons.json', $lessons);
$write('quizzes.json', $quizzes);

echo "courses: ", count($catalog), " | lessons: ", count($lessons), " | quizzes: ", count($quizzes), "\n";
