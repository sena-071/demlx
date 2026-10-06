/** Loading placeholder that matches the block it will become. */
export function Skeleton({ height, radius = 14, className, style }: {
  height: number | string;
  radius?: number;
  className?: string;
  style?: React.CSSProperties;
}) {
  return (
    <div
      className={`skel${className ? ` ${className}` : ''}`}
      style={{ height, borderRadius: radius, ...style }}
      aria-hidden="true"
    />
  );
}

/** A full-page loading state, used while the course library arrives. */
export function PageLoading() {
  return (
    <div className="wrap">
      <div className="page-head"><Skeleton height={130} /></div>
      <Skeleton height={420} />
    </div>
  );
}
