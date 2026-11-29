/* ============================================================
   DEMLX — the public home page, in three languages
   One shape, three fills. Adding a language means adding one entry; the
   type makes a missing string a build error rather than a blank on the
   page.

   NOTE: the French and Arabic here were written for this interface, not
   machine-translated word for word — the English is idiomatic and a
   literal rendering would read badly. They should still be read by a
   native speaker before launch, Arabic especially.
   ============================================================ */
import type { Locale } from '@/services/locale';

interface Pair { t: string; p: string }

/** A rail stage: the lowercase tag above the heading, then heading and body. */
interface Stage { tag: string; t: string; p: string }

export interface HomeCopy {
  nav: { route: string; sponsors: string; faq: string; contact: string; signIn: string; menu: string };
  hero: { lead: string; cta: string; a: string; b: string; and: string; c: string };
  /** the phone under the headline, described for screen readers */
  stage: { label: string };
  pillars: { head: string; lead: string; items: Pair[] };
  route: { spec: string; head: string; lead: string };
  flow: { head: string; steps: Pair[]; offer: Pair[] };
  about: { head: string; facts: Pair[]; body: string };
  /** the small labels above the section headings */
  eyebrows: { pillars: string; flow: string; about: string };
  catalog: {
    spec: string; head: string; lead: string; all: string;
    tracks: Record<'Data Engineering' | 'Machine Learning', string>;
    levels: Record<'Beginner' | 'Intermediate' | 'Advanced' | 'Mixed', string>;
    modules: string; lessons: string; open: string; loading: string;
  };
  join: { spec: string; head: string; lead: string; cta: string; alt: string; points: string[] };
  sponsors: { spec: string; head: string; cta: string };
  faq: { spec: string; head: string; lead: string; askHead: string; askBody: string; askCta: string };
  footer: { desc: string; learn: string; materials: string; explore: string };
  auth: {
    head: string; lead: string; email: string; password: string; forgot: string;
    keep: string; submit: string; or: string; google: string; newHere: string; create: string;
    badTitle: string; badBody: string; badEmail: string; badPassword: string;
    back: string;
  };
  lost: { title: string; body: string; back: string; path: string };
  stages: Stage[];
  stats: string[];
  contact: {
    spec: string; head: string; lead: string; note: string;
    name: string; namePh: string; email: string; emailPh: string;
    message: string; messagePh: string; send: string;
    alertTitle: string; alertBody: string;
    errName: string; errEmail: string; errMessage: string;
    sentHead: string; sentBody: string; another: string; toast: string;
    emailCard: string; locationCard: string; socialCard: string; location: string;
  };
  a11y: { skip: string };
  links: {
    courses: string; quizzes: string; assessments: string; resources: string;
    writeups: string; path: string; rights: string; tagline: string;
  };
}

const en: HomeCopy = {
  nav: { route: 'Route', sponsors: 'Sponsors', faq: 'FAQ', contact: 'Contact', signIn: 'Sign in', menu: 'Menu' },
  hero: {
    a: 'From Zero to', b: 'Data Engineering', and: 'and', c: 'Machine Learning',
    lead: 'One ordered path through Python, SQL, pipelines and machine learning. Plain language, the right order, and something to build at every step.',
    cta: 'Start learning',
  },
  stage: {
    label: 'The DEMLX app on a phone, open on the lesson What Is a Data Pipeline?, with its exercise being solved, between a data pipeline and a brain.',
  },
  pillars: {
    head: 'Built for people who are starting from nothing.',
    lead: 'The whole path covers three things: the data work, the models built on top of it, and the proof that you can do both.',
    items: [
      { t: 'Data engineering', p: 'Collect it, clean it, move it, schedule it. The unglamorous work that every model quietly depends on.' },
      { t: 'Machine learning', p: 'Features, models, evaluation. How to build something that predicts, and how to tell whether it is any good.' },
      { t: 'Practice and proof', p: 'Exercises, quizzes, challenges and track assessments, so progress is measured rather than assumed.' },
    ],
  },
  route: { spec: 'the route', head: 'Five stages, one direction.', lead: 'Each stage builds on the one before it, so nothing arrives before you can use it.' },
  flow: {
    head: 'Every lesson has the same shape, so you always know where you are.',
    steps: [
      { t: 'Read', p: 'A short explanation in plain words, with the idea stated before the syntax.' },
      { t: 'See', p: 'Real code you can follow line by line, with its output right beside it.' },
      { t: 'Write', p: 'An exercise you solve yourself, checked against the expected result.' },
      { t: 'Check', p: 'A quiz to close the module, with an explanation behind every answer.' },
    ],
    offer: [
      { t: 'A single path', p: 'Course order decided for you, with your position saved as you go.' },
      { t: 'Exercises that check themselves', p: 'Starter code, a hint when you want one, and the expected output to match.' },
      { t: 'Track assessments', p: 'Questions pulled from a whole track, so nothing is memorised in order.' },
      { t: 'A community', p: 'Challenges, a monthly leaderboard, and people working through the same stage.' },
    ],
  },
  about: {
    head: 'About DEMLX',
    facts: [
      { t: 'First of its kind in Mauritania', p: 'Powering our country’s AI future.' },
      { t: 'Free trial, then paid', p: 'Start without paying. A plan is needed to carry on.' },
      { t: 'English, French and Arabic', p: 'Learn in the language you actually think in.' },
      { t: 'No clocks, no deadlines', p: 'Take as long as a topic needs. Nothing here is timed.' },
    ],
    body: 'DEMLX is a school for data engineering and machine learning, built in Mauritania for people starting without a background in either. Every course is written from scratch and ordered the way the work actually happens, so you always know what comes next and why you are learning it.',
  },
  eyebrows: { pillars: 'what you learn', flow: 'how it works', about: 'who we are' },
  catalog: {
    spec: 'the catalogue', head: 'Courses written from the first line.',
    lead: 'Every course on the route, in the order you take them. Pick a track to narrow it down.',
    all: 'All courses', tracks: { 'Data Engineering': 'Data engineering', 'Machine Learning': 'Machine learning' },
    levels: { Beginner: 'Beginner', Intermediate: 'Intermediate', Advanced: 'Advanced', Mixed: 'Mixed' },
    modules: 'modules', lessons: 'lessons', open: 'Start this course', loading: 'Loading the catalogue…',
  },
  join: {
    spec: 'start today', head: 'Your first lesson is one click away.',
    lead: 'Create an account and open Python from the very first line. No background needed.',
    cta: 'Create a free account', alt: 'See the route',
    points: ['Free trial', 'English, French, Arabic', 'Learn at your own pace'],
  },
  sponsors: { spec: 'sponsors', head: 'Support the next generation of tech talent', cta: 'Become a sponsor' },
  faq: {
    spec: 'faq', head: 'What you’re probably wondering',
    lead: 'Short answers about how DEMLX works, what it costs and what you need in front of you before the first lesson.',
    askHead: 'Have a different question? Still confused? Feel free to ask.',
    askBody: 'Every message reaches us, and every message gets an answer.',
    askCta: 'Ask us',
  },
  footer: {
    desc: 'We build AI enthusiasts. Curious beginners in, confident builders out. No experience needed.',
    learn: 'Learn', materials: 'Materials', explore: 'Explore',
  },

  auth: {
    head: 'Welcome back', lead: 'Sign in to continue.',
    email: 'Email', password: 'Password', forgot: 'Forgot password?',
    keep: 'Keep me signed in on this device', submit: 'Sign in', or: 'or',
    google: 'Continue with Google', newHere: 'New here?', create: 'Create an account',
    badTitle: 'That did not work.', badBody: 'Check the email and password and try again.',
    badEmail: 'Enter a valid email address.', badPassword: 'Passwords are at least 8 characters.',
    back: 'Back to home',
  },
  stages: [
    { tag: 'foundations', t: 'Learn to write code', p: 'Python from the very first line. Variables, control flow, functions and the data structures the rest of the route is written in.' },
    { tag: 'data', t: 'Make raw data usable', p: 'Query it with SQL other people can rely on, then face the messy reality with pandas: missing values, duplicate rows, types nobody documented.' },
    { tag: 'pipelines', t: 'Make it run without you', p: 'Move data from source to destination the same way twice: extract, transform, load, test, and put the whole thing on a schedule.' },
    { tag: 'models', t: 'Teach a model to predict', p: 'The statistics you genuinely use, then the core algorithms explained with code rather than notation: regression, classification, trees.' },
    { tag: 'proof', t: 'Show what you can do', p: 'Evaluate a model honestly, finish the track assessment, and walk away with work you can put in front of somebody and defend.' },
  ],
  stats: ['courses', 'written lessons', 'code exercises', 'quiz questions'],
  contact: {
    spec: 'contact', head: 'Reach out to us', lead: 'Have a question or an idea? Drop us a message.',
    note: 'we reply within two working days',
    name: 'Your name', namePh: 'Your name', email: 'Email', emailPh: 'Your email',
    message: 'Message', messagePh: 'What\u2019s on your mind', send: 'Send message',
    alertTitle: 'Almost.', alertBody: 'Check the highlighted fields and send again.',
    errName: 'Tell us who you are.', errEmail: 'Enter a valid email address.',
    errMessage: 'A little more detail, please.',
    sentHead: 'Message sent',
    sentBody: 'We reply within two working days. In this preview the message is not delivered yet, it will be once the backend is connected.',
    another: 'Write another', toast: 'Thanks. Your message is queued.',
    emailCard: 'Email', locationCard: 'Location', socialCard: 'Follow DEMLX on socials',
    location: 'Nouakchott, Mauritania',
  },
  a11y: { skip: 'Skip to content' },
  links: {
    courses: 'Courses', quizzes: 'Quizzes', assessments: 'Assessments', resources: 'Resources',
    writeups: 'Write-ups', path: 'Path',
    rights: '\u00A9 2026 DEMLX All Rights Reserved', tagline: 'Building Elite Data Engineers',
  },
  lost: {
    title: 'There is nothing at this address.',
    body: 'The link may be out of date. Everything published is reachable from the path and the course library.',
    back: 'Back to home', path: 'Back to the path',
  },
};

const fr: HomeCopy = {
  nav: { route: 'Parcours', sponsors: 'Partenaires', faq: 'FAQ', contact: 'Contact', signIn: 'Se connecter', menu: 'Menu' },
  hero: {
    a: 'De zéro à', b: 'l’ingénierie des données', and: 'et au', c: 'machine learning',
    lead: 'Un parcours ordonné à travers Python, SQL, les pipelines et le machine learning. Un langage clair, le bon ordre, et quelque chose à construire à chaque étape.',
    cta: 'Commencer',
  },
  stage: {
    label: 'L\u2019application DEMLX sur un t\u00e9l\u00e9phone, ouverte sur la le\u00e7on \u00ab What Is a Data Pipeline? \u00bb dont l\u2019exercice est r\u00e9solu, entre un pipeline de donn\u00e9es et un cerveau.',
  },
  pillars: {
    head: 'Conçu pour celles et ceux qui partent de zéro.',
    lead: 'Le parcours couvre trois choses : le travail sur les données, les modèles qu’on bâtit dessus, et la preuve que vous savez faire les deux.',
    items: [
      { t: 'Ingénierie des données', p: 'Collecter, nettoyer, déplacer, planifier. Le travail ingrat dont chaque modèle dépend en silence.' },
      { t: 'Machine learning', p: 'Variables, modèles, évaluation. Comment construire quelque chose qui prédit, et comment savoir si c’est bon.' },
      { t: 'Pratique et preuve', p: 'Exercices, quiz, défis et évaluations de parcours : la progression se mesure au lieu de se supposer.' },
    ],
  },
  route: { spec: 'le parcours', head: 'Cinq étapes, une seule direction.', lead: 'Chaque étape s’appuie sur la précédente : rien n’arrive avant que vous puissiez vous en servir.' },
  flow: {
    head: 'Chaque leçon a la même forme, pour que vous sachiez toujours où vous en êtes.',
    steps: [
      { t: 'Lire', p: 'Une explication courte, en mots simples, où l’idée vient avant la syntaxe.' },
      { t: 'Voir', p: 'Du vrai code à suivre ligne par ligne, avec son résultat juste à côté.' },
      { t: 'Écrire', p: 'Un exercice que vous résolvez vous-même, vérifié face au résultat attendu.' },
      { t: 'Vérifier', p: 'Un quiz pour clore le module, avec une explication derrière chaque réponse.' },
    ],
    offer: [
      { t: 'Un seul parcours', p: 'L’ordre des cours est décidé pour vous, et votre position est enregistrée au fil de l’eau.' },
      { t: 'Des exercices qui se corrigent', p: 'Un code de départ, un indice si vous en voulez un, et le résultat attendu à obtenir.' },
      { t: 'Évaluations de parcours', p: 'Des questions tirées de tout un parcours : rien ne s’apprend par cœur dans l’ordre.' },
      { t: 'Une communauté', p: 'Des défis, un classement mensuel, et des gens qui avancent à la même étape que vous.' },
    ],
  },
  about: {
    head: 'À propos de DEMLX',
    facts: [
      { t: 'Une première en Mauritanie', p: 'Au service de l’avenir de l’IA dans notre pays.' },
      { t: 'Essai gratuit, puis payant', p: 'Commencez sans payer. Un abonnement est nécessaire pour continuer.' },
      { t: 'Anglais, français et arabe', p: 'Apprenez dans la langue dans laquelle vous pensez vraiment.' },
      { t: 'Ni horloge, ni échéance', p: 'Prenez le temps qu’un sujet demande. Rien ici n’est chronométré.' },
    ],
    body: 'DEMLX est une école d’ingénierie des données et de machine learning, née en Mauritanie pour celles et ceux qui démarrent sans bagage dans l’un ni dans l’autre. Chaque cours est écrit de zéro et ordonné comme le travail se fait réellement : vous savez toujours ce qui vient ensuite, et pourquoi vous l’apprenez.',
  },
  eyebrows: { pillars: 'ce que vous apprenez', flow: 'comment ça marche', about: 'qui sommes-nous' },
  catalog: {
    spec: 'le catalogue', head: 'Des cours écrits dès la première ligne.',
    lead: 'Tous les cours du parcours, dans l’ordre où vous les suivez. Choisissez une filière pour affiner.',
    all: 'Tous les cours', tracks: { 'Data Engineering': 'Ingénierie des données', 'Machine Learning': 'Machine learning' },
    levels: { Beginner: 'Débutant', Intermediate: 'Intermédiaire', Advanced: 'Avancé', Mixed: 'Mixte' },
    modules: 'modules', lessons: 'leçons', open: 'Commencer ce cours', loading: 'Chargement du catalogue…',
  },
  join: {
    spec: 'commencez aujourd’hui', head: 'Votre première leçon est à un clic.',
    lead: 'Créez un compte et ouvrez Python dès la première ligne. Aucun prérequis.',
    cta: 'Créer un compte gratuit', alt: 'Voir le parcours',
    points: ['Essai gratuit', 'Anglais, français, arabe', 'À votre rythme'],
  },
  sponsors: { spec: 'partenaires', head: 'Soutenez la prochaine génération de talents tech', cta: 'Devenir partenaire' },
  faq: {
    spec: 'faq', head: 'Ce que vous vous demandez sans doute',
    lead: 'Des réponses courtes sur le fonctionnement de DEMLX, son coût, et ce qu’il vous faut devant vous avant la première leçon.',
    askHead: 'Une autre question ? Encore un doute ? Écrivez-nous.',
    askBody: 'Chaque message nous parvient, et chaque message reçoit une réponse.',
    askCta: 'Posez votre question',
  },
  footer: {
    desc: 'Nous formons des passionnés d’IA. Des débutants curieux à l’entrée, des bâtisseurs sûrs d’eux à la sortie. Aucune expérience requise.',
    learn: 'Apprendre', materials: 'Ressources', explore: 'Explorer',
  },

  auth: {
    head: 'Bon retour', lead: 'Connectez-vous pour continuer.',
    email: 'E-mail', password: 'Mot de passe', forgot: 'Mot de passe oublié ?',
    keep: 'Rester connecté sur cet appareil', submit: 'Se connecter', or: 'ou',
    google: 'Continuer avec Google', newHere: 'Nouveau ici ?', create: 'Créer un compte',
    badTitle: 'Cela n’a pas fonctionné.', badBody: 'Vérifiez l’e-mail et le mot de passe, puis réessayez.',
    badEmail: 'Saisissez une adresse e-mail valide.', badPassword: 'Le mot de passe fait au moins 8 caractères.',
    back: 'Retour à l\u2019accueil',
  },
  stages: [
    { tag: 'fondations', t: '\u00C9crire du code', p: 'Python d\u00E8s la premi\u00E8re ligne. Variables, structures de contr\u00F4le, fonctions et les structures de donn\u00E9es dans lesquelles tout le reste est \u00E9crit.' },
    { tag: 'donn\u00E9es', t: 'Rendre les donn\u00E9es exploitables', p: 'Les interroger en SQL de mani\u00E8re fiable, puis affronter le r\u00E9el avec pandas : valeurs manquantes, doublons, types que personne n\u2019a document\u00E9s.' },
    { tag: 'pipelines', t: 'Faire tourner sans vous', p: 'D\u00E9placer les donn\u00E9es de la source \u00E0 la destination de la m\u00EAme fa\u00E7on \u00E0 chaque fois : extraire, transformer, charger, tester, puis planifier le tout.' },
    { tag: 'mod\u00E8les', t: 'Apprendre \u00E0 un mod\u00E8le \u00E0 pr\u00E9dire', p: 'Les statistiques dont vous vous servez vraiment, puis les algorithmes expliqu\u00E9s avec du code plut\u00F4t qu\u2019avec des formules : r\u00E9gression, classification, arbres.' },
    { tag: 'preuve', t: 'Montrer ce que vous savez faire', p: '\u00C9valuer un mod\u00E8le honn\u00EAtement, terminer l\u2019\u00E9valuation du parcours, et repartir avec un travail que vous pouvez pr\u00E9senter et d\u00E9fendre.' },
  ],
  stats: ['cours', 'le\u00E7ons \u00E9crites', 'exercices de code', 'questions de quiz'],
  contact: {
    spec: 'contact', head: 'Contactez-nous', lead: 'Une question ou une id\u00E9e ? \u00C9crivez-nous.',
    note: 'nous r\u00E9pondons sous deux jours ouvr\u00E9s',
    name: 'Votre nom', namePh: 'Votre nom', email: 'E-mail', emailPh: 'Votre e-mail',
    message: 'Message', messagePh: 'Dites-nous tout', send: 'Envoyer le message',
    alertTitle: 'Presque.', alertBody: 'V\u00E9rifiez les champs signal\u00E9s et renvoyez.',
    errName: 'Dites-nous qui vous \u00EAtes.', errEmail: 'Saisissez une adresse e-mail valide.',
    errMessage: 'Un peu plus de d\u00E9tail, s\u2019il vous pla\u00EEt.',
    sentHead: 'Message envoy\u00E9',
    sentBody: 'Nous r\u00E9pondons sous deux jours ouvr\u00E9s. Dans cet aper\u00E7u le message n\u2019est pas encore remis ; il le sera d\u00E8s que le serveur sera connect\u00E9.',
    another: '\u00C9crire un autre message', toast: 'Merci. Votre message est en file d\u2019attente.',
    emailCard: 'E-mail', locationCard: 'Adresse', socialCard: 'Suivez DEMLX sur les r\u00E9seaux',
    location: 'Nouakchott, Mauritanie',
  },
  a11y: { skip: 'Aller au contenu' },
  links: {
    courses: 'Cours', quizzes: 'Quiz', assessments: '\u00C9valuations', resources: 'Ressources',
    writeups: 'Articles', path: 'Parcours',
    rights: '\u00A9 2026 DEMLX \u2014 Tous droits r\u00E9serv\u00E9s',
    tagline: 'Former des ing\u00E9nieurs de donn\u00E9es d\u2019\u00E9lite',
  },
  lost: {
    title: '\u00C0 cette adresse, il n\u2019y a rien.',
    body: 'Le lien est peut-\u00EAtre p\u00E9rim\u00E9. Tout ce qui est publi\u00E9 se retrouve depuis le parcours et la biblioth\u00E8que de cours.',
    back: 'Retour \u00E0 l\u2019accueil', path: 'Retour au parcours',
  },
};

const ar: HomeCopy = {
  nav: { route: 'المسار', sponsors: 'الرعاة', faq: 'الأسئلة الشائعة', contact: 'تواصل معنا', signIn: 'تسجيل الدخول', menu: 'القائمة' },
  hero: {
    a: 'من الصفر إلى', b: 'هندسة البيانات', and: 'و', c: 'التعلّم الآلي',
    lead: 'مسار واحد مرتَّب يمرّ بـ Python وSQL وخطوط البيانات والتعلّم الآلي. شرح بلغة بسيطة، وترتيب منطقي، وعمل تطبيقي في كل خطوة.',
    cta: 'ابدأ الآن',
  },
  stage: {
    label: 'تطبيق DEMLX على هاتف، مفتوح على درس What Is a Data Pipeline? وتمرينه يُحَلّ، بين خط بيانات ودماغ.',
  },
  pillars: {
    head: 'مبنيّ لمن يبدأ من الصفر.',
    lead: 'يغطّي المسار ثلاثة محاور: التعامل مع البيانات، والنماذج التي تُبنى عليها، وإثبات أنك تُتقن الاثنين.',
    items: [
      { t: 'هندسة البيانات', p: 'جمع البيانات وتنظيفها ونقلها وجدولتها. العمل الخفيّ الذي يقوم عليه كل نموذج.' },
      { t: 'التعلّم الآلي', p: 'الخصائص والنماذج والتقييم. كيف تبني نموذجًا يتنبّأ، وكيف تحكم على جودته.' },
      { t: 'التطبيق والإثبات', p: 'تمارين واختبارات وتحديات وتقييمات، ليُقاس تقدّمك لا أن يُفترض.' },
    ],
  },
  route: { spec: 'المسار', head: 'خمس مراحل في اتجاه واحد.', lead: 'كل مرحلة تبني على سابقتها، فلا يأتيك شيء قبل أن تكون مستعدًّا له.' },
  flow: {
    head: 'كل درس بالبنية نفسها، لتعرف دائمًا أين أنت.',
    steps: [
      { t: 'اقرأ', p: 'شرح موجز بلغة بسيطة، تأتي فيه الفكرة قبل الكود.' },
      { t: 'شاهد', p: 'كود حقيقي تتابعه سطرًا بسطر، ونتيجته بجانبه.' },
      { t: 'اكتب', p: 'تمرين تحلّه بنفسك، ويُقارَن بالنتيجة المتوقَّعة.' },
      { t: 'تحقّق', p: 'اختبار يختم الوحدة، مع شرح لكل إجابة.' },
    ],
    offer: [
      { t: 'مسار واحد', p: 'ترتيب الدروس جاهز، وتقدّمك محفوظ تلقائيًّا.' },
      { t: 'تمارين تصحّح نفسها', p: 'كود بداية، وتلميح عند الحاجة، ونتيجة متوقَّعة تطابقها.' },
      { t: 'تقييمات شاملة', p: 'أسئلة من المسار كاملًا، فلا ينفع الحفظ بالترتيب.' },
      { t: 'مجتمع', p: 'تحديات، ولوحة صدارة شهرية، وزملاء في المرحلة نفسها.' },
    ],
  },
  about: {
    head: 'عن DEMLX',
    facts: [
      { t: 'الأولى من نوعها في موريتانيا', p: 'في خدمة مستقبل الذكاء الاصطناعي في بلدنا.' },
      { t: 'تجربة مجانية ثم اشتراك', p: 'ابدأ بلا دفع، ويلزم اشتراك للمتابعة.' },
      { t: 'بالإنجليزية والفرنسية والعربية', p: 'تعلَّم باللغة التي تفكّر بها.' },
      { t: 'بلا توقيت ولا مواعيد', p: 'خذ وقتك مع كل موضوع. لا شيء هنا محدود بزمن.' },
    ],
    body: 'DEMLX مدرسة لهندسة البيانات والتعلّم الآلي، أُسِّست في موريتانيا لمن يبدأ بلا خلفية سابقة في أيٍّ منهما. كل مقرَّر مكتوب من الصفر ومرتَّب بالترتيب الذي يجري به العمل فعلًا، فتعرف دائمًا ما التالي ولماذا تتعلّمه.',
  },
  eyebrows: { pillars: 'ماذا ستتعلّم', flow: 'كيف يعمل', about: 'من نحن' },
  catalog: {
    spec: 'الفهرس', head: 'مقرّرات مكتوبة من السطر الأول.',
    lead: 'كل مقرّرات المسار، بالترتيب الذي تدرسها به. اختر مسارًا لتضييق القائمة.',
    all: 'كل المقرّرات', tracks: { 'Data Engineering': 'هندسة البيانات', 'Machine Learning': 'تعلّم الآلة' },
    levels: { Beginner: 'مبتدئ', Intermediate: 'متوسط', Advanced: 'متقدّم', Mixed: 'متنوّع' },
    modules: 'وحدات', lessons: 'دروس', open: 'ابدأ هذا المقرّر', loading: 'جارٍ تحميل الفهرس…',
  },
  join: {
    spec: 'ابدأ اليوم', head: 'درسك الأول على بُعد نقرة.',
    lead: 'أنشئ حسابًا وابدأ Python من السطر الأول. لا يلزم أي خلفية سابقة.',
    cta: 'أنشئ حسابًا مجانيًا', alt: 'اطّلع على المسار',
    points: ['تجربة مجانية', 'الإنجليزية والفرنسية والعربية', 'بالسرعة التي تناسبك'],
  },
  sponsors: { spec: 'الرعاة', head: 'ادعم الجيل القادم من المواهب التقنية', cta: 'كن راعيًا' },
  faq: {
    spec: 'الأسئلة الشائعة', head: 'ما قد يدور في ذهنك',
    lead: 'إجابات موجزة عن طريقة عمل DEMLX، وتكلفته، وما تحتاجه أمامك قبل الدرس الأول.',
    askHead: 'لديك سؤال آخر؟ لا تتردّد في طرحه.',
    askBody: 'كل رسالة تصلنا، وكل رسالة تُجاب.',
    askCta: 'اسألنا',
  },
  footer: {
    desc: 'نصنع شغوفين بالذكاء الاصطناعي. يدخلون مبتدئين فضوليين، ويخرجون بناةً واثقين. لا تُشترط خبرة سابقة.',
    learn: 'تعلَّم', materials: 'المصادر', explore: 'استكشف',
  },
  auth: {
    head: 'أهلًا بعودتك', lead: 'سجّل الدخول للمتابعة.',
    email: 'البريد الإلكتروني', password: 'كلمة المرور', forgot: 'نسيت كلمة المرور؟',
    keep: 'أبقِني مسجَّلًا على هذا الجهاز', submit: 'تسجيل الدخول', or: 'أو',
    google: 'المتابعة عبر Google', newHere: 'جديد هنا؟', create: 'أنشئ حسابًا',
    badTitle: 'تعذّر تسجيل الدخول.', badBody: 'تأكّد من البريد وكلمة المرور ثم أعد المحاولة.',
    badEmail: 'أدخل بريدًا إلكترونيًّا صحيحًا.', badPassword: 'كلمة المرور 8 أحرف على الأقل.',
    back: 'العودة إلى الرئيسية',
  },
  stages: [
    { tag: 'الأساسيات', t: 'تعلَّم كتابة الكود', p: 'Python من السطر الأول. المتغيّرات والتحكّم في المسار والدوال وبنى البيانات التي يقوم عليها بقيّة المسار.' },
    { tag: 'البيانات', t: 'اجعل البيانات صالحة للاستعمال', p: 'استعلم عنها بـ SQL يعتمد عليه غيرك، ثم واجه الواقع بـ pandas: قيم ناقصة، وصفوف مكرَّرة، وأنواع لم يوثّقها أحد.' },
    { tag: 'خطوط المعالجة', t: 'اجعلها تعمل بدونك', p: 'انقل البيانات من المصدر إلى الوجهة بالطريقة نفسها كل مرّة: استخراج وتحويل وتحميل واختبار، ثم جدولة العملية كاملة.' },
    { tag: 'النماذج', t: 'علِّم نموذجًا أن يتنبّأ', p: 'الإحصاء الذي تستعمله فعلًا، ثم الخوارزميات الأساسية مشروحة بالكود لا بالرموز: الانحدار والتصنيف والأشجار.' },
    { tag: 'الإثبات', t: 'أظهِر ما تستطيع', p: 'قيِّم نموذجًا بنزاهة، وأنهِ تقييم المسار، واخرج بعمل تستطيع عرضه والدفاع عنه.' },
  ],
  stats: ['مقرَّرات', 'دروس مكتوبة', 'تمارين برمجية', 'أسئلة اختبار'],
  contact: {
    spec: 'تواصل', head: 'تواصل معنا', lead: 'لديك سؤال أو فكرة؟ اكتب لنا.',
    note: 'نردّ خلال يومَي عمل',
    name: 'اسمك', namePh: 'اسمك', email: 'البريد الإلكتروني', emailPh: 'بريدك الإلكتروني',
    message: 'الرسالة', messagePh: 'ما الذي يشغل بالك', send: 'أرسل الرسالة',
    alertTitle: 'لحظة.', alertBody: 'راجع الحقول المُعلَّمة ثم أعد الإرسال.',
    errName: 'عرِّفنا بنفسك.', errEmail: 'أدخل بريدًا إلكترونيًا صحيحًا.',
    errMessage: 'تفاصيل أكثر قليلًا، من فضلك.',
    sentHead: 'تم إرسال الرسالة',
    sentBody: 'نردّ خلال يومَي عمل. في هذه النسخة التجريبية لا تُسلَّم الرسالة بعد، وستُسلَّم فور ربط الخادم.',
    another: 'اكتب رسالة أخرى', toast: 'شكرًا. رسالتك في الانتظار.',
    emailCard: 'البريد الإلكتروني', locationCard: 'الموقع', socialCard: 'تابع DEMLX على المنصّات',
    location: 'نواكشوط، موريتانيا',
  },
  a11y: { skip: 'تخطَّ إلى المحتوى' },
  links: {
    courses: 'المقرَّرات', quizzes: 'الاختبارات', assessments: 'التقييمات', resources: 'المصادر',
    writeups: 'المقالات', path: 'المسار',
    rights: '\u00A9 2026 DEMLX جميع الحقوق محفوظة',
    tagline: 'نبني مهندسي بيانات متميّزين',
  },
  lost: {
    title: 'لا يوجد شيء على هذا العنوان.',
    body: 'قد يكون الرابط قديمًا. كل ما هو منشور يمكن الوصول إليه من المسار ومن مكتبة المقرَّرات.',
    back: 'العودة إلى الرئيسية', path: 'العودة إلى المسار',
  },
};

export const HOME_COPY: Record<Locale, HomeCopy> = { en, fr, ar };
