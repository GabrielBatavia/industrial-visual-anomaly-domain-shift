import { useState } from "react";
import { State, useResource } from "../common";

export function PipelineImagePicker({
  selected,
  onSelect,
}: {
  selected: string;
  onSelect: (image: any) => void;
}) {
  const [search, setSearch] = useState("");
  const [split, setSplit] = useState("");
  const [label, setLabel] = useState("");
  const [page, setPage] = useState(1);
  const query = new URLSearchParams({
    q: search,
    ground_truth_class: label,
    split,
    page: String(page),
    page_size: "18",
  });
  const { data, error } = useResource("/dataset/images?" + query);
  return (
    <div className="pipeline-picker">
      <div className="toolbar">
        <label>
          Find a dataset image
          <input
            type="search"
            value={search}
            placeholder="Filename or image ID"
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(1);
            }}
          />
        </label>
        <label>
          Ground-truth class
          <select
            aria-label="Ground-truth class"
            value={label}
            onChange={(e) => {
              setLabel(e.target.value);
              setPage(1);
            }}
          >
            <option value="">Normal and defective</option>
            <option value="normal">Normal</option>
            <option value="defective">Defective</option>
          </select>
        </label>
        <label>
          Dataset split
          <select
            aria-label="Dataset split"
            value={split}
            onChange={(e) => {
              setSplit(e.target.value);
              setPage(1);
            }}
          >
            <option value="">All protocol splits</option>
            <option value="train">Training normals</option>
            <option value="validation">Validation normals</option>
            <option value="test">Test images</option>
          </select>
        </label>
      </div>
      <State data={data} error={error}>
        {data && (
          <>
            <p role="status">
              {data.total} matching registered images · page {data.page} of{" "}
              {Math.max(1, data.total_pages)}
            </p>
            {!data.items.length && (
              <p>
                No registered images match these filters. Clear the filename or
                choose another split.
              </p>
            )}
            <div className="pipeline-thumbnails">
              {data.items.map((image) => (
                <button
                  key={image.image_id}
                  aria-pressed={selected === image.image_id}
                  onClick={() => onSelect(image)}
                >
                  <img
                    src={image.image_url}
                    alt={image.original_filename}
                    width="64"
                    height="64"
                    loading="lazy"
                  />
                  <span>
                    {image.original_filename}
                    <small>
                      {image.split} · ground truth: {image.ground_truth_class}
                    </small>
                  </span>
                </button>
              ))}
            </div>
            <div className="toolbar">
              <button disabled={page <= 1} onClick={() => setPage(page - 1)}>
                Previous images
              </button>
              <button
                disabled={page >= data.total_pages}
                onClick={() => setPage(page + 1)}
              >
                Next images
              </button>
            </div>
          </>
        )}
      </State>
    </div>
  );
}
