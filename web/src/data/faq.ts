/* ============================================================
   DEMLX — the questions people ask before they start
   Content only, one list per language. The section that renders it
   lives in features/home/FaqSection.tsx.

   The answers live here rather than in data/locale.ts because they
   are long-form prose, not interface labels.

   An answer states what is true today. Pricing and the community are
   not decided or not open, so both say exactly that.
   ============================================================ */

import type { FaqItem } from '@/types';
import type { Locale } from '@/services/locale';

const en: FaqItem[] = [
  {
    q: 'Do I need experience to start?',
    a: 'No. The first lesson assumes you have never written code: no degree, no earlier course and no '
      + 'group to wait for. A browser and some regular time are enough to begin.',
  },
  {
    q: 'What language are the lessons in?',
    a: 'English, for now. It is the language of the tools, the error messages and the documentation you '
      + 'will use every day. This site itself can also be read in French and Arabic.',
  },
  {
    q: 'Which track should I start with?',
    a: 'Start with Python Foundations. It opens the Data Engineering track, and the Machine Learning '
      + 'courses are written in Python too, so you need it either way. After that, follow the track that '
      + 'interests you more.',
  },
  {
    q: 'Do I need to install anything?',
    a: 'Not to read lessons or to answer exercises and quizzes: those work in the browser. DEMLX checks '
      + 'your code by comparing it with the steps the exercise needs, and does not run it. To run code '
      + 'yourself you need Python and an editor, and the setup guide inside DEMLX takes you through both.',
  },
  {
    q: 'How long does it take?',
    a: 'It depends on you. Nothing is timed and nothing expires. Progress is counted in lessons, exercises '
      + 'and quizzes finished, so short regular sessions work well.',
  },
  {
    q: 'How much does it cost?',
    a: 'You can start free: the Free plan includes Python Foundations and Statistics for ML, every challenge '
      + 'and certificates of participation. DEMLX Pro is $4 a month, or you can earn Pro by inviting friends '
      + '(7 days per qualified referral). Sign-up and payment are not open yet.',
  },
  {
    q: 'Is there a community?',
    a: 'Not yet. Discord and WhatsApp groups are planned but not open. Until then, you can reach us on '
      + 'Instagram.',
  },
];

const fr: FaqItem[] = [
  {
    q: 'Faut-il de l’expérience pour commencer ?',
    a: 'Non. La première leçon suppose que vous n’avez jamais écrit de code : ni diplôme, ni cours '
      + 'préalable, ni groupe à attendre. Un navigateur et un peu de temps régulier suffisent.',
  },
  {
    q: 'Dans quelle langue sont les leçons ?',
    a: 'En anglais, pour l’instant. C’est la langue des outils, des messages d’erreur et de la '
      + 'documentation que vous utiliserez tous les jours. Le site lui-même se lit aussi en français et en arabe.',
  },
  {
    q: 'Par quel parcours commencer ?',
    a: 'Par Python Foundations. Ce cours ouvre le parcours d’ingénierie des données, et les cours de '
      + 'machine learning sont eux aussi écrits en Python : il vous le faut dans les deux cas. Ensuite, '
      + 'suivez le parcours qui vous attire le plus.',
  },
  {
    q: 'Dois-je installer quelque chose ?',
    a: 'Pas pour lire les leçons ni pour répondre aux exercices et aux quiz : tout cela fonctionne dans le '
      + 'navigateur. DEMLX vérifie votre code en le comparant aux étapes que demande l’exercice, sans '
      + 'l’exécuter. Pour exécuter du code vous-même, il vous faut Python et un éditeur ; le guide '
      + 'd’installation de DEMLX vous accompagne pour les deux.',
  },
  {
    q: 'Combien de temps faut-il ?',
    a: 'Cela dépend de vous. Rien n’est chronométré et rien n’expire. La progression se compte en leçons, '
      + 'exercices et quiz terminés : de courtes séances régulières conviennent très bien.',
  },
  {
    q: 'Combien cela coûte-t-il ?',
    a: 'Vous pouvez commencer gratuitement\u00A0: la formule gratuite comprend Python Foundations et Statistics for ML, '
      + 'tous les défis et les certificats de participation. DEMLX Pro coûte 4\u00A0$ par mois, ou vous pouvez '
      + 'obtenir Pro en invitant des amis (7\u00A0jours par parrainage validé). L’inscription et le paiement '
      + 'ne sont pas encore ouverts.',
  },
  {
    q: 'Y a-t-il une communauté ?',
    a: 'Pas encore. Des groupes Discord et WhatsApp sont prévus, mais ils ne sont pas ouverts. En '
      + 'attendant, vous pouvez nous joindre sur Instagram.',
  },
];

const ar: FaqItem[] = [
  {
    q: 'هل أحتاج خبرة سابقة للبدء؟',
    a: 'لا. يفترض الدرس الأول أنك لم تكتب كودًا من قبل: لا شهادة ولا مقرَّر سابق ولا دفعة تنتظرها. '
      + 'يكفيك متصفّح ووقت منتظم.',
  },
  {
    q: 'بأي لغة الدروس؟',
    a: 'بالإنجليزية حاليًا، فهي لغة الأدوات ورسائل الخطأ والتوثيق الذي ستستعمله كل يوم. أمّا هذا الموقع '
      + 'فيُقرأ بالفرنسية والعربية أيضًا.',
  },
  {
    q: 'بأي مسار أبدأ؟',
    a: 'ابدأ بمقرَّر Python Foundations. به يُفتتح مسار هندسة البيانات، ومقرَّرات التعلّم الآلي مكتوبة '
      + 'بلغة Python أيضًا، فأنت تحتاجه في الحالتين. بعد ذلك تابع المسار الذي يشدّك أكثر.',
  },
  {
    q: 'هل أحتاج إلى تثبيت شيء؟',
    a: 'ليس لقراءة الدروس ولا لحلّ التمارين والاختبارات، فكلّها تعمل في المتصفّح. يتحقّق DEMLX من الكود '
      + 'بمقارنته بالخطوات التي يتطلّبها التمرين، ولا يشغّله. ولتشغيل الكود بنفسك تحتاج إلى Python ومحرّر، '
      + 'ودليل الإعداد داخل DEMLX يرافقك في الاثنين.',
  },
  {
    q: 'كم يستغرق الأمر؟',
    a: 'هذا يعتمد عليك. لا شيء محدود بزمن ولا شيء تنتهي صلاحيته. يُحتسب التقدّم بالدروس والتمارين '
      + 'والاختبارات التي أنهيتها، والجلسات القصيرة المنتظمة مناسبة جدًّا.',
  },
  {
    q: 'كم تبلغ التكلفة؟',
    a: 'يمكنك البدء مجانًا: تشمل الخطة المجانية دورتي Python Foundations وStatistics for ML وجميع التحديات '
      + 'وشهادات المشاركة. سعر DEMLX Pro هو ‏4$ شهريًا، ويمكنك أيضًا الحصول على Pro بدعوة أصدقائك '
      + '(7 أيام لكل إحالة مؤهَّلة). التسجيل والدفع غير متاحين بعد.',
  },
  {
    q: 'هل هناك مجتمع؟',
    a: 'ليس بعد. مجموعتا Discord وWhatsApp مخطَّط لهما لكنهما غير مفتوحتين. إلى ذلك الحين يمكنك '
      + 'مراسلتنا على Instagram.',
  },
];

export const FAQ: Record<Locale, FaqItem[]> = { en, fr, ar };
