/* ============================================================
   DEMLX — the public home page, in three languages
   One shape, three fills: the type turns a missing string into a build
   error instead of a blank on the page.

   Every claim here has to be checkable. Totals come from the course
   library (virtual:demlx-catalogue), sample output is copied from a
   lesson (data/landingSamples.ts), and anything not decided or not open
   yet is either said plainly or left out. Course and lesson titles stay
   in English in all three languages, because the lessons are.

   The French and Arabic were written for this page, not translated word
   for word. A native speaker should still read them before launch.
   ============================================================ */
import type { Locale } from '@/services/locale';
import type { Difficulty, TrackId } from '@/types';

interface Pair { t: string; p: string }

export interface LandingCopy {
  title: string;
  nav: {
    label: string; curriculum: string; try: string; projects: string; faq: string;
    signIn: string; open: string; close: string;
  };
  /** `and` carries its own trailing space, since Arabic writes it joined to the next word */
  hero: { a: string; b: string; and: string; c: string; lead: string; start: string; explore: string; note: string };
  stages: {
    label: string;
    code: { tab: string; say: string; prints: string };
    pipeline: { tab: string; say: string; order: string; customer: string; amount: string; result: string; kept: string };
    model: { tab: string; say: string; actual: string; predicted: string; perfect: string; guess: string; alt: string };
    /** {lesson} and {course} are filled with the English titles */
    from: string;
  };
  outcomes: { head: string; lead: string; items: string[]; from: string };
  curriculum: {
    head: string; lead: string; titlesNote: string;
    tracks: Record<TrackId, { name: string; blurb: string }>;
    levels: Record<Difficulty, string>;
    /** one plain line per course, keyed by its id */
    courses: Record<string, string>;
    modules: (n: number) => string;
    lessons: (n: number) => string;
    coursesN: (n: number) => string;
    quiz: string; open: string; start: string;
  };
  sample: {
    head: string; lead: string;
    read: Pair; see: Pair; write: Pair; check: Pair;
    prints: string; expected: string; editor: string;
    run: string; hint: string; hideHint: string; reset: string; hintText: string; honest: string;
    parts: { quantity: string; price: string; multiply: string; print: string };
    found: string; missing: string; intPrice: string; right: string; wrong: string; quizNote: string;
    done: string; start: string;
  };
  projects: {
    head: string; lead: string; from: string;
    pipeline: Pair; tests: Pair; drift: Pair;
    training: string; live: string; shift: string; driftAlt: string;
  };
  about: {
    head: string; body: string; more: string; library: string; counted: string;
    courses: string; modules: string; lessons: string; exercises: string; questions: string;
  };
  faq: { head: string; lead: string };
  contact: { head: string; body: string; cta: string; sponsorsHead: string; sponsorsBody: string };
  footer: {
    label: string; desc: string; page: string; inside: string; insideNote: string; account: string;
    about: string; contact: string; create: string; follow: string;
    path: string; courses: string; quizzes: string; resources: string; writeups: string; rights: string;
  };
}

const en: LandingCopy = {
  title: 'Learn Data Engineering and Machine Learning from zero',
  nav: {
    label: 'Main', curriculum: 'Curriculum', try: 'Try a lesson', projects: 'Projects', faq: 'FAQ',
    signIn: 'Sign in', open: 'Open menu', close: 'Close menu',
  },
  hero: {
    a: 'From zero to', b: 'Data Engineering', and: 'and ', c: 'Machine Learning',
    lead: 'DEMLX teaches complete beginners to clean data, build the pipelines that move it, and train models on it. You begin with your first line of Python and follow a set order from there.',
    start: 'Start learning', explore: 'Explore the curriculum',
    note: 'No experience needed. Lessons are written in English.',
  },
  stages: {
    label: 'What the path leads through',
    code: { tab: 'Code', say: 'A file only gives you text. The first job is turning it into numbers.', prints: 'Prints' },
    pipeline: {
      tab: 'Pipeline', say: 'Six orders come in. The pipeline keeps four, and says why it rejected the other two.',
      order: 'order', customer: 'customer', amount: 'amount', result: 'result', kept: 'kept',
    },
    model: {
      tab: 'Model', say: 'Guessing the average delivery time is off by 11.0 minutes. A first model is off by 4.2.',
      actual: 'Actual minutes', predicted: 'Predicted minutes', perfect: 'Perfect prediction', guess: 'Always guessing 40',
      alt: 'Scatter plot of predicted against actual delivery minutes. The model’s points follow the line of perfect prediction, while guessing the average is a flat line at 40 minutes.',
    },
    from: 'From the lesson {lesson}, in {course}',
  },
  outcomes: {
    head: 'What you will be able to do',
    lead: 'The output beside each line comes from a DEMLX lesson. You write the code that produces it.',
    items: [
      'Clean a file and account for every row you dropped',
      'Answer a question that needs more than one table',
      'Load the same data twice without duplicating it',
      'Catch a model that only memorised its training data',
    ],
    from: 'Lesson: {lesson}',
  },
  curriculum: {
    head: 'The whole curriculum, lesson by lesson',
    lead: 'Two tracks, listed in the order to take them. Open a course to see every lesson inside.',
    titlesNote: '',
    tracks: {
      'data-engineering': { name: 'Data Engineering', blurb: 'Move data from messy sources into clean, tested tables other people can trust.' },
      'machine-learning': { name: 'Machine Learning', blurb: 'Turn those tables into models that predict, and judge whether they are any good.' },
    },
    levels: { Beginner: 'Beginner', Intermediate: 'Intermediate', Advanced: 'Advanced', Mixed: 'Mixed' },
    courses: {
      'python-foundations': 'Write your first programs, then use them to read CSV and JSON files.',
      'sql-fundamentals': 'Go from your first SELECT to joins, subqueries and CTEs.',
      'data-cleaning-pandas': 'Find missing values, duplicates and wrong types, and fix them with pandas.',
      'data-pipelines': 'Extract, transform, validate and load data on a schedule, and recover when a run fails.',
      'production-pipelines': 'Make loads safe to repeat, run backfills and test your transformations.',
      'statistics-for-ml': 'The averages, spread, probability and sampling that models rest on.',
      'core-ml-algorithms': 'Build regression, classification and decision trees, and read their errors.',
      'training-first-model': 'Take raw data through splitting, scaling, training and an honest evaluation.',
      'models-in-production': 'Find leakage, handle rare events and time, and watch a model after release.',
    },
    modules: n => `${n} modules`, lessons: n => `${n} lessons`, coursesN: n => `${n} courses`,
    quiz: 'Module quiz', open: 'Lessons open once you have an account.', start: 'Start with Python',
  },
  sample: {
    head: 'Try part of a real lesson',
    lead: 'This comes from “Variables and Data Types”, the second lesson in Python Foundations. It shows how lessons work: read, see, write, check. Nothing you type here is saved.',
    read: { t: 'Read', p: 'The idea first, in plain words.' },
    see: { t: 'See', p: 'Working code, with its result.' },
    write: { t: 'Write', p: 'Your turn, with a hint if you want one.' },
    check: { t: 'Check', p: 'A question, and the reason behind the answer.' },
    prints: 'Prints', expected: 'Expected output', editor: 'Your code',
    run: 'Check my code', hint: 'Show a hint', hideHint: 'Hide the hint', reset: 'Start over',
    hintText: 'quantity is a whole number, so use int(). price has a decimal part, so use float().',
    honest: 'DEMLX compares your code with the steps the exercise needs. It does not run it.',
    parts: {
      quantity: 'quantity becomes a number', price: 'price becomes a number',
      multiply: 'the two are multiplied', print: 'the total is printed',
    },
    found: 'All four steps are there. In Python, the answer to match is 54.0.',
    missing: 'Not yet. Here is what your code has so far:',
    intPrice: 'int(price) would stop with a ValueError, because "4.50" has a decimal part. Use float(price).',
    right: 'Right.', wrong: 'Not quite.',
    quizNote: 'This question was written for this page. Module quizzes stay inside the courses.',
    done: 'The rest of this lesson is waiting in the first course.', start: 'Start learning',
  },
  projects: {
    head: 'Projects you finish on your own machine',
    lead: 'Some work has to happen outside the browser. These come straight from the courses, and each tells you how to know it worked.',
    from: 'In {course}',
    pipeline: { t: 'A pipeline that explains its own failures', p: 'It checks that its source arrived, sets bad rows aside with a reason, and loads all of a batch or none of it. When it stops, the alert says what broke and what to do next.' },
    tests: { t: 'A test suite for a transformation', p: 'Write three tests for a revenue calculation and watch them pass. Then break the filter on purpose and watch one fail.' },
    drift: { t: 'A monitor that notices when data changes', p: 'Shift one feature by 1.5 standard deviations and leave the other alone. Your report has to flag the first and stay quiet about the second.' },
    training: 'Training data', live: 'Live data', shift: '+1.5 standard deviations',
    driftAlt: 'Two bell curves of the same shape. The live data sits 1.5 standard deviations to the right of the training data.',
  },
  about: {
    head: 'Built in Nouakchott for people starting from nothing',
    body: 'DEMLX is a school for data engineering and machine learning, made in Mauritania. It is for you if you have never written code, or if you have and never knew what to learn next.',
    more: 'Lessons are written, not filmed, and nothing is timed. Stop when you like and come back to the same place.',
    library: 'In the library today', counted: 'Counted from the course files when this page was built.',
    courses: 'courses', modules: 'modules', lessons: 'written lessons', exercises: 'code exercises', questions: 'quiz questions',
  },
  faq: { head: 'Questions people ask first', lead: 'What you need, what it covers and what is not ready yet.' },
  contact: {
    head: 'Talk to us',
    body: 'Send us a message on Instagram. It is the only channel open today: there is no contact form or public email address yet.',
    cta: 'Message @del_xm',
    sponsorsHead: 'Sponsors and partners',
    sponsorsBody: 'If you want to support DEMLX, write to the same account.',
  },
  footer: {
    label: 'Footer', desc: 'Data engineering and machine learning for people starting from zero. Made in Nouakchott, Mauritania.',
    page: 'On this page', inside: 'Inside DEMLX', insideNote: 'Sign in to open these.', account: 'Your account',
    about: 'About', contact: 'Contact and sponsors', create: 'Create an account', follow: 'DEMLX on Instagram',
    path: 'Path', courses: 'Courses', quizzes: 'Quizzes', resources: 'Resources', writeups: 'Write-ups',
    rights: '© 2026 DEMLX. All rights reserved.',
  },
};

const fr: LandingCopy = {
  title: 'Apprendre l’ingénierie des données et le machine learning en partant de zéro',
  nav: {
    label: 'Navigation principale', curriculum: 'Programme', try: 'Essayer une leçon', projects: 'Projets', faq: 'FAQ',
    signIn: 'Se connecter', open: 'Ouvrir le menu', close: 'Fermer le menu',
  },
  hero: {
    a: 'De zéro à', b: 'l’ingénierie des données', and: 'et au ', c: 'machine learning',
    lead: 'DEMLX apprend aux vrais débutants à nettoyer des données, à construire les pipelines qui les déplacent et à entraîner des modèles dessus. Vous commencez par votre première ligne de Python, puis vous suivez un ordre établi.',
    start: 'Commencer', explore: 'Voir le programme',
    note: 'Aucune expérience requise. Les leçons sont rédigées en anglais.',
  },
  stages: {
    label: 'Les étapes du parcours',
    code: { tab: 'Code', say: 'Un fichier ne donne que du texte. Le premier travail consiste à en faire des nombres.', prints: 'Affiche' },
    pipeline: {
      tab: 'Pipeline', say: 'Six commandes arrivent. Le pipeline en garde quatre et dit pourquoi il a rejeté les deux autres.',
      order: 'commande', customer: 'client', amount: 'montant', result: 'résultat', kept: 'gardée',
    },
    model: {
      tab: 'Modèle', say: 'Répondre toujours la durée moyenne donne 11,0 minutes d’erreur par livraison. Un premier modèle, 4,2.',
      actual: 'Minutes réelles', predicted: 'Minutes prédites', perfect: 'Prédiction parfaite', guess: 'Toujours répondre 40',
      alt: 'Nuage de points des minutes prédites en fonction des minutes réelles. Les points du modèle suivent la droite de la prédiction parfaite, alors que la moyenne est une ligne plate à 40 minutes.',
    },
    from: 'Extrait de la leçon {lesson}, cours {course}',
  },
  outcomes: {
    head: 'Ce que vous saurez faire',
    lead: 'Le résultat affiché à côté de chaque ligne vient d’une leçon DEMLX. C’est vous qui écrivez le code qui le produit.',
    items: [
      'Nettoyer un fichier et justifier chaque ligne écartée',
      'Répondre à une question qui demande plusieurs tables',
      'Charger deux fois les mêmes données sans doublons',
      'Repérer un modèle qui a seulement mémorisé ses données d’entraînement',
    ],
    from: 'Leçon : {lesson}',
  },
  curriculum: {
    head: 'Tout le programme, leçon par leçon',
    lead: 'Deux parcours, dans l’ordre où les suivre. Ouvrez un cours pour voir chacune de ses leçons.',
    titlesNote: 'Les titres sont en anglais, comme les leçons.',
    tracks: {
      'data-engineering': { name: 'Ingénierie des données', blurb: 'Transformer des sources en désordre en tables propres, testées et dignes de confiance.' },
      'machine-learning': { name: 'Machine learning', blurb: 'Faire de ces tables des modèles qui prédisent, et juger s’ils sont bons.' },
    },
    levels: { Beginner: 'Débutant', Intermediate: 'Intermédiaire', Advanced: 'Avancé', Mixed: 'Tous niveaux' },
    courses: {
      'python-foundations': 'Écrire vos premiers programmes, puis lire avec eux des fichiers CSV et JSON.',
      'sql-fundamentals': 'De votre premier SELECT aux jointures, sous-requêtes et CTE.',
      'data-cleaning-pandas': 'Trouver les valeurs manquantes, les doublons et les mauvais types, et les corriger avec pandas.',
      'data-pipelines': 'Extraire, transformer, valider et charger des données à heure fixe, et reprendre après un échec.',
      'production-pipelines': 'Rendre les chargements répétables sans risque, rattraper l’historique et tester vos transformations.',
      'statistics-for-ml': 'Les moyennes, la dispersion, les probabilités et l’échantillonnage sur lesquels reposent les modèles.',
      'core-ml-algorithms': 'Construire régression, classification et arbres de décision, et lire leurs erreurs.',
      'training-first-model': 'Mener des données brutes jusqu’à un modèle entraîné et évalué honnêtement.',
      'models-in-production': 'Repérer les fuites de données, gérer les cas rares et le temps, suivre un modèle après sa mise en service.',
    },
    modules: n => `${n} modules`, lessons: n => `${n} leçons`, coursesN: n => `${n} cours`,
    quiz: 'Quiz du module', open: 'Les leçons s’ouvrent une fois votre compte créé.', start: 'Commencer par Python',
  },
  sample: {
    head: 'Essayez un extrait d’une vraie leçon',
    lead: 'Il vient de « Variables and Data Types », la deuxième leçon de Python Foundations, et montre la méthode : lire, voir, écrire, vérifier. Rien de ce que vous tapez ici n’est enregistré.',
    read: { t: 'Lire', p: 'L’idée d’abord, en mots simples.' },
    see: { t: 'Voir', p: 'Du code qui marche, avec son résultat.' },
    write: { t: 'Écrire', p: 'À vous, avec un indice si besoin.' },
    check: { t: 'Vérifier', p: 'Une question, et la raison derrière la réponse.' },
    prints: 'Affiche', expected: 'Résultat attendu', editor: 'Votre code',
    run: 'Vérifier mon code', hint: 'Voir un indice', hideHint: 'Masquer l’indice', reset: 'Recommencer',
    hintText: 'quantity est un nombre entier : utilisez int(). price a une partie décimale : utilisez float().',
    honest: 'DEMLX compare votre code aux étapes que demande l’exercice. Il ne l’exécute pas.',
    parts: {
      quantity: 'quantity devient un nombre', price: 'price devient un nombre',
      multiply: 'les deux sont multipliés', print: 'le total est affiché',
    },
    found: 'Les quatre étapes y sont. En Python, le résultat à obtenir est 54.0.',
    missing: 'Pas encore. Voici ce que contient votre code :',
    intPrice: 'int(price) s’arrêterait sur une ValueError, car "4.50" a une partie décimale. Utilisez float(price).',
    right: 'Exact.', wrong: 'Pas tout à fait.',
    quizNote: 'Cette question a été écrite pour cette page. Les quiz des modules restent dans les cours.',
    done: 'La suite de cette leçon vous attend dans le premier cours.', start: 'Commencer',
  },
  projects: {
    head: 'Des projets à terminer sur votre propre machine',
    lead: 'Une partie du travail se fait hors du navigateur. Ces projets viennent directement des cours, et chacun indique comment savoir que c’est réussi.',
    from: 'Dans {course}',
    pipeline: { t: 'Un pipeline qui explique ses pannes', p: 'Il vérifie que sa source est arrivée, met de côté les lignes fautives avec une raison, et charge un lot en entier ou pas du tout. S’il s’arrête, l’alerte dit ce qui a cassé et quoi faire ensuite.' },
    tests: { t: 'Des tests pour une transformation', p: 'Écrivez trois tests pour un calcul de revenus et voyez-les réussir. Puis cassez le filtre exprès et voyez-en un échouer.' },
    drift: { t: 'Une surveillance qui remarque quand les données changent', p: 'Décalez une variable de 1,5 écart-type sans toucher à l’autre. Votre rapport doit signaler la première et se taire sur la seconde.' },
    training: 'Données d’entraînement', live: 'Données réelles', shift: '+1,5 écart-type',
    driftAlt: 'Deux courbes en cloche de même forme. Les données réelles se trouvent 1,5 écart-type à droite des données d’entraînement.',
  },
  about: {
    head: 'Née à Nouakchott, pour celles et ceux qui partent de rien',
    body: 'DEMLX est une école d’ingénierie des données et de machine learning, conçue en Mauritanie. Elle est pour vous si vous n’avez jamais écrit de code, ou si vous en avez écrit sans jamais savoir quoi apprendre ensuite.',
    more: 'Les leçons sont écrites, pas filmées, et rien n’est chronométré. Arrêtez-vous quand vous voulez et reprenez au même endroit.',
    library: 'Dans la bibliothèque aujourd’hui', counted: 'Compté dans les fichiers de cours à la construction de cette page.',
    courses: 'cours', modules: 'modules', lessons: 'leçons écrites', exercises: 'exercices de code', questions: 'questions de quiz',
  },
  faq: { head: 'Les premières questions qu’on nous pose', lead: 'Ce qu’il vous faut, ce que cela couvre et ce qui n’est pas encore prêt.' },
  contact: {
    head: 'Parlez-nous',
    body: 'Envoyez-nous un message sur Instagram. C’est le seul canal ouvert aujourd’hui : il n’y a pas encore de formulaire ni d’adresse e-mail publique.',
    cta: 'Écrire à @del_xm',
    sponsorsHead: 'Partenaires',
    sponsorsBody: 'Si vous souhaitez soutenir DEMLX, écrivez au même compte.',
  },
  footer: {
    label: 'Pied de page', desc: 'L’ingénierie des données et le machine learning pour celles et ceux qui partent de zéro. Conçu à Nouakchott, en Mauritanie.',
    page: 'Sur cette page', inside: 'Dans DEMLX', insideNote: 'Connectez-vous pour les ouvrir.', account: 'Votre compte',
    about: 'À propos', contact: 'Contact et partenaires', create: 'Créer un compte', follow: 'DEMLX sur Instagram',
    path: 'Parcours', courses: 'Cours', quizzes: 'Quiz', resources: 'Ressources', writeups: 'Articles',
    rights: '© 2026 DEMLX. Tous droits réservés.',
  },
};

/** Arabic counts change the noun: 3 to 10 take the plural, 11 and up the singular. */
const arCount = (n: number, few: string, many: string) => `${n} ${n >= 3 && n <= 10 ? few : many}`;

const ar: LandingCopy = {
  title: 'تعلَّم هندسة البيانات والتعلّم الآلي من الصفر',
  nav: {
    label: 'التنقّل الرئيسي', curriculum: 'المنهج', try: 'جرِّب درسًا', projects: 'المشاريع', faq: 'الأسئلة الشائعة',
    signIn: 'تسجيل الدخول', open: 'افتح القائمة', close: 'أغلق القائمة',
  },
  hero: {
    a: 'من الصفر إلى', b: 'هندسة البيانات', and: 'و', c: 'التعلّم الآلي',
    lead: 'يعلّم DEMLX المبتدئين تمامًا تنظيف البيانات، وبناء الخطوط التي تنقلها، وتدريب النماذج عليها. تبدأ بأول سطر Python تكتبه، ثم تتابع بترتيب واضح.',
    start: 'ابدأ الآن', explore: 'تصفّح المنهج',
    note: 'لا تُشترط أي خبرة. الدروس مكتوبة بالإنجليزية.',
  },
  stages: {
    label: 'مراحل المسار',
    code: { tab: 'الكود', say: 'الملف لا يعطيك إلا نصًّا. أول مهمّة هي تحويله إلى أرقام.', prints: 'يطبع' },
    pipeline: {
      tab: 'خط البيانات', say: 'تصل ستّة طلبات، فيُبقي الخط أربعة منها ويذكر سبب رفض الاثنين الباقيين.',
      order: 'الطلب', customer: 'العميل', amount: 'المبلغ', result: 'النتيجة', kept: 'مقبول',
    },
    model: {
      tab: 'النموذج', say: 'تخمين متوسّط مدّة التوصيل يخطئ بمقدار 11.0 دقيقة، وأول نموذج يخطئ بمقدار 4.2 فقط.',
      actual: 'الدقائق الفعلية', predicted: 'الدقائق المتوقَّعة', perfect: 'التوقّع المثالي', guess: 'تخمين 40 دائمًا',
      alt: 'مخطّط نقاط للدقائق المتوقَّعة مقابل الفعلية. نقاط النموذج تتبع خط التوقّع المثالي، أمّا تخمين المتوسّط فخطّ أفقي عند 40 دقيقة.',
    },
    from: 'من درس {lesson} في مقرَّر {course}',
  },
  outcomes: {
    head: 'ما ستصبح قادرًا على فعله',
    lead: 'النتيجة بجانب كل سطر مأخوذة من درس في DEMLX، وأنت من يكتب الكود الذي يُنتجها.',
    items: [
      'تنظيف ملف مع تبرير كل صفّ استبعدته',
      'الإجابة عن سؤال يحتاج إلى أكثر من جدول',
      'تحميل البيانات نفسها مرّتين دون تكرار',
      'كشف نموذج حفظ بيانات تدريبه فحسب',
    ],
    from: 'الدرس: {lesson}',
  },
  curriculum: {
    head: 'المنهج كاملًا، درسًا درسًا',
    lead: 'مساران، بالترتيب الذي تُدرَس به المقرَّرات. افتح أي مقرَّر لترى كل دروسه.',
    titlesNote: 'العناوين بالإنجليزية لأن الدروس بالإنجليزية.',
    tracks: {
      'data-engineering': { name: 'هندسة البيانات', blurb: 'انقل البيانات من مصادر فوضوية إلى جداول نظيفة ومختبَرة يثق بها غيرك.' },
      'machine-learning': { name: 'التعلّم الآلي', blurb: 'حوِّل تلك الجداول إلى نماذج تتنبّأ، واحكم على جودتها.' },
    },
    levels: { Beginner: 'مبتدئ', Intermediate: 'متوسّط', Advanced: 'متقدّم', Mixed: 'كل المستويات' },
    courses: {
      'python-foundations': 'اكتب برامجك الأولى، ثم استعملها لقراءة ملفات CSV وJSON.',
      'sql-fundamentals': 'من أول SELECT إلى ربط الجداول والاستعلامات الفرعية وCTE.',
      'data-cleaning-pandas': 'اعثر على القيم الناقصة والمكرَّرة والأنواع الخاطئة، وأصلحها بـ pandas.',
      'data-pipelines': 'استخرج البيانات وحوِّلها وتحقَّق منها وحمِّلها وفق جدول، واستعد التشغيل بعد الفشل.',
      'production-pipelines': 'اجعل التحميل قابلًا للإعادة بأمان، وعالج الفترات السابقة، واختبر تحويلاتك.',
      'statistics-for-ml': 'المتوسّطات والتشتّت والاحتمالات والعيّنات التي تقوم عليها النماذج.',
      'core-ml-algorithms': 'ابنِ نماذج الانحدار والتصنيف وأشجار القرار، واقرأ أخطاءها.',
      'training-first-model': 'خذ البيانات الخام عبر التقسيم والقياس والتدريب حتى تقييم نزيه.',
      'models-in-production': 'اكشف تسرّب البيانات، وتعامل مع الحالات النادرة والزمن، وراقب النموذج بعد إطلاقه.',
    },
    modules: n => arCount(n, 'وحدات', 'وحدة'), lessons: n => arCount(n, 'دروس', 'درسًا'), coursesN: n => arCount(n, 'مقرَّرات', 'مقرَّرًا'),
    quiz: 'اختبار الوحدة', open: 'تُفتح الدروس بعد إنشاء حسابك.', start: 'ابدأ بلغة Python',
  },
  sample: {
    head: 'جرِّب جزءًا من درس حقيقي',
    lead: 'هذا جزء من «Variables and Data Types»، الدرس الثاني في Python Foundations، ويبيّن طريقة الدروس: اقرأ، شاهد، اكتب، تحقّق. لا يُحفظ شيء ممّا تكتبه هنا.',
    read: { t: 'اقرأ', p: 'الفكرة أولًا، بكلمات بسيطة.' },
    see: { t: 'شاهد', p: 'كود يعمل، ومعه نتيجته.' },
    write: { t: 'اكتب', p: 'دورك الآن، مع تلميح إن أردت.' },
    check: { t: 'تحقّق', p: 'سؤال، وسبب الإجابة الصحيحة.' },
    prints: 'يطبع', expected: 'النتيجة المتوقَّعة', editor: 'الكود الخاص بك',
    run: 'تحقّق من الكود', hint: 'أظهِر تلميحًا', hideHint: 'أخفِ التلميح', reset: 'ابدأ من جديد',
    hintText: 'quantity عدد صحيح، فاستعمل int(). أمّا price ففيه جزء عشري، فاستعمل float().',
    honest: 'يقارن DEMLX الكود الذي تكتبه بالخطوات التي يتطلّبها التمرين، ولا يشغّله.',
    parts: {
      quantity: 'تحويل quantity إلى رقم', price: 'تحويل price إلى رقم',
      multiply: 'ضرب القيمتين', print: 'طباعة المجموع',
    },
    found: 'الخطوات الأربع موجودة. النتيجة المطلوبة في Python هي 54.0.',
    missing: 'ليس بعد. هذا ما يتضمّنه الكود حتى الآن:',
    intPrice: 'سيتوقّف int(price) بخطأ ValueError لأن "4.50" فيه جزء عشري. استعمل float(price).',
    right: 'صحيح.', wrong: 'ليس تمامًا.',
    quizNote: 'كُتب هذا السؤال لهذه الصفحة. اختبارات الوحدات تبقى داخل المقرَّرات.',
    done: 'بقيّة هذا الدرس تنتظرك في المقرَّر الأول.', start: 'ابدأ الآن',
  },
  projects: {
    head: 'مشاريع تُنجزها على جهازك',
    lead: 'جزء من العمل لا بدّ أن يجري خارج المتصفّح. هذه المشاريع مأخوذة من المقرَّرات مباشرة، وكلٌّ منها يبيّن لك كيف تعرف أنه نجح.',
    from: 'في {course}',
    pipeline: { t: 'خط بيانات يشرح سبب توقّفه', p: 'يتأكّد من وصول المصدر، ويعزل الصفوف المعيبة مع ذكر السبب، ويحمّل الدفعة كاملة أو لا يحمّل منها شيئًا. وإن توقّف، يخبرك التنبيه بما تعطّل وبما عليك فعله.' },
    tests: { t: 'اختبارات لتحويل بيانات', p: 'اكتب ثلاثة اختبارات لحساب الإيرادات وشاهدها تنجح. ثم عطِّل المرشّح عمدًا وشاهد أحدها يفشل.' },
    drift: { t: 'مراقبة تلاحظ تغيّر البيانات', p: 'أزِح إحدى الخصائص بمقدار 1.5 انحراف معياري واترك الأخرى كما هي. على تقريرك أن ينبّه إلى الأولى ويسكت عن الثانية.' },
    training: 'بيانات التدريب', live: 'البيانات الفعلية', shift: '\u2066+1.5\u2069 انحراف معياري',
    driftAlt: 'منحنيان جرسيّان بالشكل نفسه. تقع البيانات الفعلية على بُعد 1.5 انحراف معياري إلى يمين بيانات التدريب.',
  },
  about: {
    head: 'من نواكشوط، لمن يبدأ من لا شيء',
    body: 'DEMLX مدرسة لهندسة البيانات والتعلّم الآلي، أُنشئت في موريتانيا. هي لك إن لم تكتب كودًا من قبل، أو كتبته ولم تعرف يومًا ماذا تتعلّم بعده.',
    more: 'الدروس مكتوبة لا مصوَّرة، ولا شيء محدود بزمن. توقّف متى شئت وعُد إلى المكان نفسه.',
    library: 'في المكتبة اليوم', counted: 'أُحصيت من ملفات المقرَّرات عند بناء هذه الصفحة.',
    courses: 'مقرَّرات', modules: 'وحدة', lessons: 'درسًا مكتوبًا', exercises: 'تمرينًا برمجيًّا', questions: 'سؤال اختبار',
  },
  faq: { head: 'أول ما يسأل عنه الناس', lead: 'ما تحتاج إليه، وما يغطّيه المنهج، وما لم يجهز بعد.' },
  contact: {
    head: 'تواصل معنا',
    body: 'أرسل إلينا رسالة على Instagram. هي القناة الوحيدة المفتوحة اليوم، فلا يوجد بعدُ نموذج تواصل ولا بريد إلكتروني عام.',
    cta: 'راسل \u2066@del_xm\u2069',
    sponsorsHead: 'الرعاة والشركاء',
    sponsorsBody: 'إن أردت دعم DEMLX، فراسل الحساب نفسه.',
  },
  footer: {
    label: 'تذييل الصفحة', desc: 'هندسة البيانات والتعلّم الآلي لمن يبدأ من الصفر. من نواكشوط، موريتانيا.',
    page: 'في هذه الصفحة', inside: 'داخل DEMLX', insideNote: 'سجّل الدخول لفتحها.', account: 'حسابك',
    about: 'عن DEMLX', contact: 'التواصل والرعاة', create: 'أنشئ حسابًا', follow: 'DEMLX على Instagram',
    path: 'المسار', courses: 'المقرَّرات', quizzes: 'الاختبارات', resources: 'المصادر', writeups: 'المقالات',
    rights: '© 2026 DEMLX. جميع الحقوق محفوظة.',
  },
};

export const LANDING: Record<Locale, LandingCopy> = { en, fr, ar };
