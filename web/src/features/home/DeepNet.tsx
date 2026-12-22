/* ============================================================
   DEMLX — the machine learning side of the hero: a small deep network,
   running. Not a diagram to study, a simulation to watch:

     input    data arrives from the phone onto a stack of feature maps,
              where a 3 x 3 kernel steps across the front map - a
              convolution, the move that makes deep learning deep
     hidden   two fully connected layers; pulses run forward layer by
              layer, and each neuron lights as its signal arrives
     output   two classes; the winner glows, with its score beside it

   Drawn in the hero rig's coordinates (1100 x 700 phone units), entered
   from the phone at (700, 345). Every pulse is the same tiny dash on a
   path normalised to length 100, so one keyframe animates them all; the
   wave comes from delays per layer.
   ============================================================ */

const PERIOD = 2.6; // seconds per forward pass

/* the feature maps: three stacked tiles, drawn in perspective */
const MAP = { x: 752, y: 290, size: 100, depth: 9, layers: 3 };
const skew = (x: number, y: number) => `${x} ${y}`;
const tile = (dx: number, dy: number) => {
  const { x, y, size } = MAP;
  const k = 0.32; // how far the far edge rises: the tile faces the phone
  return [
    skew(x + dx, y + dy),
    skew(x + dx + size * 0.62, y + dy - size * k),
    skew(x + dx + size * 0.62, y + dy + size - size * k),
    skew(x + dx, y + dy + size),
  ].join(' ');
};
/* the front tile's grid, 6 x 6, as lines in the same perspective */
const GRID = 6;
const gridLines: string[] = [];
for (let i = 1; i < GRID; i++) {
  const t = i / GRID;
  const { x, y, size } = MAP;
  // verticals: x moves along the top edge, which rises
  gridLines.push(`M${x + size * 0.62 * t} ${y - size * 0.32 * t}V${y - size * 0.32 * t + size}`);
  // horizontals: parallel to the top edge
  gridLines.push(`M${x} ${y + size * t}L${x + size * 0.62} ${y + size * t - size * 0.32}`);
}

/* the network's layers, and its edges as soft curves */
const LAYERS = [
  { x: 875, ys: [225, 285, 345, 405, 465] },
  { x: 962, ys: [255, 315, 375, 435] },
  { x: 1045, ys: [305, 385] },
];
const curve = (x0: number, y0: number, x1: number, y1: number) => {
  const mx = (x0 + x1) / 2;
  return `M${x0} ${y0}C${mx} ${y0} ${mx} ${y1} ${x1} ${y1}`;
};
const FROM_MAP = { x: MAP.x + MAP.size * 0.62 + MAP.depth * 2, y: MAP.y + MAP.size / 2 - MAP.size * 0.16 };
const edges: Array<{ d: string; layer: number }> = [];
LAYERS[0].ys.forEach((y) => edges.push({ d: curve(FROM_MAP.x, FROM_MAP.y, LAYERS[0].x, y), layer: 0 }));
for (let l = 0; l < LAYERS.length - 1; l++) {
  for (const y0 of LAYERS[l].ys) for (const y1 of LAYERS[l + 1].ys) {
    edges.push({ d: curve(LAYERS[l].x, y0, LAYERS[l + 1].x, y1), layer: l + 1 });
  }
}
const SCORES = ['0.94', '0.06'];

export function DeepNet() {
  return (
    <g className="dn">
      {/* data from the phone onto the input */}
      <path className="hs-pipe" d={`M700 345C735 345 748 ${FROM_MAP.y + 8} ${MAP.x} ${FROM_MAP.y + 8}`} />
      <path className="hs-flow" d={`M700 345C735 345 748 ${FROM_MAP.y + 8} ${MAP.x} ${FROM_MAP.y + 8}`} />

      {/* the feature maps, back to front, and the kernel stepping across the front one */}
      {Array.from({ length: MAP.layers }, (_, i) => MAP.layers - 1 - i).map((k) => (
        <polygon
          key={k}
          className={`dn-map${k === 0 ? ' is-front' : ''}`}
          points={tile(k * MAP.depth, -k * MAP.depth * 0.6)}
        />
      ))}
      <path className="dn-grid" d={gridLines.join('')} />
      <g className="dn-kernel-track">
        <polygon className="dn-kernel" points={[
          skew(MAP.x, MAP.y),
          skew(MAP.x + MAP.size * 0.62 * 0.5, MAP.y - MAP.size * 0.32 * 0.5),
          skew(MAP.x + MAP.size * 0.62 * 0.5, MAP.y - MAP.size * 0.32 * 0.5 + MAP.size * 0.5),
          skew(MAP.x, MAP.y + MAP.size * 0.5),
        ].join(' ')} />
      </g>

      {/* connections, and the pulses running forward along them */}
      {edges.map((e) => <path key={`b${e.d}`} className="dn-edge" d={e.d} />)}
      {edges.map((e) => (
        <path
          key={`p${e.d}`}
          className="dn-pulse"
          d={e.d}
          pathLength={100}
          style={{ animationDelay: `${(e.layer * PERIOD * 0.26).toFixed(2)}s` }}
        />
      ))}

      {/* neurons light as their layer's signal arrives */}
      {LAYERS.map((layer, l) => layer.ys.map((y, i) => (
        <g key={`${l}-${y}`} className={`dn-neuron${l === LAYERS.length - 1 ? ' is-out' : ''}${l === LAYERS.length - 1 && i === 0 ? ' is-win' : ''}`}
          style={{ animationDelay: `${((l + 1) * PERIOD * 0.26 - 0.15).toFixed(2)}s` }}>
          <circle className="dn-halo" cx={layer.x} cy={y} r={l === LAYERS.length - 1 ? 19 : 14} />
          <circle className="dn-core" cx={layer.x} cy={y} r={l === LAYERS.length - 1 ? 9.5 : 7} />
        </g>
      )))}

      {/* the prediction */}
      {LAYERS[LAYERS.length - 1].ys.map((y, i) => (
        <text key={y} className={`dn-score${i === 0 ? ' is-win' : ''}`} x={LAYERS[LAYERS.length - 1].x + 18} y={y + 5}>
          {SCORES[i]}
        </text>
      ))}
    </g>
  );
}
