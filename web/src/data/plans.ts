/* ============================================================
   DEMLX — plans, in three languages
   The pricing section on the home page, the inquiry each plan's button
   starts in the contact form, and what Mentor says about a learner's
   allowance. The prices and features are the owner's (pricing brief,
   2026-12-23).

   What is NOT here: anything that decides who gets what. Plans,
   entitlements, referral rewards and the Mentor allowance are worked out
   by the API; the interface only shows what the API reports
   (services/plan.ts). Sign-up and payment are not open yet, so every
   plan's button leads to the contact form, and the section says so.

   The French and Arabic were written for this interface, not translated
   word for word; a native speaker should read them before launch.
   ============================================================ */
import { useLocale } from '@/hooks/useLocale';
import { frenchSpaces } from '@/data/siteCopy';
import type { Locale } from '@/services/locale';

export type PlanId = 'free' | 'pro' | 'referral';

/** A line in a plan's list; `fine` is a short qualification under it. */
export interface PlanFeature { t: string; fine?: string }

export interface PlanCopy {
  id: PlanId;
  name: string;
  /** the large figure: a price, or what a referral earns */
  price: string;
  /** beside the figure: how long, how often, or per what */
  per: string;
  desc: string;
  /** one line under the figure, when the plan needs saying plainly what it is */
  note?: string;
  features: PlanFeature[];
  cta: string;
  /** what the contact form's message starts as, when it is still empty */
  ask: string;
}

export interface PlansCopy {
  spec: string;
  head: string;
  body: string;
  plans: [PlanCopy, PlanCopy, PlanCopy];
  /** sign-up and payment are not open: where the buttons lead, said once */
  soon: string;
  member: string;
  signIn: string;
  /** read to screen readers before each plan's list */
  includes: string;
  mentor: MentorPlanCopy;
  verify: VerifyCopy;
}

/** The public page a certificate's QR code opens (pages/Verify.tsx). */
export interface VerifyCopy {
  title: string;
  /** heard, not seen: the heading over the answer */
  result: string;
  lead: string;
  checking: string;
  found: string;
  kind: string;
  name: string;
  subject: string;
  issued: string;
  id: string;
  meaning: string;
  missing: string;
  unavailable: string;
  sample: string;
  home: string;
}

/** Mentor's allowance lines. {n} and {total} are numbers the API reports. */
export interface MentorPlanCopy {
  welcome: string;
  left: string;
  used: string;
  seePlans: string;
  /** Pro and Referral Pro, when the shared capacity is used up for now */
  busy: string;
  /** how long until it can be asked again; {when} is a relative time */
  busyWhen: string;
  busyLater: string;
  /** Referral Pro only: when the earned Pro time ends */
  until: string;
  fairUse: string;
  /** shown on the sample states the preview build can display */
  sample: string;
}

const en: PlansCopy = {
  spec: 'pricing',
  head: 'Choose how you learn.',
  body: 'Start with the foundations, unlock the full experience, or earn Pro by inviting friends.',
  plans: [
    {
      id: 'free',
      name: 'Free',
      price: '$0',
      per: 'Forever',
      desc: 'Build your foundations at your own pace.',
      features: [
        { t: 'Complete Python Foundations course' },
        { t: 'Complete Statistics for ML course' },
        { t: 'All quizzes for these two courses' },
        { t: 'Full progress tracking for both courses' },
        { t: 'Access to all challenges' },
        { t: 'Certificates of participation' },
        { t: '3 AI Mentor questions in total' },
      ],
      cta: 'Get started',
      ask: 'Hello, I would like to start with the Free plan. Please let me know when sign-up opens.',
    },
    {
      id: 'pro',
      name: 'DEMLX Pro',
      price: '$4',
      per: '/ month',
      desc: 'Unlock your full learning potential.',
      features: [
        { t: 'Access to all courses' },
        { t: 'All modules and lessons' },
        { t: 'All exercises and quizzes' },
        { t: 'All assessments' },
        { t: 'Full learning progress tracking' },
        { t: 'Advanced projects' },
        { t: 'Access to all challenges' },
        { t: 'Premium participation certificate design' },
        { t: 'Extended AI Mentor access', fine: 'Under fair use, within shared AI capacity' },
      ],
      cta: 'Get Pro',
      ask: 'Hello, I am interested in DEMLX Pro ($4 / month). Please let me know how to subscribe when it opens.',
    },
    {
      id: 'referral',
      name: 'Referral Pro',
      price: '7\u00A0days',
      per: 'of Pro per qualified referral',
      desc: 'Invite friends. Unlock Pro. Grow together.',
      note: 'A way to earn Pro, not another subscription.',
      features: [
        { t: 'Personal referral link' },
        { t: '7 free days of Pro per qualified referral' },
        { t: 'Stackable referral rewards' },
        { t: 'All Pro features during active access' },
        { t: 'Premium participation certificate design' },
        { t: 'No payment required' },
      ],
      cta: 'Invite friends',
      ask: 'Hello, I would like to earn Pro by inviting friends. Please let me know how referrals will work.',
    },
  ],
  soon: 'Sign-up and payment are not open yet. Each button takes you to the contact form, so you can tell us which plan you want.',
  member: 'Already have an account?',
  signIn: 'Sign in',
  includes: 'Includes',
  mentor: {
    welcome: 'Welcome to DEMLX Mentor! Your Free plan includes {total} questions. Use them whenever you need help with your learning journey.',
    left: 'Questions left: {n} of {total}',
    used: 'You’ve used your {total} free Mentor questions. Unlock Pro or earn Pro by inviting friends to continue learning with your AI Mentor.',
    seePlans: 'See plans',
    busy: 'Mentor has reached its fair-use limit for now. Pro gives extended access, shared fairly between learners, so it rests for a while when that shared capacity runs out. Your Pro access is unchanged.',
    busyWhen: 'You can ask again {when}.',
    busyLater: 'You can ask again a little later.',
    until: 'Your Pro time from referrals is active until {date}.',
    fairUse: 'Extended access, under fair use',
    sample: 'sample',
  },
  verify: {
    title: 'Verify a certificate',
    result: 'Result',
    lead: 'Check a DEMLX certificate of participation by its ID.',
    checking: 'Checking this certificate…',
    found: 'DEMLX issued this certificate.',
    kind: 'Certificate of Participation',
    name: 'Issued to',
    subject: 'Earned on',
    issued: 'Issued',
    id: 'Certificate ID',
    meaning: 'It records participation and completed coursework. It is not an accredited academic qualification or a professional certification.',
    missing: 'No certificate has this ID. Check that it was entered in full. A certificate is also removed when its owner deletes their account.',
    unavailable: 'Certificates cannot be checked on this site yet. Please try again later.',
    sample: 'This is the sample DEMLX uses to show its certificate designs. It was not issued to anyone, so there is nothing to verify.',
    home: 'Back to DEMLX',
  },
};

const fr: PlansCopy = {
  spec: 'tarifs',
  head: 'Choisissez votre façon d’apprendre.',
  body: 'Commencez par les fondations, débloquez l’expérience complète, ou obtenez Pro en invitant vos amis.',
  plans: [
    {
      id: 'free',
      name: 'Gratuit',
      price: '0\u00A0$',
      per: 'pour toujours',
      desc: 'Posez vos bases à votre rythme.',
      features: [
        { t: 'Le cours Python Foundations en entier' },
        { t: 'Le cours Statistics for ML en entier' },
        { t: 'Tous les quiz de ces deux cours' },
        { t: 'Le suivi complet de votre progression dans les deux cours' },
        { t: 'L’accès à tous les défis' },
        { t: 'Des certificats de participation' },
        { t: '3 questions au Mentor IA au total' },
      ],
      cta: 'Commencer',
      ask: 'Bonjour, je souhaite commencer avec la formule gratuite. Merci de me prévenir à l’ouverture des inscriptions.',
    },
    {
      id: 'pro',
      name: 'DEMLX Pro',
      price: '4\u00A0$',
      per: '/ mois',
      desc: 'Débloquez tout votre potentiel d’apprentissage.',
      features: [
        { t: 'L’accès à tous les cours' },
        { t: 'Tous les modules et toutes les leçons' },
        { t: 'Tous les exercices et tous les quiz' },
        { t: 'Toutes les évaluations' },
        { t: 'Le suivi complet de votre progression' },
        { t: 'Des projets avancés' },
        { t: 'L’accès à tous les défis' },
        { t: 'Le design premium du certificat de participation' },
        { t: 'Un accès étendu au Mentor IA', fine: 'Usage raisonnable, dans la limite de la capacité IA partagée' },
      ],
      cta: 'Passer à Pro',
      ask: 'Bonjour, DEMLX Pro (4\u00A0$ / mois) m’intéresse. Merci de m’indiquer comment m’abonner dès que ce sera possible.',
    },
    {
      id: 'referral',
      name: 'Pro par parrainage',
      price: '7\u00A0jours',
      per: 'de Pro par parrainage validé',
      desc: 'Invitez vos amis. Débloquez Pro. Progressez ensemble.',
      note: 'Une façon d’obtenir Pro, pas un abonnement de plus.',
      features: [
        { t: 'Un lien de parrainage personnel' },
        { t: '7 jours de Pro offerts par parrainage validé' },
        { t: 'Des récompenses de parrainage cumulables' },
        { t: 'Toutes les fonctionnalités Pro pendant l’accès actif' },
        { t: 'Le design premium du certificat de participation' },
        { t: 'Aucun paiement requis' },
      ],
      cta: 'Inviter des amis',
      ask: 'Bonjour, je souhaite obtenir Pro en invitant des amis. Merci de m’expliquer comment fonctionnera le parrainage.',
    },
  ],
  soon: 'L’inscription et le paiement ne sont pas encore ouverts. Chaque bouton vous mène au formulaire de contact, pour nous dire quelle formule vous intéresse.',
  member: 'Vous avez déjà un compte ?',
  signIn: 'Se connecter',
  includes: 'Comprend',
  mentor: {
    welcome: 'Bienvenue dans DEMLX Mentor ! Votre formule gratuite comprend {total} questions. Utilisez-les dès que vous avez besoin d’aide dans votre apprentissage.',
    left: 'Questions restantes : {n} sur {total}',
    used: 'Vous avez utilisé vos {total} questions gratuites au Mentor. Passez à Pro, ou obtenez Pro en invitant des amis, pour continuer à apprendre avec votre Mentor IA.',
    seePlans: 'Voir les formules',
    busy: 'Le Mentor a atteint sa limite d’usage raisonnable pour le moment. Pro donne un accès étendu, partagé équitablement entre les apprenants : il marque une pause quand cette capacité commune est épuisée. Votre accès Pro reste inchangé.',
    busyWhen: 'Vous pourrez reposer une question {when}.',
    busyLater: 'Vous pourrez reposer une question un peu plus tard.',
    until: 'Votre accès Pro obtenu par parrainage est actif jusqu’au {date}.',
    fairUse: 'Accès étendu, usage raisonnable',
    sample: 'exemple',
  },
  verify: {
    title: 'Vérifier un certificat',
    result: 'Résultat',
    lead: 'Vérifiez un certificat de participation DEMLX grâce à son identifiant.',
    checking: 'Vérification en cours…',
    found: 'Ce certificat a bien été délivré par DEMLX.',
    kind: 'Certificat de participation',
    name: 'Délivré à',
    subject: 'Obtenu pour',
    issued: 'Délivré le',
    id: 'Identifiant du certificat',
    meaning: 'Il atteste une participation et un travail accompli. Ce n’est ni un diplôme reconnu ni une certification professionnelle.',
    missing: 'Aucun certificat ne porte cet identifiant. Vérifiez qu’il a été saisi en entier. Un certificat est aussi supprimé quand son titulaire supprime son compte.',
    unavailable: 'Les certificats ne peuvent pas encore être vérifiés sur ce site. Merci de réessayer plus tard.',
    sample: 'Ceci est l’exemple que DEMLX utilise pour présenter ses modèles de certificat. Il n’a été délivré à personne : il n’y a rien à vérifier.',
    home: 'Retour à DEMLX',
  },
};

const ar: PlansCopy = {
  spec: 'الأسعار',
  head: 'اختر طريقتك في التعلّم.',
  body: 'ابدأ بالأساسيات، أو افتح التجربة الكاملة، أو احصل على Pro بدعوة أصدقائك.',
  plans: [
    {
      id: 'free',
      name: 'مجاني',
      price: '$0',
      per: 'دائمًا',
      desc: 'ابنِ أساسك بالسرعة التي تناسبك.',
      features: [
        { t: 'دورة Python Foundations كاملة' },
        { t: 'دورة Statistics for ML كاملة' },
        { t: 'جميع الاختبارات القصيرة لهاتين الدورتين' },
        { t: 'تتبّع كامل لتقدّمك في الدورتين' },
        { t: 'الوصول إلى جميع التحديات' },
        { t: 'شهادات مشاركة' },
        { t: '3 أسئلة للمرشد الذكي إجمالًا' },
      ],
      cta: 'ابدأ الآن',
      ask: 'مرحبًا، أودّ البدء بالخطة المجانية. أرجو إعلامي عند فتح التسجيل.',
    },
    {
      id: 'pro',
      name: 'DEMLX Pro',
      price: '$4',
      per: 'شهريًا',
      desc: 'أطلق إمكاناتك في التعلّم كاملة.',
      features: [
        { t: 'الوصول إلى جميع الدورات' },
        { t: 'جميع الوحدات والدروس' },
        { t: 'جميع التمارين والاختبارات القصيرة' },
        { t: 'جميع التقييمات' },
        { t: 'تتبّع كامل لتقدّمك في التعلّم' },
        { t: 'مشاريع متقدّمة' },
        { t: 'الوصول إلى جميع التحديات' },
        { t: 'تصميم مميّز لشهادة المشاركة' },
        { t: 'وصول موسّع إلى المرشد الذكي', fine: 'وفق الاستخدام العادل وضمن السعة المشتركة للذكاء الاصطناعي' },
      ],
      cta: 'احصل على Pro',
      ask: 'مرحبًا، يهمّني DEMLX Pro (‏4$ شهريًا). أرجو إعلامي بطريقة الاشتراك عند إتاحته.',
    },
    {
      id: 'referral',
      name: 'Pro بالإحالة',
      price: '7\u00A0أيام',
      per: 'من Pro لكل إحالة مؤهَّلة',
      desc: 'ادعُ أصدقاءك. افتح Pro. تقدّموا معًا.',
      note: 'طريقة لكسب Pro، وليست اشتراكًا آخر.',
      features: [
        { t: 'رابط إحالة شخصي' },
        { t: '7 أيام مجانية من Pro لكل إحالة مؤهَّلة' },
        { t: 'مكافآت إحالة قابلة للتراكم' },
        { t: 'جميع ميزات Pro طوال مدة الوصول النشط' },
        { t: 'تصميم مميّز لشهادة المشاركة' },
        { t: 'لا يلزم أي دفع' },
      ],
      cta: 'ادعُ أصدقاءك',
      ask: 'مرحبًا، أودّ الحصول على Pro عبر دعوة أصدقائي. أرجو إخباري بكيفية عمل الإحالات.',
    },
  ],
  soon: 'التسجيل والدفع غير متاحين بعد. يقودك كل زر إلى نموذج التواصل لتخبرنا بالخطة التي تريدها.',
  member: 'لديك حساب بالفعل؟',
  signIn: 'تسجيل الدخول',
  includes: 'تشمل',
  mentor: {
    welcome: 'مرحبًا بك في DEMLX Mentor! تشمل خطتك المجانية {total} أسئلة. استخدمها متى احتجت إلى مساعدة في رحلتك التعليمية.',
    left: 'الأسئلة المتبقية: {n} من {total}',
    used: 'لقد استخدمت أسئلتك المجانية الـ{total} للمرشد. افتح Pro أو احصل عليه بدعوة أصدقائك لتواصل التعلّم مع مرشدك الذكي.',
    seePlans: 'عرض الخطط',
    busy: 'بلغ المرشد حدّ الاستخدام العادل حاليًا. يمنحك Pro وصولًا موسّعًا يُتقاسَم بإنصاف بين المتعلّمين، لذا يتوقف قليلًا حين تنفد هذه السعة المشتركة. وصولك إلى Pro لم يتغيّر.',
    busyWhen: 'يمكنك أن تسأل مجددًا {when}.',
    busyLater: 'يمكنك أن تسأل مجددًا بعد قليل.',
    until: 'وصولك إلى Pro من الإحالات نشط حتى {date}.',
    fairUse: 'وصول موسّع وفق الاستخدام العادل',
    sample: 'مثال',
  },
  verify: {
    title: 'التحقق من شهادة',
    result: 'النتيجة',
    lead: 'تحقّق من شهادة مشاركة صادرة عن DEMLX عبر معرّفها.',
    checking: 'جارٍ التحقق من الشهادة…',
    found: 'أصدرت DEMLX هذه الشهادة.',
    kind: 'شهادة مشاركة',
    name: 'صادرة باسم',
    subject: 'نالها في',
    issued: 'تاريخ الإصدار',
    id: 'معرّف الشهادة',
    meaning: 'تثبت المشاركة وإنجاز العمل المطلوب. وليست مؤهلًا أكاديميًا معتمدًا ولا شهادة مهنية.',
    missing: 'لا توجد شهادة بهذا المعرّف. تأكّد من إدخاله كاملًا. تُحذف الشهادة أيضًا عندما يحذف صاحبها حسابه.',
    unavailable: 'لا يمكن التحقق من الشهادات على هذا الموقع بعد. يُرجى المحاولة لاحقًا.',
    sample: 'هذا هو المثال الذي تستخدمه DEMLX لعرض تصاميم شهاداتها. لم يصدر لأي شخص، لذا لا يوجد ما يمكن التحقق منه.',
    home: 'العودة إلى DEMLX',
  },
};

const PLANS: Record<Locale, PlansCopy> = { en, fr: frenchSpaces(fr), ar };

export function usePlansCopy(): PlansCopy {
  return PLANS[useLocale()];
}

/** Fills {name} slots; numbers and dates come formatted from the caller. */
export function fill(text: string, values: Record<string, string | number>): string {
  return text.replace(/\{(\w+)\}/g, (all, key: string) => (key in values ? String(values[key]) : all));
}
