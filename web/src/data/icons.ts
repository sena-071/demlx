/* ============================================================
   DEMLX — icon set
   One map for the whole product, so a component asks for a meaning
   ("path", "quiz") and never an icon name. Lucide draws every UI icon; the
   only exceptions are the social logos, which Lucide does not carry and
   which are inlined in BrandGlyphs.
   ============================================================ */
import {
  Rocket,
  Award, Bell, BookMarked, BookOpen, Brain, BrushCleaning, ChartColumn, Check, ChevronDown, ChevronLeft, ChevronRight, CircleAlert,
  CircleCheck, Clock, Code, Compass, Copy,
  Database, Download, ExternalLink, Eye, EyeOff, FileCode2, FileText, Flag,
  Flame, FolderOpen, HandHeart, House, IdCard, Info, Lock, LogOut,
  Mail, MapPin, Megaphone, Menu, MoveLeft, Phone,
  MoveRight, Network, Pause, Play, RotateCw, Search, Send, Settings, Share2,
  Zap, Star, Sun, Moon, Target, Terminal, Trash2, Trophy, Upload, Users, Workflow, X, Calendar, Swords, UserRound, Sparkles, Lightbulb, Bug, WandSparkles, SendHorizontal, Eraser,
Blocks, CircleHelp, Crown, PencilRuler, Route, ScrollText, Sprout, Wrench,
KeyRound,
GraduationCap,
Globe,
} from 'lucide-react';
import type { ComponentType, SVGProps } from 'react';
import {
  DiscordMark, FacebookMark, GoogleMark, InstagramMark, LinkedinMark, TiktokMark, WhatsappMark, YoutubeMark,
} from '@/components/ui/BrandGlyphs';

/** Anything that draws itself into an <svg> box: a Lucide icon or a brand mark. */
export type Glyph = ComponentType<SVGProps<SVGSVGElement>>;

/*
 * Lucide carries no brand marks, so the five social networks come from
 * BrandGlyphs instead — real logos, since a camera does not read as
 * Instagram. `python` is still the nearest generic Lucide glyph.
 */
export const ICONS = {
  home: House,
  path: Route,
  courses: BookOpen,
  quiz: CircleHelp,
  assessment: ScrollText,
  challenge: Swords,
  leaderboard: Trophy,
  resources: FolderOpen,
  overview: Compass,
  events: Calendar,
  community: Users,
  profile: UserRound,
  bell: Bell,
  menu: Menu,
  close: X,
  sun: Sun,
  moon: Moon,
  arrow: MoveRight,
  back: MoveLeft,
  eye: Eye,
  eyeOff: EyeOff,
  upload: Upload,
  download: Download,
  idcard: IdCard,
  gear: Settings,
  trash: Trash2,
  chevron: ChevronDown,
  chevronR: ChevronRight,
  chevronL: ChevronLeft,
  check: Check,
  copy: Copy,
  search: Search,
  play: Play,
  pause: Pause,
  spark: Zap,
  /* the rank ladder: six emblems, one per rank, each its own shape so a
     locked rank is still recognisable rather than another padlock */
  'rank-novice': Sprout,
  'rank-apprentice': PencilRuler,
  'rank-explorer': Compass,
  'rank-builder': Blocks,
  'rank-engineer': Wrench,
  'rank-elite': Crown,
  star: Star,
  book: BookMarked,
  school: GraduationCap,
  globe: Globe,
  code: Code,
  database: Database,
  brain: Brain,
  target: Target,
  clock: Clock,
  fire: Flame,
  flag: Flag,
  logout: LogOut,
  alert: CircleAlert,
  info: Info,
  ok: CircleCheck,
  lock: Lock,
  key: KeyRound,
  certificate: Award,
  refresh: RotateCw,
  mail: Mail,
  pin: MapPin,
  phone: Phone,
  send: Send,
  external: ExternalLink,
  instagram: InstagramMark,
  linkedin: LinkedinMark,
  discord: DiscordMark,
  whatsapp: WhatsappMark,
  tiktok: TiktokMark,
  facebook: FacebookMark,
  youtube: YoutubeMark,
  google: GoogleMark,
  sponsor: HandHeart,
  launch: Rocket,
  megaphone: Megaphone,
  terminal: Terminal,
  users: Users,
  fileLines: FileText,
  broom: BrushCleaning,
  pipeline: Workflow,
  chart: ChartColumn,
  nodes: Share2,
  network: Network,
  python: FileCode2,

  /* Mentor */
  mentor: Sparkles,
  idea: Lightbulb,
  bug: Bug,
  simplify: WandSparkles,
  sendMessage: SendHorizontal,
  erase: Eraser,
} satisfies Record<string, Glyph>;

export type IconName = keyof typeof ICONS;

/** Per-course glyphs used on the course cards. */
export const COURSE_ICON: Record<string, IconName> = {
  'python-foundations': 'python',
  'sql-fundamentals': 'database',
  'data-cleaning-pandas': 'broom',
  'data-pipelines': 'pipeline',
  'statistics-for-ml': 'chart',
  'core-ml-algorithms': 'network',
  'training-first-model': 'brain',
  'production-pipelines': 'gear',
  'models-in-production': 'target',
};
