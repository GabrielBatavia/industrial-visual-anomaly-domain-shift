import { useEffect, useRef } from "react";
import { num } from "../../common";

export type ProvenanceKind =
  "recorded" | "recomputed" | "derived" | "conceptual" | "unavailable";
export function Provenance({ kind }: { kind: ProvenanceKind }) {
  const labels = {
    recorded: "Recorded experimental artifact",
    recomputed: "Recomputed from verified implementation",
    derived: "Mathematically derived",
    conceptual: "Conceptual illustration",
    unavailable: "Unavailable or not implemented",
  };
  return <span className={`sci-provenance sci-${kind}`}>{labels[kind]}</span>;
}
export function bound(value: string | null, max: number, fallback = 0) {
  if (value == null || value === "") return fallback;
  const n = Number(value);
  return Number.isFinite(n)
    ? Math.max(0, Math.min(max, Math.trunc(n)))
    : fallback;
}
export function extent(values: number[]) {
  return [Math.min(...values), Math.max(...values)];
}

export function Raster({
  values,
  scale,
  title,
  patch,
  onPatch,
  opacity = 1,
  difference = false,
}: {
  values: number[][];
  scale: number[];
  title: string;
  patch?: number;
  onPatch?: (index: number) => void;
  opacity?: number;
  difference?: boolean;
}) {
  const ref = useRef<HTMLCanvasElement>(null);
  const rows = values.length,
    columns = values[0]?.length ?? 0;
  useEffect(() => {
    if (!rows || !columns) return;
    const canvas = ref.current,
      context = canvas.getContext("2d");
    const data = context.createImageData(columns, rows);
    values.flat().forEach((value, index) => {
      const t = Math.max(
        0,
        Math.min(1, (value - scale[0]) / (scale[1] - scale[0] || 1)),
      );
      const stops = difference
        ? [
            [39, 107, 146],
            [247, 247, 243],
            [148, 49, 40],
          ]
        : [
            [240, 245, 248],
            [77, 129, 157],
            [117, 31, 24],
          ];
      const a = t < 0.5 ? stops[0] : stops[1],
        b = t < 0.5 ? stops[1] : stops[2],
        f = t < 0.5 ? 2 * t : 2 * t - 1;
      for (let k = 0; k < 3; k++)
        data.data[index * 4 + k] = Math.round(a[k] + f * (b[k] - a[k]));
      data.data[index * 4 + 3] = 255;
    });
    context.putImageData(data, 0, 0);
  }, [values, scale, columns, rows, difference]);
  const selectedRow = Math.floor((patch ?? 0) / 32),
    selectedColumn = (patch ?? 0) % 32;
  const valueRow = Math.min(
      rows - 1,
      Math.floor(((selectedRow + 0.5) * rows) / 32),
    ),
    valueColumn = Math.min(
      columns - 1,
      Math.floor(((selectedColumn + 0.5) * columns) / 32),
    );
  return (
    <figure className="sci-raster">
      <div className="sci-raster-surface" style={{ opacity }}>
        <canvas
          ref={ref}
          width={columns}
          height={rows}
          role="img"
          aria-label={`${title}; ${columns} by ${rows}, scale ${num(scale[0])} to ${num(scale[1])}`}
        />
        {onPatch && (
          <svg
            viewBox="0 0 32 32"
            aria-label={`Select a spatial location in ${title}`}
            onClick={(e) => {
              const r = e.currentTarget.getBoundingClientRect();
              onPatch(
                Math.min(
                  31,
                  Math.floor(((e.clientY - r.top) * 32) / r.height),
                ) *
                  32 +
                  Math.min(
                    31,
                    Math.floor(((e.clientX - r.left) * 32) / r.width),
                  ),
              );
            }}
          >
            <rect
              x={selectedColumn}
              y={selectedRow}
              width="1"
              height="1"
              fill="none"
              stroke="white"
              strokeWidth=".25"
            />
            <rect
              x={selectedColumn}
              y={selectedRow}
              width="1"
              height="1"
              fill="none"
              stroke="#111"
              strokeWidth=".1"
            />
          </svg>
        )}
      </div>
      <figcaption>
        {title}
        {patch != null && (
          <> · selected value {num(values[valueRow]?.[valueColumn], 6)}</>
        )}
        <small>
          Scale: {num(scale[0], 5)} to {num(scale[1], 5)} · {columns} × {rows}
          {onPatch &&
            " · click to select; use Patch index for keyboard control"}
        </small>
      </figcaption>
    </figure>
  );
}

export function Bars({
  values,
  selected,
  onSelect,
  title,
  threshold,
}: {
  values: number[];
  selected?: number;
  onSelect?: (index: number) => void;
  title: string;
  threshold?: number;
}) {
  const [lo, hi] = extent([
    ...values,
    ...(threshold == null ? [] : [threshold]),
  ]);
  const minimum = Math.min(0, lo),
    span = hi - minimum || 1,
    w = 650,
    h = 150;
  return (
    <figure className="sci-bars">
      <svg viewBox={`0 0 ${w + 30} ${h + 35}`} role="img" aria-label={title}>
        <text x="0" y="12">
          {num(hi, 3)}
        </text>
        <text x="0" y={h + 12}>
          {num(minimum, 3)}
        </text>
        {values.map((value, i) => (
          <rect
            key={i}
            x={30 + (i * w) / values.length}
            y={10 + ((hi - value) * h) / span}
            width={Math.max(0.35, w / values.length - 0.25)}
            height={Math.max(0.3, ((value - minimum) * h) / span)}
            fill={selected === i ? "#943128" : "#276b92"}
            onClick={() => onSelect?.(i)}
          >
            <title>{`Index ${i}: ${value}`}</title>
          </rect>
        ))}
        {threshold != null && (
          <>
            <line
              x1="30"
              x2={w + 30}
              y1={10 + ((hi - threshold) * h) / span}
              y2={10 + ((hi - threshold) * h) / span}
              stroke="#943128"
              strokeDasharray="5 4"
            />
            <text x="35" y={Math.max(15, ((hi - threshold) * h) / span)}>
              Frozen threshold {num(threshold, 6)}
            </text>
          </>
        )}
        <text x="30" y={h + 30}>
          Index 0
        </text>
        <text x={w - 30} y={h + 30}>
          {values.length - 1}
        </text>
      </svg>
      <figcaption>{title}</figcaption>
    </figure>
  );
}
export function Histogram({
  values,
  title,
  threshold,
}: {
  values: number[];
  title: string;
  threshold?: number;
}) {
  const [lo, hi] = extent(values),
    bins = Array(24).fill(0);
  values.forEach(
    (v) => bins[Math.min(23, Math.floor(((v - lo) / (hi - lo || 1)) * 24))]++,
  );
  return (
    <div>
      <Bars values={bins} title={`${title}: counts per bin`} />
      <small>
        {num(lo, 5)} to {num(hi, 5)}; 24 equal-width bins; count total{" "}
        {values.length}.
        {threshold != null && ` Frozen threshold ${num(threshold, 6)}.`}
      </small>
    </div>
  );
}
export function PairedAxis({
  original,
  shifted,
  threshold,
  title,
}: {
  original: number;
  shifted: number;
  threshold: number;
  title: string;
}) {
  const min = Math.min(original, shifted, threshold) - 0.03,
    max = Math.max(original, shifted, threshold) + 0.03;
  const x = (v: number) => 40 + ((v - min) / (max - min)) * 560;
  return (
    <figure>
      <svg
        className="sci-axis"
        viewBox="0 0 650 140"
        role="img"
        aria-label={title}
      >
        <line x1="40" x2="600" y1="65" y2="65" stroke="#66645f" />
        <line
          x1={x(threshold)}
          x2={x(threshold)}
          y1="15"
          y2="105"
          stroke="#943128"
          strokeDasharray="4 3"
        />
        <text x={x(threshold)} y="125" textAnchor="middle">
          Threshold {num(threshold, 6)}
        </text>
        <circle cx={x(original)} cy="45" r="6" fill="#276b92" />
        <text x={x(original)} y="27" textAnchor="middle">
          Original {num(original, 6)}
        </text>
        <circle cx={x(shifted)} cy="82" r="6" fill="#78602d" />
        <text x={x(shifted)} y="102" textAnchor="middle">
          Selected {num(shifted, 6)}
        </text>
      </svg>
      <figcaption>{title}</figcaption>
    </figure>
  );
}
export function CodeExcerpt({ code, line }: { code: string; line: number }) {
  return (
    <pre className="sci-code">
      <code>
        {code.split("\n").map((text, i) => (
          <span className="sci-code-line" key={i}>
            <span className="sci-line-number">{line + i}</span>
            {text
              .split(
                /(#[^\n]*|"[^"\n]*"|'[^'\n]*'|\b(?:def|class|return|if|else|elif|for|in|with|import|from|as|None|True|False|self|raise|while)\b|\b\d+(?:\.\d+)?\b)/g,
              )
              .map((part, j) => (
                <span
                  key={j}
                  className={
                    part.startsWith("#")
                      ? "sci-comment"
                      : /^["']/.test(part)
                        ? "sci-string"
                        : /^(def|class|return|if|else|elif|for|in|with|import|from|as|None|True|False|self|raise|while)$/.test(
                              part,
                            )
                          ? "sci-keyword"
                          : /^\d/.test(part)
                            ? "sci-number"
                            : undefined
                  }
                >
                  {part}
                </span>
              ))}
          </span>
        ))}
      </code>
    </pre>
  );
}
