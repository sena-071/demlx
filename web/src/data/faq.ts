/* ============================================================
   DEMLX — the questions people ask before they start
   Content only, one list per language. The section that renders it
   lives in features/home/FaqSection.tsx.

   The answers live here rather than in data/locale.ts because they
   are long-form prose, not interface labels; keeping them apart
   stops the dictionary turning into an article.
   ============================================================ */

import type { FaqItem } from '@/types';
import type { Locale } from '@/services/locale';

const en: FaqItem[] = [
  {
    q: 'Do I need experience to start?',
    a: 'No. The path opens at your first line of Python and assumes nothing before it: no degree, '
      + 'no prior code, no paid tools and no cohort to wait for. A browser and an hour at a time is '
      + 'the whole entry requirement.',
  },
  {
    q: 'What language is the content in?',
    a: 'We teach with written documentation, in English, French and Arabic. Every lesson is '
      + 'readable in English right now, and the French and Arabic versions are being prepared. '
      + 'English stays alongside them either way, because it is the language of the tools, the '
      + 'error messages and the docs you will meet every day after this.',
  },
  {
    q: 'How much does it cost?',
    a: 'There is a free trial, so you can create an account and begin the path without paying. '
      + 'After the trial a paid plan is needed to carry on. Your progress is kept either way, '
      + 'and you work through the path at your own pace.',
  },
  {
    q: 'How long does it take?',
    a: 'As long as you need it to. Nothing is timed and nothing expires: progress is counted in lessons, '
      + 'exercises, quizzes and track assessments, so an hour a day moves you as surely as a whole weekend.',
  },
  {
    q: 'Do I need to install anything?',
    a: 'Not to begin. The lessons, the exercises and the quizzes all run here in the browser, so you can '
      + 'start on whatever machine you already have in front of you.',
  },
  {
    q: 'Which track should I start with?',
    a: 'Either one. Data Engineering and Machine Learning share the same foundations, so the first '
      + 'courses are identical whichever you pick. Follow the path and choose a side once the ground '
      + 'under both feels familiar.',
  },
  {
    q: 'Is there a community?',
    a: 'Yes, and it is free and open to every learner on the platform. The Discord and WhatsApp groups '
      + 'go live with the next release, and the community pages tell you the moment they open.',
  },
];

const fr: FaqItem[] = [
  {
    q: 'Faut-il de l’expérience pour commencer ?',
    a: 'Non. Le parcours démarre à votre première ligne de Python et ne suppose rien avant : '
      + 'ni diplôme, ni code antérieur, ni outil payant, ni promotion à attendre. '
      + 'Un navigateur et une heure à la fois suffisent.',
  },
  {
    q: 'Dans quelle langue est le contenu ?',
    a: 'Nous enseignons par la documentation écrite, en anglais, en français et en arabe. '
      + 'Chaque leçon est déjà lisible en anglais, et les versions française et arabe sont '
      + 'en préparation. L’anglais reste présent dans tous les cas, car c’est la langue des '
      + 'outils, des messages d’erreur et de la documentation que vous croiserez tous les jours ensuite.',
  },
  {
    q: 'Combien cela coûte-t-il ?',
    a: 'Il y a un essai gratuit : vous pouvez créer un compte et commencer le parcours sans payer. '
      + 'Après l’essai, un abonnement est nécessaire pour continuer. Votre progression est '
      + 'conservée dans tous les cas, et vous avancez à votre rythme.',
  },
  {
    q: 'Combien de temps faut-il ?',
    a: 'Le temps qu’il vous faudra. Rien n’est chronométré et rien n’expire : la progression '
      + 'se compte en leçons, exercices, quiz et évaluations de parcours, si bien qu’une heure '
      + 'par jour vous mène aussi sûrement qu’un week-end entier.',
  },
  {
    q: 'Dois-je installer quelque chose ?',
    a: 'Pas pour commencer. Les leçons, les exercices et les quiz s’exécutent ici, dans le '
      + 'navigateur ; vous pouvez donc démarrer sur la machine que vous avez déjà sous la main.',
  },
  {
    q: 'Par quel parcours commencer ?',
    a: 'L’un ou l’autre. L’ingénierie des données et l’apprentissage automatique partagent '
      + 'les mêmes fondations : les premiers cours sont identiques quel que soit votre choix. Suivez le '
      + 'parcours et choisissez un camp quand le terrain vous sera familier des deux côtés.',
  },
  {
    q: 'Y a-t-il une communauté ?',
    a: 'Oui, gratuite et ouverte à tous les apprenants de la plateforme. Les groupes Discord et '
      + 'WhatsApp ouvriront avec la prochaine version, et les pages communauté vous préviendront '
      + 'dès leur ouverture.',
  },
];

const ar: FaqItem[] = [
  {
    q: 'هل أحتاج خبرة سابقة للبدء؟',
    a: 'لا. يبدأ المسار من أول سطر Python تكتبه، ولا يفترض شيئًا قبله: لا شهادة، ولا برمجة سابقة، '
      + 'ولا أدوات مدفوعة، ولا دفعة تنتظر انطلاقها. متصفّح وساعة في كل مرّة هو كل ما يلزم.',
  },
  {
    q: 'بأي لغة المحتوى؟',
    a: 'نُدرّس عبر وثائق مكتوبة بالإنجليزية والفرنسية والعربية. كل درس متاح بالإنجليزية الآن، '
      + 'والنسختان الفرنسية والعربية قيد الإعداد. تبقى الإنجليزية حاضرة في الحالتين، لأنها لغة الأدوات '
      + 'ورسائل الخطأ والتوثيق الذي ستتعامل معه يوميًا بعد ذلك.',
  },
  {
    q: 'كم تبلغ التكلفة؟',
    a: 'هناك فترة تجريبية مجانية، فتستطيع إنشاء حساب وبدء المسار دون دفع. بعدها يلزم اشتراك لمواصلة '
      + 'الطريق. يُحفظ تقدّمك في الحالتين، وتتقدّم في المسار بالوتيرة التي تناسبك.',
  },
  {
    q: 'كم يستغرق الأمر؟',
    a: 'بالقدر الذي تحتاجه. لا شيء مؤقّت ولا شيء ينتهي: يُحتسب التقدّم بالدروس والتمارين والاختبارات '
      + 'وتقييمات المسار، فساعة في اليوم تُوصلك كما يوصلك أسبوع كامل.',
  },
  {
    q: 'هل أحتاج إلى تثبيت شيء؟',
    a: 'ليس للبداية. الدروس والتمارين والاختبارات تعمل هنا في المتصفّح، فتستطيع الانطلاق من الجهاز '
      + 'الموجود أمامك الآن.',
  },
  {
    q: 'بأي مسار أبدأ؟',
    a: 'بأيّهما شئت. هندسة البيانات والتعلّم الآلي يشتركان في الأساسيات نفسها، فالمقرَّرات الأولى واحدة '
      + 'مهما اخترت. اتبع المسار واختر جهة حين تصبح الأرضية مألوفة لديك في الاثنين.',
  },
  {
    q: 'هل هناك مجتمع؟',
    a: 'نعم، وهو مجاني ومفتوح لكل متعلّم على المنصّة. مجموعتا Discord وWhatsApp تنطلقان مع الإصدار '
      + 'القادم، وصفحات المجتمع ستخبرك لحظة فتحهما.',
  },
];

export const FAQ: Record<Locale, FaqItem[]> = { en, fr, ar };
