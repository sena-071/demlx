
/* D, E, M and L exactly as the header sets them (Plus Jakarta Sans 700 at
   its -.01em tracking), as outlines: 1000 units to the em, baseline at 908.
   Outlines rather than text, so the word always fills its width and cannot
   clip or wrap while a web font is still loading, or if it never does. */
const DEML = 'M72 908V163H315Q433 163 520 210Q608 258 656 342Q704 425 704 535Q704 644 656 728Q608 813 520 860Q433 908 315 908ZM208 788H318Q394 788 450 756Q505 725 536 668Q567 612 567 535Q567 457 536 401Q505 345 450 314Q394 283 318 283H208ZM802 908V163H1297V283H938V474H1277V594H938V788H1297V908ZM1387 908V163H1517L1796 542H1734L2007 163H2137V908H2000V318L2053 331L1770 708H1754L1478 331L1523 318V908ZM2270 908V163H2406V788H2725V908Z';

const CAP_TOP = 163;
const CAP_HEIGHT = 745;
/* The brand X as the logo draws it (Brand.tsx: X_PATH), built the same way
   (flat ends on the cap line and the baseline, the arms crossing at the
   middle) but with lighter arms: 24 units across where the logo's are 30,
   so an arm is as heavy as the stems of D, E, M and L beside it (about 135
   units across, as theirs are) rather than half as heavy again. */
const X_PATH = 'M0 0h24l26 41.05L76 0h24L62 60l38 60H76l-26 -41.05L24 120H0l38-60z';
const X_STROKE = 2;
/* scaled so its outer edges meet the cap line and the baseline */
const X_SCALE = CAP_HEIGHT / (120 + X_STROKE);
const X_LEFT = 2821;
const X_RIGHT = X_LEFT + (100 + X_STROKE) * X_SCALE;

/** The DEMLX wordmark as the closing line of the public pages, set large
    and quiet: home-refine.css tones it into the footer's background and
    fades it out towards the bottom edge. All five letters are one solid
    tone: the X here is filled like the others, not the logo's red outline.
    Decorative: the header and the footer have already named the site, so
    it is hidden from assistive technology. */
export function GiantWordmark({ className = 'giant-wordmark' }: { className?: string }) {
  return (
    <svg
      className={className}
      viewBox={`72 ${CAP_TOP} ${Math.ceil(X_RIGHT) - 72} ${CAP_HEIGHT}`}
      fill="none"
      aria-hidden="true"
      focusable="false"
    >
      <path className="gw-letters" d={DEML} />
      <path
        className="gw-x"
        d={X_PATH}
        strokeWidth={X_STROKE}
        strokeLinejoin="round"
        transform={`translate(${X_LEFT + (X_STROKE / 2) * X_SCALE} ${CAP_TOP + (X_STROKE / 2) * X_SCALE}) scale(${X_SCALE})`}
      />
    </svg>
  );
}
