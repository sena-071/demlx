/** The flat progress bar used across courses, tracks and tiers. */
export function ProgressBar({ value, large, className, style }: {
  value: number;               // 0..1
  large?: boolean;
  className?: string;
  style?: React.CSSProperties;
}) {
  return (
    <div
      className={`bar${large ? ' bar-lg' : ''}${className ? ` ${className}` : ''}`}
      style={{ ['--v' as string]: String(Math.max(0, Math.min(1, value))), ...style }}
    >
      <i />
    </div>
  );
}

/** The completion ring. Size drives the stroke geometry. */
export function ProgressRing({ pct, size = 92, label = 'complete', valueStyle }: {
  pct: number;
  size?: number;
  label?: string;
  valueStyle?: React.CSSProperties;
}) {
  const r = size / 2 - (size >= 116 ? 12 : size >= 100 ? 10 : 9);
  const c = 2 * Math.PI * r;
  return (
    <div className="ring" style={{ ['--c' as string]: c.toFixed(1), ['--v' as string]: String(pct / 100) }}>
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        <circle className="track" cx={size / 2} cy={size / 2} r={r} />
        <circle className="fill" cx={size / 2} cy={size / 2} r={r} />
      </svg>
      <span className="val" style={valueStyle}>
        {pct}%<small>{label}</small>
      </span>
    </div>
  );
}
