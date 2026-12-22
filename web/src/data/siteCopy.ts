/* ============================================================
   DEMLX — words for the contact form, Cookie settings and the legal
   links, in the three languages (the rest of the home is data/locale.ts).
   Every state the form can be in has its own line, and none of them says
   a message went anywhere unless the server said so.
   ============================================================ */
import { useLocale } from '@/hooks/useLocale';
import type { Locale } from '@/services/locale';

export interface SiteCopy {
  contact: {
    emailLabel: string; phoneLabel: string; locationLabel: string; location: string; followLabel: string; linkSoon: string;
    socialOpens: string; formLabel: string; name: string; namePh: string; email: string; emailPh: string;
    message: string; messagePh: string; send: string; sending: string; errName: string; errEmail: string;
    errMessage: string; alertTitle: string; alertBody: string; checkLabel: string; checkLoading: string; checkLoadFailed: string;
    checkRetrying: string; checkRetry: string; checkSetup: string; checkUnsupported: string; checkOff: string; checkTurnOn: string;
    checkSettings: string; checkMissing: string; checkExpired: string; checkServerExpired: string; checkFailed: string; sendOff: string;
    sendNeeds: string; sentHead: string; sentBody: string; another: string; errInvalid: string; errTooLarge: string;
    errRate: string; errOffline: string; errUnavailable: string; errServer: string; reference: string;
  };
  cookies: {
    title: string; intro: string; on: string; necessaryHead: string; necessaryBody: string;
    fontsHead: string; fontsBody: string; checkHead: string; checkBody: string; checkToggle: string;
    reject: string; accept: string; save: string; close: string; policy: string;
  };
  legal: { cookies: string; privacy: string; terms: string; column: string; };
}

const en: SiteCopy = {
  contact: {
    emailLabel: 'Email',
    phoneLabel: 'Call us',
    locationLabel: 'Location',
    location: 'Nouakchott, Mauritania',
    followLabel: 'Follow us',
    linkSoon: 'not available yet',
    socialOpens: 'DEMLX on {name} (opens in a new tab)',
    formLabel: 'Send us a message',
    name: 'Your name',
    namePh: 'First and last name…',
    email: 'Your email',
    emailPh: 'name@example.com',
    message: 'Your message',
    messagePh: 'A question, an idea, a sponsorship request…',
    send: 'Send message',
    sending: 'Sending…',
    errName: 'Enter your name, 2 to 80 characters.',
    errEmail: 'Enter an email address such as name@example.com.',
    errMessage: 'Write at least 10 characters, and no more than 2,000.',
    alertTitle: 'Almost.',
    alertBody: 'Check the highlighted fields, then send again.',
    checkLabel: 'Human check',
    checkLoading: 'Loading the check…',
    checkLoadFailed: 'The check could not load. Check your connection, then try again.',
    checkRetrying: 'The check did not complete. It tries again by itself.',
    checkRetry: 'Try again',
    checkSetup: 'The check is not set up for this site address yet, so the form cannot send from here.',
    checkUnsupported: 'This browser cannot run the check. Try another browser.',
    checkOff: 'The human check is turned off in Cookie Settings, so the form cannot send.',
    checkTurnOn: 'Turn it on',
    checkSettings: 'Cookie Settings',
    checkMissing: 'Complete the check above the button first.',
    checkExpired: 'The check expired and is renewing. Complete it again if asked.',
    checkServerExpired: 'The check had expired. It has been reset: complete it again, then send.',
    checkFailed: 'The check was not accepted. It has been reset: complete it again, then send.',
    sendOff: 'Sending is not switched on yet: the contact server is still being connected.',
    sendNeeds: 'Fill in the three fields and complete the check to send.',
    sentHead: 'Message sent.',
    sentBody: 'The DEMLX server confirmed it has your message. We will answer at the email address you gave.',
    another: 'Write another message',
    errInvalid: 'The server could not accept the message as written. Check the fields and try again.',
    errTooLarge: 'The message is too long to send. Shorten it and try again.',
    errRate: 'Too many messages from this connection. You can send again in {s} s.',
    errOffline: 'You seem to be offline. Your message is still here: send it again once you are connected.',
    errUnavailable: 'The contact service is not available right now. Your message is still here: try again later.',
    errServer: 'Something went wrong on our side. Your message is still here: try again.',
    reference: 'Reference',
  },
  cookies: {
    title: 'Cookie Settings',
    intro: 'DEMLX has no advertising and no analytics. This is everything the site keeps in your browser or loads from elsewhere.',
    on: 'Always on',
    necessaryHead: 'Needed for the site',
    necessaryBody: 'Your language and theme and, in this preview, your practice session and progress, kept in this browser’s storage so the site works the way you left it. They are not sent anywhere.',
    fontsHead: 'Fonts',
    fontsBody: 'The typefaces load from Google Fonts, which receives your IP address to deliver them. No cookies are set for them.',
    checkHead: 'Cloudflare Turnstile',
    checkBody: 'The human check on the contact form, loaded only there. Cloudflare receives your IP address and details about your browser to tell a person from a bot, under its own privacy policy. Turned off, the form cannot send; you can still email or call us.',
    checkToggle: 'Allow Cloudflare Turnstile',
    reject: 'Reject optional',
    accept: 'Allow all',
    save: 'Save choices',
    close: 'Close',
    policy: 'Privacy Policy (draft)',
  },
  legal: { cookies: 'Cookie Settings', privacy: 'Privacy Policy', terms: 'Terms of Use', column: 'Legal & Privacy' },
};

const fr: SiteCopy = {
  contact: {
    emailLabel: 'E-mail',
    phoneLabel: 'Appelez-nous',
    locationLabel: 'Adresse',
    location: 'Nouakchott, Mauritanie',
    followLabel: 'Suivez-nous',
    linkSoon: 'pas encore disponible',
    socialOpens: 'DEMLX sur {name} (s’ouvre dans un nouvel onglet)',
    formLabel: 'Envoyez-nous un message',
    name: 'Votre nom',
    namePh: 'Prénom et nom…',
    email: 'Votre e-mail',
    emailPh: 'nom@exemple.com',
    message: 'Votre message',
    messagePh: 'Une question, une idée, une demande de partenariat…',
    send: 'Envoyer le message',
    sending: 'Envoi…',
    errName: 'Indiquez votre nom, de 2 à 80 caractères.',
    errEmail: 'Saisissez une adresse e-mail comme nom@exemple.com.',
    errMessage: 'Écrivez au moins 10 caractères, et pas plus de 2 000.',
    alertTitle: 'Presque.',
    alertBody: 'Vérifiez les champs signalés, puis renvoyez.',
    checkLabel: 'Vérification humaine',
    checkLoading: 'Chargement de la vérification…',
    checkLoadFailed: 'La vérification n’a pas pu se charger. Vérifiez votre connexion, puis réessayez.',
    checkRetrying: 'La vérification n’a pas abouti. Elle réessaie d’elle-même.',
    checkRetry: 'Réessayer',
    checkSetup: 'La vérification n’est pas encore configurée pour cette adresse du site : le formulaire ne peut pas envoyer d’ici.',
    checkUnsupported: 'Ce navigateur ne peut pas exécuter la vérification. Essayez un autre navigateur.',
    checkOff: 'La vérification humaine est désactivée dans les paramètres des cookies : le formulaire ne peut pas envoyer.',
    checkTurnOn: 'L’activer',
    checkSettings: 'Paramètres des cookies',
    checkMissing: 'Terminez d’abord la vérification au-dessus du bouton.',
    checkExpired: 'La vérification a expiré et se renouvelle. Refaites-la si on vous le demande.',
    checkServerExpired: 'La vérification avait expiré. Elle a été réinitialisée : refaites-la, puis envoyez.',
    checkFailed: 'La vérification n’a pas été acceptée. Elle a été réinitialisée : refaites-la, puis envoyez.',
    sendOff: 'L’envoi n’est pas encore activé : le serveur de contact est en cours de raccordement.',
    sendNeeds: 'Remplissez les trois champs et terminez la vérification pour envoyer.',
    sentHead: 'Message envoyé.',
    sentBody: 'Le serveur DEMLX a confirmé la réception de votre message. Nous répondrons à l’adresse e-mail indiquée.',
    another: 'Écrire un autre message',
    errInvalid: 'Le serveur n’a pas pu accepter le message tel quel. Vérifiez les champs et réessayez.',
    errTooLarge: 'Le message est trop long pour être envoyé. Raccourcissez-le et réessayez.',
    errRate: 'Trop de messages depuis cette connexion. Vous pourrez renvoyer dans {s} s.',
    errOffline: 'Vous semblez hors ligne. Votre message est toujours là : renvoyez-le une fois connecté.',
    errUnavailable: 'Le service de contact est indisponible pour le moment. Votre message est toujours là : réessayez plus tard.',
    errServer: 'Un problème est survenu de notre côté. Votre message est toujours là : réessayez.',
    reference: 'Référence',
  },
  cookies: {
    title: 'Paramètres des cookies',
    intro: 'DEMLX n’a ni publicité ni mesure d’audience. Voici tout ce que le site conserve dans votre navigateur ou charge d’ailleurs.',
    on: 'Toujours actif',
    necessaryHead: 'Nécessaire au site',
    necessaryBody: 'Votre langue et votre thème et, dans cet aperçu, votre session d’essai et votre progression, conservés dans le stockage de ce navigateur pour que le site reste tel que vous l’avez laissé. Ils ne sont envoyés nulle part.',
    fontsHead: 'Polices',
    fontsBody: 'Les polices sont chargées depuis Google Fonts, qui reçoit votre adresse IP pour les fournir. Aucun cookie n’est déposé pour elles.',
    checkHead: 'Cloudflare Turnstile',
    checkBody: 'La vérification humaine du formulaire de contact, chargée uniquement là. Cloudflare reçoit votre adresse IP et des informations sur votre navigateur pour distinguer une personne d’un robot, selon sa propre politique de confidentialité. Désactivée, le formulaire ne peut pas envoyer ; vous pouvez toujours nous écrire ou nous appeler.',
    checkToggle: 'Autoriser Cloudflare Turnstile',
    reject: 'Refuser l’optionnel',
    accept: 'Tout autoriser',
    save: 'Enregistrer',
    close: 'Fermer',
    policy: 'Politique de confidentialité (projet)',
  },
  legal: { cookies: 'Paramètres des cookies', privacy: 'Politique de confidentialité', terms: 'Conditions d’utilisation', column: 'Juridique et confidentialité' },
};

const ar: SiteCopy = {
  contact: {
    emailLabel: 'البريد الإلكتروني',
    phoneLabel: 'اتصل بنا',
    locationLabel: 'الموقع',
    location: 'نواكشوط، موريتانيا',
    followLabel: 'تابعنا',
    linkSoon: 'غير متاح بعد',
    socialOpens: 'DEMLX على {name} (يُفتح في علامة تبويب جديدة)',
    formLabel: 'أرسل لنا رسالة',
    name: 'اسمك',
    namePh: 'الاسم واللقب…',
    email: 'بريدك الإلكتروني',
    emailPh: 'name@example.com',
    message: 'رسالتك',
    messagePh: 'سؤال، فكرة، طلب رعاية…',
    send: 'أرسل الرسالة',
    sending: 'جارٍ الإرسال…',
    errName: 'أدخل اسمك، من 2 إلى 80 حرفًا.',
    errEmail: 'أدخل بريدًا إلكترونيًا مثل name@example.com.',
    errMessage: 'اكتب 10 أحرف على الأقل، ولا تتجاوز 2000 حرف.',
    alertTitle: 'لحظة.',
    alertBody: 'راجع الحقول المُعلَّمة ثم أعد الإرسال.',
    checkLabel: 'التحقق من أنك إنسان',
    checkLoading: 'جارٍ تحميل التحقق…',
    checkLoadFailed: 'تعذّر تحميل التحقق. تأكّد من اتصالك ثم حاول مجددًا.',
    checkRetrying: 'لم يكتمل التحقق. سيُعاد تلقائيًا.',
    checkRetry: 'حاول مجددًا',
    checkSetup: 'التحقق غير مُعَدّ بعد لعنوان هذا الموقع، لذا لا يمكن الإرسال من هنا.',
    checkUnsupported: 'لا يستطيع هذا المتصفح تشغيل التحقق. جرّب متصفحًا آخر.',
    checkOff: 'التحقق من أنك إنسان متوقف في إعدادات ملفات تعريف الارتباط، لذا لا يمكن إرسال النموذج.',
    checkTurnOn: 'تشغيله',
    checkSettings: 'إعدادات ملفات تعريف الارتباط',
    checkMissing: 'أكمل التحقق فوق الزر أولًا.',
    checkExpired: 'انتهت صلاحية التحقق وهو يتجدّد. أكمله مجددًا إن طُلب منك.',
    checkServerExpired: 'كانت صلاحية التحقق قد انتهت. أُعيد ضبطه: أكمله مجددًا ثم أرسل.',
    checkFailed: 'لم يُقبَل التحقق. أُعيد ضبطه: أكمله مجددًا ثم أرسل.',
    sendOff: 'الإرسال غير مفعّل بعد: خادم التواصل قيد الربط.',
    sendNeeds: 'املأ الحقول الثلاثة وأكمل التحقق لتتمكّن من الإرسال.',
    sentHead: 'تم إرسال الرسالة.',
    sentBody: 'أكّد خادم DEMLX أن رسالتك وصلت. سنردّ على البريد الذي أدخلته.',
    another: 'اكتب رسالة أخرى',
    errInvalid: 'تعذّر على الخادم قبول الرسالة كما كُتبت. راجع الحقول ثم حاول مجددًا.',
    errTooLarge: 'الرسالة أطول من أن تُرسَل. اختصرها ثم حاول مجددًا.',
    errRate: 'رسائل كثيرة من هذا الاتصال. يمكنك الإرسال مجددًا بعد {s} ثانية.',
    errOffline: 'يبدو أنك غير متصل بالإنترنت. رسالتك ما زالت هنا: أعد إرسالها بعد عودة الاتصال.',
    errUnavailable: 'خدمة التواصل غير متاحة الآن. رسالتك ما زالت هنا: حاول لاحقًا.',
    errServer: 'حدث خطأ من جهتنا. رسالتك ما زالت هنا: حاول مجددًا.',
    reference: 'المرجع',
  },
  cookies: {
    title: 'إعدادات ملفات تعريف الارتباط',
    intro: 'لا تستخدم DEMLX إعلانات ولا أدوات تحليل. هذا كل ما يحفظه الموقع في متصفحك أو يحمّله من مكان آخر.',
    on: 'مفعّل دائمًا',
    necessaryHead: 'ضروري لعمل الموقع',
    necessaryBody: 'لغتك ومظهر الموقع، وفي هذه النسخة التجريبية جلسة التجربة وتقدّمك، تُحفَظ في تخزين هذا المتصفح ليبقى الموقع كما تركته. لا تُرسَل إلى أي مكان.',
    fontsHead: 'الخطوط',
    fontsBody: 'تُحمَّل الخطوط من Google Fonts التي تتلقّى عنوان IP الخاص بك لتقديمها. لا تُوضَع أي ملفات تعريف ارتباط لأجلها.',
    checkHead: 'Cloudflare Turnstile',
    checkBody: 'التحقق من أنك إنسان في نموذج التواصل، ويُحمَّل هناك فقط. تتلقّى Cloudflare عنوان IP ومعلومات عن متصفحك لتمييز الإنسان من البرامج الآلية، وفق سياسة الخصوصية الخاصة بها. عند إيقافه لا يمكن إرسال النموذج، ويمكنك دائمًا مراسلتنا أو الاتصال بنا.',
    checkToggle: 'السماح بـ Cloudflare Turnstile',
    reject: 'رفض الاختياري',
    accept: 'السماح بالكل',
    save: 'حفظ الاختيارات',
    close: 'إغلاق',
    policy: 'سياسة الخصوصية (مسوّدة)',
  },
  legal: { cookies: 'إعدادات ملفات تعريف الارتباط', privacy: 'سياسة الخصوصية', terms: 'شروط الاستخدام', column: 'القانونية والخصوصية' },
};

/* French puts a no-break space before ? ! : ; and inside guillemets */
export function frenchSpaces<T>(value: T): T {
  if (typeof value === 'string') return value.replace(/ ([?!:;\u00BB])/g, '\u00A0$1').replace(/\u00AB /g, '\u00AB\u00A0') as T;
  if (Array.isArray(value)) return value.map(frenchSpaces) as T;
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, frenchSpaces(v)])) as T;
  }
  return value;
}

const COPY: Record<Locale, SiteCopy> = { en, fr: frenchSpaces(fr), ar };

export function useSiteCopy(): SiteCopy {
  return COPY[useLocale()];
}

/* the number the owner chose to publish; tel: needs it without spaces */
export const PHONE = { display: '+222 42 72 85 82', tel: '+22242728582' };
