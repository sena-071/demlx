/* The DEMLX mark: an isometric block cut through by a play triangle.
   Drawn inline rather than loaded as an image so it stays crisp at every
   size, needs no request, and takes its colour from the brand red the
   wordmark already uses. */
export function BrandMark({ className }: { className?: string }) {
  return (
    <svg
      className={className}
      viewBox="0 0 74.38 100"
      fill="currentColor"
      aria-hidden="true"
      focusable="false"
    >
      <path d="M11.96 55.06L1.31 60.45L0 60.18L0 35.48L2.76 33.38L26.28 20.5L26.28 3.29L26.81 0L74.38 27.73L74.38 72.67L27.86 100L26.41 100L26.41 86.73L25.89 85.94L12.75 85.68L12.22 85.15L12.48 58.08L23.92 51.91L26.41 51.25L26.68 74.9L27.46 75.16L73.72 47.83L31.67 23.39L26.81 21.16L26.68 47.04L25.89 47.96Z" />
    </svg>
  );
}
