# DELMX Database Schema Reference

## Key Tables Used in assessments.php

### 1. stages
```
id (INT UNSIGNED PRIMARY KEY)
name (VARCHAR 100)
slug (VARCHAR 200)
description (TEXT)
icon (VARCHAR 100)
color (VARCHAR 20)
display_order (INT) ← USE THIS, NOT `order`
is_active (TINYINT)
created_at, updated_at
```

### 2. assessments ⭐ CORRECT
```
id (INT UNSIGNED PRIMARY KEY)
stage_id (INT UNSIGNED FK → stages.id)
title (VARCHAR 200)
description (TEXT)
time_limit_minutes (INT UNSIGNED) ← CRITICAL
question_count (INT UNSIGNED)
total_points (INT UNSIGNED DEFAULT 100)
passing_percentage (DECIMAL 5,2) ← CRITICAL (NOT passing_score)
max_xp (INT UNSIGNED DEFAULT 100) ← CRITICAL (NOT xp_reward)
max_attempts (INT UNSIGNED DEFAULT 1)
is_published (TINYINT DEFAULT 1)
created_at, updated_at

CURRENT DATA:
- Assessment 1: Data Engineering (100 XP, 30 min, 20 questions)
- Assessment 2: Machine Learning (125 XP, 35 min, 25 questions)
- Assessment 3: MLOps (100 XP, 30 min, 20 questions)
```

### 3. assessment_attempts ⭐ CRITICAL COLUMNS
```
id (BIGINT UNSIGNED PRIMARY KEY)
user_id (INT UNSIGNED FK → eleves.id)
assessment_id (INT UNSIGNED FK → assessments.id)
started_at (DATETIME DEFAULT CURRENT_TIMESTAMP)
completed_at (DATETIME NULL)
status (ENUM: 'in_progress','completed','expired','abandoned') ← USE THIS!
score (INT UNSIGNED DEFAULT 0) - actual score points
percentage (DECIMAL 5,2 DEFAULT 0.00) - calculated percentage
xp_earned (INT UNSIGNED DEFAULT 0) - XP rewarded

IMPORTANT NOTES:
❌ NO `passed` column (I was looking for this!)
❌ NO `attempt_number` column
✅ Use `status = 'completed'` to check if completed
✅ Use `percentage >= assessments.passing_percentage` to check if passed
✅ percentage already calculated and stored
```

### 4. achievement_tiers ⭐ CORRECT
```
id (INT UNSIGNED PRIMARY KEY)
tier_key (VARCHAR 50 UNIQUE)
name (VARCHAR 100)
min_xp (INT UNSIGNED DEFAULT 0)
couleur (VARCHAR 20) - color in French
icone (VARCHAR 100) - icon class
display_order (INT DEFAULT 0)

CURRENT DATA:
1. Novice (0 XP) - fa-seedling
2. Apprentice (30 XP) - fa-book
3. Explorer (80 XP) - fa-compass
4. Builder (150 XP) - fa-hammer
5. Engineer (300 XP) - fa-gear
6. Elite (500 XP) - fa-crown
```

### 5. eleves (Users)
```
id (INT UNSIGNED PRIMARY KEY)
username (VARCHAR 100 UNIQUE)
email (VARCHAR 190 UNIQUE)
password (VARCHAR 255)
profile_image (VARCHAR 255 NULL)
role (ENUM: 'student','admin' DEFAULT 'student')
is_active (TINYINT DEFAULT 1)
created_at, updated_at
```

---

## CORRECT SQL QUERIES FOR assessments.php

### Query 1: Get all stages
```sql
SELECT id, name, description, display_order 
FROM stages 
ORDER BY display_order ASC
```

### Query 2: Get all assessments with stage info
```sql
SELECT 
    a.id, 
    a.stage_id, 
    a.title, 
    a.description,
    a.question_count, 
    a.time_limit_minutes,
    a.passing_percentage, 
    a.max_attempts, 
    a.max_xp,
    a.is_published,
    s.name as stage_name,
    s.display_order as stage_order
FROM assessments a
INNER JOIN stages s ON a.stage_id = s.id
WHERE a.is_published = 1
ORDER BY s.display_order ASC, a.id ASC
```

### Query 3: Get user's assessment attempts
```sql
SELECT 
    aa.id,
    aa.assessment_id,
    aa.score,
    aa.status,
    aa.percentage,
    aa.xp_earned,
    aa.started_at,
    aa.completed_at
FROM assessment_attempts aa
WHERE aa.user_id = :user_id
ORDER BY aa.assessment_id ASC, aa.started_at DESC
```

### Query 4: Get user's current rank from XP
```sql
SELECT id, name, min_xp, display_order
FROM achievement_tiers
WHERE min_xp <= :xp
ORDER BY min_xp DESC 
LIMIT 1
```

---

## Assessment Status Logic

```php
// Check if assessment is COMPLETED
if ($attempt['status'] === 'completed') {
    // Assessment was finished
}

// Check if assessment is PASSED
if ($attempt['status'] === 'completed' && 
    $attempt['percentage'] >= $assessment['passing_percentage']) {
    // User passed!
    $xp_earned = $assessment['max_xp'];
}

// Get latest attempt for an assessment
SELECT * FROM assessment_attempts 
WHERE user_id = :user_id AND assessment_id = :assessment_id
ORDER BY started_at DESC 
LIMIT 1
```

---

## Other Important Tables (Reference Only)

### courses, modules, lessons (course content)
### quizzes, user_quiz_attempts (quizzes - separate from assessments)
### user_course_progress, user_stage_progress (tracking)
### user_certificates, user_activity_log (history)
### challenges, user_challenge_completions (challenges system)

---

## DO NOT USE (Doesn't exist or not relevant):
❌ `user_stage_progress` - exists but NOT used in assessments progression
❌ `passed` column in assessment_attempts
❌ `attempt_number` in assessment_attempts
❌ `xp_reward` - it's `max_xp` in assessments table
❌ `time_limit` - it's `time_limit_minutes`
❌ `passing_score` - it's `passing_percentage`
