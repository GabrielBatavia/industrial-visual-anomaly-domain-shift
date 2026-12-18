import { useEffect, useRef, useState, type ReactNode } from "react";
import {
  GRAPH_HEIGHT,
  GRAPH_WIDTH,
  participates,
  pipelineEdges,
  pipelineNodes,
  type PipelineNode,
} from "./pipelineData";

export function PipelineCanvas({
  selected,
  split,
  prediction,
  onSelect,
  preview,
}: {
  selected: string;
  split: string;
  prediction?: number;
  onSelect: (id: string) => void;
  preview: (node: PipelineNode) => ReactNode;
}) {
  const viewport = useRef<HTMLDivElement>(null);
  const drag = useRef<{
    x: number;
    y: number;
    left: number;
    top: number;
  } | null>(null);
  const [zoom, setZoom] = useState(0.65);
  const [hover, setHover] = useState<{
    node: PipelineNode;
    x: number;
    y: number;
  } | null>(null);
  useEffect(() => {
    if (!hover) return;
    const dismiss = (event: KeyboardEvent) => {
      if (event.key === "Escape") setHover(null);
    };
    document.addEventListener("keydown", dismiss);
    return () => document.removeEventListener("keydown", dismiss);
  }, [hover]);
  function show(node: PipelineNode, element: HTMLElement) {
    const bounds = element.getBoundingClientRect();
    const area = viewport.current.getBoundingClientRect();
    const width = Math.min(300, area.width - 24);
    setHover({
      node,
      x: Math.max(
        12,
        Math.min(bounds.left - area.left, area.width - width - 12),
      ),
      y:
        bounds.bottom - area.top < area.height - 215
          ? bounds.bottom - area.top + 8
          : Math.max(8, bounds.top - area.top - 205),
    });
  }
  function scale(value: number) {
    setHover(null);
    setZoom(Math.max(0.2, Math.min(1.5, value)));
  }
  return (
    <section
      className="pipeline-canvas"
      aria-label="Interactive method diagram"
    >
      <div className="toolbar pipeline-tools">
        <strong>Follow an Image Through the Pipeline</strong>
        <button
          onClick={() => scale(zoom - 0.1)}
          disabled={zoom <= 0.2}
          aria-label="Zoom out diagram"
        >
          −
        </button>
        <output aria-label="Diagram zoom">{Math.round(zoom * 100)}%</output>
        <button
          onClick={() => scale(zoom + 0.1)}
          disabled={zoom >= 1.5}
          aria-label="Zoom in diagram"
        >
          +
        </button>
        <button
          onClick={() => {
            scale(
              Math.min(
                (viewport.current.clientWidth - 20) / GRAPH_WIDTH,
                (viewport.current.clientHeight - 20) / GRAPH_HEIGHT,
              ),
            );
            viewport.current.scrollTo(0, 0);
          }}
        >
          Fit diagram
        </button>
        <button onClick={() => scale(1)}>100%</button>
        <a href="#pipeline-detail">Read selected stage</a>
      </div>
      <p id="pipeline-help" className="muted">
        Hover or focus a stage to preview. Click or press Enter to pin its
        details below. Scroll or drag the background to pan; Escape dismisses
        the preview.
      </p>
      <div
        className="pipeline-viewport"
        ref={viewport}
        tabIndex={0}
        role="region"
        aria-label="Scrollable pipeline diagram"
        aria-describedby="pipeline-help"
        onKeyDown={(event) => {
          if (event.key === "Escape") setHover(null);
        }}
        onScroll={() => setHover(null)}
        onMouseLeave={() => setHover(null)}
        onPointerDown={(event) => {
          if (
            event.pointerType !== "mouse" ||
            event.button !== 0 ||
            (event.target as HTMLElement).closest("button, a")
          )
            return;
          drag.current = {
            x: event.clientX,
            y: event.clientY,
            left: viewport.current.scrollLeft,
            top: viewport.current.scrollTop,
          };
          event.currentTarget.setPointerCapture(event.pointerId);
          setHover(null);
        }}
        onPointerMove={(event) => {
          if (!drag.current) return;
          viewport.current.scrollLeft =
            drag.current.left - event.clientX + drag.current.x;
          viewport.current.scrollTop =
            drag.current.top - event.clientY + drag.current.y;
        }}
        onPointerUp={() => {
          drag.current = null;
        }}
        onPointerCancel={() => {
          drag.current = null;
        }}
      >
        <div
          className="pipeline-scroll-size"
          style={{ width: GRAPH_WIDTH * zoom, height: GRAPH_HEIGHT * zoom }}
        >
          <div
            className="pipeline-board"
            style={{
              width: GRAPH_WIDTH,
              height: GRAPH_HEIGHT,
              transform: `scale(${zoom})`,
            }}
          >
            <svg
              width={GRAPH_WIDTH}
              height={GRAPH_HEIGHT}
              aria-hidden="true"
              className="pipeline-wires"
            >
              <defs>
                <marker
                  id="pipeline-arrow"
                  markerWidth="7"
                  markerHeight="7"
                  refX="6"
                  refY="3.5"
                  orient="auto"
                >
                  <path d="M0 0L7 3.5L0 7" fill="#66645f" />
                </marker>
              </defs>
              {pipelineEdges.map((edge, i) => (
                <path
                  key={i}
                  d={edge.d}
                  stroke="#66645f"
                  strokeWidth="1.4"
                  fill="none"
                  strokeDasharray={edge.dependency ? "5 5" : undefined}
                  markerEnd="url(#pipeline-arrow)"
                />
              ))}
              <text x="390" y="20">
                FIT · training normals
              </text>
              <text x="390" y="175">
                CALIBRATE · validation normals
              </text>
              <text x="390" y="335">
                EVALUATE · held-out test images
              </text>
              <text x="1260" y="470" textAnchor="end">
                1,024 descriptors
              </text>
              <text x="1344" y="235" transform="rotate(90 1344 235)">
                Frozen normal reference
              </text>
              <text x="955" y="285" transform="rotate(90 955 285)">
                Frozen threshold
              </text>
              <text x="1244" y="635">
                Map branch
              </text>
            </svg>
            {pipelineNodes.map((node) => {
              const active = participates(node, split);
              const recorded =
                active &&
                ((node.id === "normal" && prediction === 0) ||
                  (node.id === "defective" && prediction === 1));
              return (
                <button
                  key={node.id}
                  type="button"
                  className={`pipeline-node${active ? " is-route" : ""}${recorded ? " is-outcome" : ""}`}
                  style={{
                    left: node.x,
                    top: node.y,
                    width: node.id === "split" ? 130 : 160,
                  }}
                  data-node={node.id}
                  aria-pressed={selected === node.id}
                  aria-controls="pipeline-detail"
                  aria-describedby={
                    hover?.node.id === node.id ? "pipeline-preview" : undefined
                  }
                  onMouseEnter={(e) => show(node, e.currentTarget)}
                  onFocus={(e) => show(node, e.currentTarget)}
                  onBlur={() => setHover(null)}
                  onClick={() => {
                    onSelect(node.id);
                    setHover(null);
                  }}
                >
                  <strong>{node.title}</strong>
                  <small>{node.subtitle}</small>
                  {recorded && (
                    <span className="pipeline-recorded">Saved prediction</span>
                  )}
                </button>
              );
            })}
          </div>
        </div>
        {hover && (
          <div
            id="pipeline-preview"
            className="pipeline-hover"
            role="tooltip"
            style={{
              left: hover.x + (viewport.current?.scrollLeft ?? 0),
              top: hover.y + (viewport.current?.scrollTop ?? 0),
            }}
            onMouseEnter={() => setHover(hover)}
          >
            <strong>{hover.node.title}</strong>
            {preview(hover.node)}
          </div>
        )}
      </div>
      <p className="pipeline-legend">
        <span>Solid arrows: image/data flow</span>
        <span>Dashed arrows: frozen dependencies</span>
        <span>Blue outline: pinned stage</span>
        <span>Dark stages: selected image’s role</span>
      </p>
    </section>
  );
}
