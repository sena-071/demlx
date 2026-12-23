import { lazy, Suspense } from 'react';
import { Navigate, Route, Routes, useLocation } from 'react-router-dom';
import type { ReactElement } from 'react';
import { AppLayout } from '@/components/layout/AppLayout';
import { AuthLayout } from '@/components/layout/AuthLayout';
import { PublicLayout } from '@/components/layout/PublicLayout';
import { PageLoading } from '@/components/ui/Skeleton';
import { useSession } from '@/hooks/useSession';
import Home from '@/pages/Home';

/* Everything except the landing page is code split: a visitor who only
   reads the home page never downloads the product. */
const About = lazy(() => import('@/pages/About'));
const Legal = lazy(() => import('@/pages/Legal'));
const Verify = lazy(() => import('@/pages/Verify'));
const Mentor = lazy(() => import('@/pages/Mentor'));
const Assessments = lazy(() => import('@/pages/Assessments'));
const Challenges = lazy(() => import('@/pages/Challenges'));
const CourseDetail = lazy(() => import('@/pages/CourseDetail'));
const Courses = lazy(() => import('@/pages/Courses'));
const Events = lazy(() => import('@/pages/Events'));
const Guide = lazy(() => import('@/pages/Guide'));
const Leaderboard = lazy(() => import('@/pages/Leaderboard'));
const LessonPage = lazy(() => import('@/pages/LessonPage'));
const NotFound = lazy(() => import('@/pages/NotFound'));
const Overview = lazy(() => import('@/pages/Overview'));
const Path = lazy(() => import('@/pages/Path'));
const Profile = lazy(() => import('@/pages/Profile'));
const Notifications = lazy(() => import('@/pages/Notifications'));
const QuizRunner = lazy(() => import('@/pages/QuizRunner'));
const Quizzes = lazy(() => import('@/pages/Quizzes'));
const Register = lazy(() => import('@/pages/Register'));
const Resources = lazy(() => import('@/pages/Resources'));
const WriteUps = lazy(() => import('@/pages/WriteUps'));
const SignIn = lazy(() => import('@/pages/SignIn'));

/**
 * PHASE NOTE: the gate reads the simulated session. When real auth lands,
 * this is the one component that has to learn about it.
 */
function RequireSession({ children }: { children: ReactElement }) {
  const session = useSession();
  const location = useLocation();
  if (!session) {
    const next = encodeURIComponent(location.pathname + location.search);
    return <Navigate to={`/login?next=${next}`} replace />;
  }
  return children;
}

export function AppRoutes() {
  return (
    <Suspense fallback={<PageLoading />}>
      <Routes>
        {/* public site */}
        <Route element={<PublicLayout />}>
          <Route path="/" element={<Home />} />
          {/* drafts, marked as such on the page (data/legal.ts) */}
          <Route path="/privacy" element={<Legal doc="privacy" />} />
          <Route path="/terms" element={<Legal doc="terms" />} />
          {/* where a certificate's QR code leads; public, no sign-in */}
          <Route path="/verify/:id" element={<Verify />} />
        </Route>

        {/* sign in and register */}
        <Route element={<AuthLayout />}>
          <Route path="/login" element={<SignIn />} />
          <Route path="/register" element={<Register />} />
        </Route>

        {/* the product */}
        <Route element={<RequireSession><AppLayout /></RequireSession>}>
          <Route path="/path" element={<Path />} />
          <Route path="/courses" element={<Courses />} />
          <Route path="/guide" element={<Guide />} />
          <Route path="/courses/:courseId" element={<CourseDetail />} />
          <Route path="/lessons/:lessonId" element={<LessonPage />} />
          <Route path="/quizzes" element={<Quizzes />} />
          <Route path="/quizzes/:quizId" element={<QuizRunner />} />
          <Route path="/assessments" element={<Assessments />} />
          <Route path="/assessments/:trackId" element={<QuizRunner mode="assessment" />} />
          <Route path="/overview" element={<Overview />} />
          <Route path="/challenges" element={<Challenges />} />
          <Route path="/events" element={<Events />} />
          <Route path="/leaderboard" element={<Leaderboard />} />
          <Route path="/resources" element={<Resources />} />
          <Route path="/write-ups" element={<WriteUps />} />
          <Route path="/about" element={<About />} />
          <Route path="/mentor" element={<Mentor />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/notifications" element={<Notifications />} />
        </Route>

        <Route path="*" element={<NotFound />} />
      </Routes>
    </Suspense>
  );
}
