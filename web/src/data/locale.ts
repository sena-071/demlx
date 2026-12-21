/* ============================================================
   DEMLX — copy shared across pages, in three languages
   Sign in, the not-found page, the skip link and the library counts.
   The home page's own copy is in data/landing.ts.
   One shape, three fills. Adding a language means adding one entry; the
   type makes a missing string a build error rather than a blank on the
   page.

   NOTE: the French and Arabic here were written for this interface, not
   machine-translated word for word — the English is idiomatic and a
   literal rendering would read badly. They should still be read by a
   native speaker before launch, Arabic especially.
   ============================================================ */
import type { Locale } from '@/services/locale';

export interface HomeCopy {
  auth: {
    head: string; lead: string; email: string; password: string; forgot: string;
    keep: string; submit: string; or: string; google: string; newHere: string; create: string;
    badTitle: string; badBody: string; badEmail: string; badPassword: string;
    back: string;
  };
  lost: { title: string; body: string; back: string; path: string };
  stats: string[];
  a11y: { skip: string };
}

const en: HomeCopy = {
  auth: {
    head: 'Welcome back', lead: 'Sign in to continue.',
    email: 'Email', password: 'Password', forgot: 'Forgot password?',
    keep: 'Keep me signed in on this device', submit: 'Sign in', or: 'or',
    google: 'Continue with Google', newHere: 'New here?', create: 'Create an account',
    badTitle: 'That did not work.', badBody: 'Check the email and password and try again.',
    badEmail: 'Enter a valid email address.', badPassword: 'Passwords are at least 8 characters.',
    back: 'Back to home',
  },
  stats: ['courses', 'written lessons', 'code exercises', 'quiz questions'],
  a11y: { skip: 'Skip to content' },
  lost: {
    title: 'There is nothing at this address.',
    body: 'The link may be out of date. Everything published is reachable from the path and the course library.',
    back: 'Back to home', path: 'Back to the path',
  },
};

const fr: HomeCopy = {
  auth: {
    head: 'Bon retour', lead: 'Connectez-vous pour continuer.',
    email: 'E-mail', password: 'Mot de passe', forgot: 'Mot de passe oublié ?',
    keep: 'Rester connecté sur cet appareil', submit: 'Se connecter', or: 'ou',
    google: 'Continuer avec Google', newHere: 'Nouveau ici ?', create: 'Créer un compte',
    badTitle: 'Cela n’a pas fonctionné.', badBody: 'Vérifiez l’e-mail et le mot de passe, puis réessayez.',
    badEmail: 'Saisissez une adresse e-mail valide.', badPassword: 'Le mot de passe fait au moins 8 caractères.',
    back: 'Retour à l\u2019accueil',
  },
  stats: ['cours', 'le\u00E7ons \u00E9crites', 'exercices de code', 'questions de quiz'],
  a11y: { skip: 'Aller au contenu' },
  lost: {
    title: '\u00C0 cette adresse, il n\u2019y a rien.',
    body: 'Le lien est peut-\u00EAtre p\u00E9rim\u00E9. Tout ce qui est publi\u00E9 se retrouve depuis le parcours et la biblioth\u00E8que de cours.',
    back: 'Retour \u00E0 l\u2019accueil', path: 'Retour au parcours',
  },
};

const ar: HomeCopy = {
  auth: {
    head: 'أهلًا بعودتك', lead: 'سجّل الدخول للمتابعة.',
    email: 'البريد الإلكتروني', password: 'كلمة المرور', forgot: 'نسيت كلمة المرور؟',
    keep: 'أبقِني مسجَّلًا على هذا الجهاز', submit: 'تسجيل الدخول', or: 'أو',
    google: 'المتابعة عبر Google', newHere: 'جديد هنا؟', create: 'أنشئ حسابًا',
    badTitle: 'تعذّر تسجيل الدخول.', badBody: 'تأكّد من البريد وكلمة المرور ثم أعد المحاولة.',
    badEmail: 'أدخل بريدًا إلكترونيًّا صحيحًا.', badPassword: 'كلمة المرور 8 أحرف على الأقل.',
    back: 'العودة إلى الرئيسية',
  },
  stats: ['مقرَّرات', 'دروس مكتوبة', 'تمارين برمجية', 'أسئلة اختبار'],
  a11y: { skip: 'تخطَّ إلى المحتوى' },
  lost: {
    title: 'لا يوجد شيء على هذا العنوان.',
    body: 'قد يكون الرابط قديمًا. كل ما هو منشور يمكن الوصول إليه من المسار ومن مكتبة المقرَّرات.',
    back: 'العودة إلى الرئيسية', path: 'العودة إلى المسار',
  },
};

export const HOME_COPY: Record<Locale, HomeCopy> = { en, fr, ar };
