import { num } from "../../common";
import { Provenance } from "./Visuals";

export function SharedHistogram({ original, shifted, title }) {
  const all = [...original, ...shifted],
    lo = Math.min(...all),
    hi = Math.max(...all),
    bins = 32;
  const count = (values) => {
    const counts = Array(bins).fill(0);
    values.forEach(
      (v) =>
        counts[
          Math.min(bins - 1, Math.floor(((v - lo) / (hi - lo || 1)) * bins))
        ]++,
    );
    return counts;
  };
  const before = count(original),
    after = count(shifted),
    maximum = Math.max(...before, ...after, 1);
  return (
    <figure>
      <svg viewBox="0 0 650 220" role="img" aria-label={title}>
        <path d="M40 10V180H625" fill="none" stroke="#85837e" />
        {[before, after].map((counts, j) => (
          <path
            key={j}
            d={counts
              .map(
                (v, i) =>
                  `${i ? "L" : "M"}${40 + ((i + 0.5) / bins) * 580} ${180 - (v / maximum) * 165}`,
              )
              .join(" ")}
            fill="none"
            stroke={j ? "#78602d" : "#276b92"}
            strokeWidth="2"
          />
        ))}
        <text x="40" y="210">
          {num(lo, 5)} to {num(hi, 5)}; counts 0 to {maximum}; same 32 bins
        </text>
      </svg>
      <figcaption>
        {title}. Blue original / brown selected. Counts: {original.length}/
        {shifted.length}; shared bins and axes reveal distribution changes.
      </figcaption>
    </figure>
  );
}
export function NeighborProjection({ original, shifted }) {
  const references = [
    ...new Map(
      [...original.neighbors, ...shifted.neighbors].map((n) => [n.index, n]),
    ).values(),
  ] as any[];
  const points = [
      ...references.map((n) => n.projection),
      original.projection,
      shifted.projection,
    ],
    xs = points.map((p) => p[0]),
    ys = points.map((p) => p[1]);
  const loX = Math.min(...xs),
    hiX = Math.max(...xs),
    loY = Math.min(...ys),
    hiY = Math.max(...ys);
  const x = (p) => 45 + ((p[0] - loX) / (hiX - loX || 1)) * 550,
    y = (p) => 200 - ((p[1] - loY) / (hiY - loY || 1)) * 160;
  return (
    <figure>
      <Provenance kind="derived" />
      <svg
        viewBox="0 0 650 250"
        role="img"
        aria-label="Actual PCA projection of both queries and their full-dimensional nearest neighbors"
      >
        <path d="M40 10V210H625" fill="none" stroke="#85837e" />
        {[original, shifted].map((side, i) => (
          <line
            key={i}
            x1={x(side.projection)}
            y1={y(side.projection)}
            x2={x(side.neighbors[0].projection)}
            y2={y(side.neighbors[0].projection)}
            stroke={i ? "#78602d" : "#276b92"}
            strokeDasharray="4 3"
          />
        ))}
        {references.map((n) => (
          <g key={n.index}>
            <circle
              cx={x(n.projection)}
              cy={y(n.projection)}
              r="4"
              fill="#66645f"
            />
            <title>Actual memory row {n.index}</title>
          </g>
        ))}
        <circle
          cx={x(original.projection)}
          cy={y(original.projection)}
          r="6"
          fill="#276b92"
        />
        <text
          x={x(original.projection)}
          y={y(original.projection) - 12}
          textAnchor="middle"
        >
          Original query
        </text>
        <rect
          x={x(shifted.projection) - 5}
          y={y(shifted.projection) - 5}
          width="10"
          height="10"
          fill="#78602d"
        />
        <text
          x={x(shifted.projection)}
          y={y(shifted.projection) + 20}
          textAnchor="middle"
        >
          Selected query
        </text>
        <text x="40" y="240">
          PC1 / PC2; local view of queries and actual selected neighbors
        </text>
      </svg>
      <figcaption>
        Lines identify neighbors already computed in 1,536 dimensions. Their
        projected proximity is not used for search or scoring; PCA can discard
        important distance information.
      </figcaption>
    </figure>
  );
}
