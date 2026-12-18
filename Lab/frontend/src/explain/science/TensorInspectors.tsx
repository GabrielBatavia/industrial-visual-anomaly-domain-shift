import { useState } from "react";
import { State, num, pct, useResource } from "../../common";
import { Bars, Provenance, Raster, bound } from "./Visuals";
import { SharedHistogram } from "./FeatureComparison";

export function FeatureInspector({ image, condition, params, change }) {
  const allowed = ["layer2", "layer3", "aligned_layer3", "normalized"],
    layer = allowed.includes(params.get("layer"))
      ? params.get("layer")
      : "layer2";
  const channels = layer === "layer2" ? 512 : layer === "normalized" ? 3 : 1024;
  const channel = bound(params.get("channel"), channels - 1);
  const { data, error } = useResource(
    `/explorer/features?${new URLSearchParams({ image_id: image.image_id, condition, layer, channel: String(channel), count: layer === "normalized" ? "1" : "6" })}`,
  );
  const [independent, setIndependent] = useState(false);
  return (
    <section className="sci-panel">
      <Provenance kind="recomputed" />
      <h4>Frozen backbone: actual feature channels</h4>
      <div
        className="sci-architecture"
        aria-label="Verified backbone extraction architecture"
      >
        <span>RGB 3 × 256 × 256</span>
        <span>ImageNet normalization</span>
        <span>WideResNet50-2 stem / layer1</span>
        <strong>layer2 · 512 × 32 × 32</strong>
        <strong>layer3 · 1,024 × 16 × 16</strong>
        <span>Align / concat / pool</span>
      </div>
      <p>
        ImageNet-1K V1 weights; evaluation mode; backbone parameters frozen.
        Local memory-bank fitting does not optimize CNN weights. These are the
        local implementation's extraction layers.
      </p>
      <p>
        The full backbone forward also executes layer4 and the ImageNet
        classification head; their final classifier output is discarded. Local
        anomaly scoring uses the hooked layer2/layer3 features. ImageNet
        pretraining was supervised; the local target-data fit is normal-only.
      </p>
      <div className="toolbar">
        <label>
          Feature tensor
          <select
            aria-label="Feature tensor"
            value={layer}
            onChange={(e) => change({ layer: e.target.value, channel: "0" })}
          >
            <option value="layer2">layer2 · 512 × 32 × 32</option>
            <option value="layer3">layer3 · 1,024 × 16 × 16</option>
            <option value="aligned_layer3">
              Aligned layer3 · 1,024 × 32 × 32
            </option>
            <option value="normalized">
              Normalized model input · 3 × 256 × 256
            </option>
          </select>
        </label>
        <label>
          Feature channel
          <input
            aria-label="Feature channel"
            type="number"
            min="0"
            max={channels - 1}
            value={channel}
            onChange={(e) =>
              change({ channel: String(bound(e.target.value, channels - 1)) })
            }
          />
        </label>
        <button
          disabled={channel === 0}
          onClick={() => change({ channel: String(Math.max(0, channel - 6)) })}
        >
          Previous channels
        </button>
        <button
          disabled={channel >= channels - 1}
          onClick={() =>
            change({ channel: String(Math.min(channels - 1, channel + 6)) })
          }
        >
          Next channels
        </button>
      </div>
      <label className="sci-checkbox">
        <input
          type="checkbox"
          checked={independent}
          onChange={(e) => setIndependent(e.target.checked)}
        />{" "}
        Independent scales for readability (shared comparison is the default)
      </label>
      <State data={data} error={error}>
        {data && (
          <>
            <p>
              {data.layer} actual shape:{" "}
              <strong>{data.shape.join(" × ")}</strong> · float32.{" "}
              {data.limitation}
            </p>
            <div className="sci-two">
              {["original", "shifted"].map((side) => (
                <Raster
                  key={side}
                  values={data.tiles[0][side]}
                  title={`${side === "original" ? "Original" : "Selected condition"} · channel ${channel}${independent ? " · independent scale" : " · shared scale"}`}
                  scale={
                    independent
                      ? [
                          data.tiles[0][side + "_stats"].min,
                          data.tiles[0][side + "_stats"].max,
                        ]
                      : data.tiles[0].shared_scale
                  }
                  patch={bound(params.get("patch"), 1023)}
                  onPatch={(index) => change({ patch: String(index) })}
                />
              ))}
            </div>
            <div className="sci-table">
              <table>
                <thead>
                  <tr>
                    <th>Activation statistics</th>
                    <th>Min</th>
                    <th>Max</th>
                    <th>Mean</th>
                    <th>Population SD</th>
                  </tr>
                </thead>
                <tbody>
                  {["original", "shifted"].map((side) => (
                    <tr key={side}>
                      <td>{side}</td>
                      {["min", "max", "mean", "std"].map((k) => (
                        <td key={k}>
                          {num(data.tiles[0][side + "_stats"][k], 6)}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <details>
              <summary>
                Same-channel activation difference and neighboring channels
              </summary>
              <SharedHistogram
                original={data.tiles[0].original.flat()}
                shifted={data.tiles[0].shifted.flat()}
                title="How this channel's activation distribution changes"
              />
              <Raster
                values={data.tiles[0].difference}
                scale={[
                  -Math.max(
                    ...data.tiles[0].difference.flat().map(Math.abs),
                    1e-12,
                  ),
                  Math.max(
                    ...data.tiles[0].difference.flat().map(Math.abs),
                    1e-12,
                  ),
                ]}
                title="Selected minus original activation · symmetric difference scale"
                difference
              />
              <div className="sci-channel-grid">
                {data.tiles.map((tile) => (
                  <button
                    key={tile.channel}
                    aria-label={`Inspect channel ${tile.channel}`}
                    onClick={() => change({ channel: String(tile.channel) })}
                  >
                    <Raster
                      values={tile.shifted}
                      scale={tile.shared_scale}
                      title={`Channel ${tile.channel}`}
                    />
                  </button>
                ))}
              </div>
            </details>
            <p>
              Feature locations have overlapping receptive fields. Mapping the
              selected 32 × 32 index to a layer3 cell is approximate; the
              explicit bilinear construction can be inspected in Align +
              aggregate. Channel colors encode activation magnitude, with no
              named scratch/defect semantics.
            </p>
          </>
        )}
      </State>
    </section>
  );
}

export function DescriptorInspector({ image, condition, params, change }) {
  const index = bound(params.get("patch"), 1023),
    offset = bound(params.get("dim"), 1535);
  const { data, error } = useResource(
    `/explorer/patch?${new URLSearchParams({ image_id: image.image_id, condition, index: String(index), offset: String(offset) })}`,
  );
  return (
    <section className="sci-panel">
      <Provenance kind="recomputed" />
      <h4>Construct the actual selected descriptor</h4>
      <p>
        layer2 [512,32,32] + bilinearly aligned layer3 [1,024,32,32] →
        concatenate [1,536,32,32] → 3 × 3 average pool, stride 1, zero padding 1
        → permute/reshape [1,024,1,536]. A descriptor is a 1,536-value feature
        vector at one spatial location; it is not a pixel, a standalone crop or
        a probability.
      </p>
      <label>
        Descriptor dimension offset
        <input
          aria-label="Descriptor dimension offset"
          type="number"
          min="0"
          max="1535"
          value={offset}
          onChange={(e) => change({ dim: String(bound(e.target.value, 1535)) })}
        />
      </label>
      <button onClick={() => change({ dim: "512" })}>
        Inspect the layer3 alignment channels
      </button>
      <State data={data} error={error}>
        {data && (
          <>
            <p>
              Patch {index} · row {data.row}, column {data.column} · displayed
              dimensions {data.dimensions[0]}–{data.dimensions.at(-1)} of 1,536.
              This is an actual slice, not a generated vector.
            </p>
            <Bars
              values={data.shifted.vector_slice}
              title={`Actual descriptor values; chart index + ${offset} = feature dimension`}
            />
            <div className="sci-two">
              <Raster
                values={[data.original.vector_slice]}
                scale={[
                  Math.min(
                    ...data.original.vector_slice,
                    ...data.shifted.vector_slice,
                  ),
                  Math.max(
                    ...data.original.vector_slice,
                    ...data.shifted.vector_slice,
                  ),
                ]}
                title="Original descriptor slice · shared scale"
              />
              <Raster
                values={[data.shifted.vector_slice]}
                scale={[
                  Math.min(
                    ...data.original.vector_slice,
                    ...data.shifted.vector_slice,
                  ),
                  Math.max(
                    ...data.original.vector_slice,
                    ...data.shifted.vector_slice,
                  ),
                ]}
                title="Selected-condition descriptor slice · shared scale"
              />
            </div>
            <div className="sci-table">
              <table>
                <thead>
                  <tr>
                    <th>Dimension</th>
                    <th>Original</th>
                    <th>Selected</th>
                    <th>Difference</th>
                  </tr>
                </thead>
                <tbody>
                  {data.dimensions.map((dim, i) => (
                    <tr key={dim}>
                      <td>{dim}</td>
                      <td>{num(data.original.vector_slice[i], 7)}</td>
                      <td>{num(data.shifted.vector_slice[i], 7)}</td>
                      <td>
                        {num(
                          data.shifted.vector_slice[i] -
                            data.original.vector_slice[i],
                          7,
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <h4>Trace dimension {offset} through alignment and pooling</h4>
            <p>
              Source: {data.shifted.construction.layer}, channel{" "}
              {data.shifted.construction.layer_channel}. The real 3 × 3
              neighborhood contributes mean{" "}
              {num(data.shifted.construction.mean_of_nine, 8)}; stored
              descriptor value{" "}
              {num(data.shifted.construction.descriptor_value, 8)}.{" "}
              {data.shifted.construction.padding}.
            </p>
            <Raster
              values={data.shifted.construction.neighborhood}
              scale={[
                Math.min(...data.shifted.construction.neighborhood.flat()),
                Math.max(...data.shifted.construction.neighborhood.flat()),
              ]}
              title="Actual nine inputs to one pooled descriptor component"
            />
            {data.shifted.construction.interpolation && (
              <>
                <h4>Bilinear alignment, align_corners=False</h4>
                <p>
                  Source coordinate = (output + 0.5)/2 − 0.5: (
                  {data.shifted.construction.interpolation.input_coordinate.join(
                    ", ",
                  )}
                  ). Boundary indices clamp to the source edge.
                </p>
                <div className="sci-table">
                  <table>
                    <thead>
                      <tr>
                        <th>layer3 row/column</th>
                        <th>Value</th>
                        <th>Weight</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.shifted.construction.interpolation.samples.map(
                        (s, i) => (
                          <tr key={i}>
                            <td>
                              {s.row}, {s.column}
                            </td>
                            <td>{num(s.value, 8)}</td>
                            <td>{s.weight}</td>
                          </tr>
                        ),
                      )}
                    </tbody>
                  </table>
                </div>
                <p>
                  Weighted sum:{" "}
                  {num(data.shifted.construction.interpolation.weighted_sum, 8)}
                  ; actual aligned tensor value:{" "}
                  {num(
                    data.shifted.construction.interpolation.aligned_value,
                    8,
                  )}
                  . Pooling follows alignment and concatenation.
                </p>
              </>
            )}
          </>
        )}
      </State>
    </section>
  );
}

export function MemoryInspector({ params, change }) {
  const row = bound(params.get("memrow"), 4999),
    column = bound(params.get("memcol"), 1535);
  const { data, error } = useResource(
    `/explorer/memory?row=${row}&column=${column}`,
  );
  return (
    <section className="sci-panel">
      <Provenance kind="recorded" />
      <h4>Inspect the saved normal memory bank</h4>
      <div className="toolbar">
        <label>
          Memory row
          <input
            aria-label="Memory row"
            type="number"
            min="0"
            max="4999"
            value={row}
            onChange={(e) =>
              change({ memrow: String(bound(e.target.value, 4999)) })
            }
          />
        </label>
        <label>
          Memory feature column
          <input
            aria-label="Memory feature column"
            type="number"
            min="0"
            max="1535"
            value={column}
            onChange={(e) =>
              change({ memcol: String(bound(e.target.value, 1535)) })
            }
          />
        </label>
      </div>
      <State data={data} error={error}>
        {data && (
          <>
            <p>
              Verified checkpoint matrix:{" "}
              <strong>{data.memory.shape.join(" × ")}</strong>{" "}
              {data.memory.dtype}; {data.memory.bytes.toLocaleString("en")}{" "}
              bytes ({num(data.memory.bytes / 1024 ** 2, 2)} MiB of tensor
              values). One row is a retained normal descriptor; one column is a
              feature dimension. Selected cell [{row},{column}] ={" "}
              {num(data.value, 8)}.
            </p>
            <p>
              350 train normals × 1,024 descriptors = 358,400 candidates. The
              original implementation's 128-dimensional random projection
              supports greedy minimax coreset selection; target_capacity 5,000
              overrides nominal ratio 0.1. Retained descriptors and scoring stay
              in the original 1,536-dimensional space.
            </p>
            <div className="sci-table">
              <table>
                <thead>
                  <tr>
                    <th>Memory row</th>
                    {data.dimensions.slice(0, 16).map((i) => (
                      <th key={i}>f{i}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.matrix.map((values, i) => (
                    <tr key={i}>
                      <th>
                        <button
                          onClick={() =>
                            change({
                              memrow: String(data.matrix_start_row + i),
                            })
                          }
                        >
                          {data.matrix_start_row + i}
                        </button>
                      </th>
                      {values.map((v, j) => (
                        <td key={j}>{num(v, 5)}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <Bars
              values={data.row_slice}
              title={`Memory row ${row}, feature dimensions ${column}–${data.dimensions.at(-1)}`}
            />
            <p className="notice">
              {data.memory.source_image_provenance} A selected test photograph
              is never attributed as the training source of a memory row.
            </p>
            <Provenance kind="derived" />
            <h4>Projection of the actual 5,000 rows</h4>
            <MemoryProjection
              points={data.projection.points}
              selected={row}
              select={(value) => change({ memrow: String(value) })}
            />
            <p>
              {data.projection.method}. Displayed component variance:{" "}
              {data.projection.explained_variance_ratio.map(pct).join(", ")}.{" "}
              {data.projection.limitation}
            </p>
            <p>
              Memory SHA-256:{" "}
              <code className="pipeline-hash">{data.memory.sha256}</code>
            </p>
          </>
        )}
      </State>
    </section>
  );
}
function MemoryProjection({ points, selected, select }) {
  const xs = points.map((p) => p[0]),
    ys = points.map((p) => p[1]),
    loX = Math.min(...xs),
    loY = Math.min(...ys),
    spanX = Math.max(...xs) - loX || 1,
    spanY = Math.max(...ys) - loY || 1;
  return (
    <figure>
      <svg
        className="sci-pca"
        viewBox="0 0 650 280"
        role="img"
        aria-label="PCA of all 5000 actual memory descriptors; click a row"
      >
        <path d="M35 10V245H630" fill="none" stroke="#85837e" />
        {points.map((p, i) => (
          <circle
            key={i}
            cx={35 + ((p[0] - loX) / spanX) * 590}
            cy={245 - ((p[1] - loY) / spanY) * 230}
            r={selected === i ? 5 : 1.5}
            fill={selected === i ? "#943128" : "#276b92"}
            opacity={selected === i ? 1 : 0.5}
            onClick={() => select(i)}
          >
            <title>
              Memory row {i}: ({num(p[0], 5)}, {num(p[1], 5)})
            </title>
          </circle>
        ))}
        <text x="35" y="272">
          PC1; vertical axis PC2 (descriptive coordinates)
        </text>
      </svg>
      <figcaption>
        Projection for inspection; neighbor search uses 1,536 dimensions. Memory
        row inputs provide a keyboard alternative.
      </figcaption>
    </figure>
  );
}
