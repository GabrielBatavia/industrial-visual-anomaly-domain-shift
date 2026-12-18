import { useState } from "react";
import { Link } from "react-router-dom";
import { facets } from "./content";
import { EvidenceLabel, SourceLink } from "./shared";
export function Comparison({ params, change }) {
  const facet = facets.find((f) => f.id === params.get("facet")) || facets[0];
  const [paradigm, setParadigm] = useState("detection");
  const [question, setQuestion] = useState("baseline");
  return (
    <section aria-label="Comparative method explanation">
      <EvidenceLabel kind="conceptual" />
      <h2>Related ideas, different implementations</h2>
      <p>
        Compare one methodological choice at a time. These are source-linked
        explanations, not a new performance benchmark between implementations.
      </p>
      <div className="toolbar">
        {facets.map((f) => (
          <button
            key={f.id}
            aria-pressed={f.id === facet.id}
            onClick={() => change({ facet: f.id })}
          >
            {f.title}
          </button>
        ))}
      </div>
      <h3>{facet.question}</h3>
      <div className="ex-compare">
        <article>
          <h4>Original paper</h4>
          <p>{facet.paper}</p>
          <SourceLink
            path="independent_review/literature/patchcore_paper.txt"
            label="Read archived paper text"
          />
        </article>
        <article>
          <h4>Official implementation</h4>
          <p>{facet.official}</p>
          <SourceLink
            path="independent_review/literature/patchcore_official.py"
            label="Read archived official PatchCore code"
          />
          <p>
            <SourceLink
              path="independent_review/literature/patchcore_common.py"
              label="Read archived common/scoring code"
            />
          </p>
        </article>
        <article>
          <h4>Local Simplified PatchCore</h4>
          <p>{facet.local}</p>
          <SourceLink path={facet.source} label="Read local implementation" />
        </article>
      </div>
      <aside className="ex-interpretation">
        <h4>Why the distinction matters</h4>
        <p>{facet.meaning}</p>
      </aside>
      <details>
        <summary>Primary source provenance and scope</summary>
        <p>
          The archived paper/code informed the local review. The official
          default code path was also checked against the public source during
          this enhancement. Defaults and branches can differ; these comparisons
          are not a claim that every repository configuration is identical.
        </p>
        <p>
          <a
            href="https://arxiv.org/abs/2106.08265"
            target="_blank"
            rel="noreferrer"
          >
            Roth et al., Towards Total Recall in Industrial Anomaly Detection
          </a>{" "}
          ·{" "}
          <a
            href="https://github.com/amazon-science/patchcore-inspection/blob/main/src/patchcore/patchcore.py"
            target="_blank"
            rel="noreferrer"
          >
            Official PatchCore source
          </a>{" "}
          ·{" "}
          <a
            href="https://github.com/amazon-science/patchcore-inspection/blob/main/src/patchcore/common.py"
            target="_blank"
            rel="noreferrer"
          >
            Official FAISS/aggregation source
          </a>
        </p>
      </details>
      <h3>Anomaly detection versus binary classification</h3>
      <div className="toolbar">
        <button
          aria-pressed={paradigm === "detection"}
          onClick={() => setParadigm("detection")}
        >
          Normal-only reference detector
        </button>
        <button
          aria-pressed={paradigm === "classification"}
          onClick={() => setParadigm("classification")}
        >
          Supervised binary classifier
        </button>
      </div>
      <div className="ex-paradigm" aria-live="polite">
        {paradigm === "detection" ? (
          <>
            <p>
              <strong>Recorded local protocol:</strong> training normals →
              frozen feature memory → normal validation scores choose a
              threshold → normal and defective test labels evaluate it.
            </p>
            <p>
              Target defective labels do not fit the bank or tune the threshold.
              ImageNet supervised pretraining still supplies the representation.
              A distance score expresses deviation from this normal reference,
              not the probability that a defect is physically present.
            </p>
          </>
        ) : (
          <>
            <p>
              <strong>
                Conceptual alternative, not an experiment run here:
              </strong>{" "}
              target normal + defective labels → fit a discriminative boundary →
              calibrate/validate without test leakage → evaluate held-out
              examples.
            </p>
            <p>
              Such a classifier learns from labeled examples of both target
              classes. It may miss unrepresented defect types; normal-only
              detection has different assumptions, not an automatic performance
              advantage. No classifier result is invented in this comparison.
            </p>
          </>
        )}
      </div>
      <h3>Baseline performance versus robustness analysis</h3>
      <label>
        Research question
        <select
          aria-label="Comparison research question"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        >
          <option value="baseline">
            How well does the baseline separate the original classes?
          </option>
          <option value="association">
            Which photometric statistics are associated with scores?
          </option>
          <option value="robustness">
            What happens when the same images are transformed?
          </option>
        </select>
      </label>
      <div aria-live="polite">
        {question === "baseline" ? (
          <p>
            EXP001 establishes saved scores and decisions on the original
            historical split. A high AUROC supports discrimination on those
            examples; it does not establish stable operating decisions after
            input changes.
          </p>
        ) : question === "association" ? (
          <p>
            EXP002 compares image statistics and score associations. Pooled and
            within-class relationships can differ. Observational associations
            motivate a question; they cannot establish acquisition bias or
            isolate a physical mechanism.
          </p>
        ) : (
          <p>
            EXP003 repeats defined digital perturbations on the same 870 images
            with the detector and threshold fixed. It evaluates ranking, score
            and decision changes on that exploratory historical set. Physical
            lighting robustness and untouched confirmatory evaluation remain
            separate questions.
          </p>
        )}
      </div>
      <div className="toolbar">
        <Link to="/explain?section=flow&flow=research">
          Follow the experiment progression
        </Link>
        <Link to="/explain?section=results">Explain a saved result</Link>
        <Link to="/methodology">Open full methodology</Link>
      </div>
    </section>
  );
}
