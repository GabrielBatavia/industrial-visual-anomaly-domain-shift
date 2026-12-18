# Visual pipeline validation

2 December 2026 (Asia/Taipei). Tested against the actual local Lab application at `http://127.0.0.1:8421`, using the existing isolated `.venv` and installed frontend dependencies. No scientific code was executed.

| Check | Command / evidence | Observed result |
| --- | --- | --- |
| Frontend regressions | `npm --prefix frontend test`; runtime/qa/pipeline-frontend-tests.log | 18 tests across six files passed; includes four new split-role/saved-label checks |
| Relevant API regressions | `.venv/Scripts/python.exe -m pytest tests/test_explainability.py -q`; runtime/qa/pipeline-api-tests.log | Seven passed; existing Starlette TestClient deprecation warning |
| Production frontend | `npm --prefix frontend run build`; runtime/qa/pipeline-build.log | TypeScript/Vite passed; existing large Plotly/editor chunk warning remains |
| Actual new UI | `.venv/Scripts/python.exe scripts/browser_pipeline.py`; runtime/qa/pipeline/report.json | Nine workflow groups passed; eight linked sources returned HTTP 200; no page errors or HTTP 5xx |
| Existing explainability | `.venv/Scripts/python.exe scripts/browser_explainability.py`; runtime/qa/explainability/browser-report.json and pipeline-explainability-regression.log | All seven groups and 16 route/viewport cases passed; no browser errors |
| Main application regression | `.venv/Scripts/python.exe scripts/browser_smoke.py`; runtime/qa/pipeline-smoke.log and runtime/qa/browser-report.json | All 20 routes, global search and presentation drill-down/return passed; no browser errors |
| Protected integrity | capture_protected_manifest.py `--verify` with separate pipeline-integrity-before.json / pipeline-integrity-after.json | Both raw checks return 1 for the same known run.cmd/root-metadata differences; comparison has zero new discrepancies and zero changed/missing baseline files |

The new Edge checks exercise the 512px actual source image on hover; mouse-only Escape; keyboard focus/Enter; all 19 pinned stages and source links; the saved brightness 0.60 example's score 2.399470, frozen threshold 2.367706 and normal→defective/FP transition; alternative decision branches; fit-branch rejection of the selected test photograph; reconstructed RGB previews and descriptor index 1023; actual saved maps and missing-map recovery; URL reload; zoom/fit/background drag; pagination/search/empty results; training image selection and disabled stress controls; per-image validation score with no test outcome; four saved condition changes without stale previews; and 390/768/1440 layouts with no document-level horizontal overflow. Screenshots are in runtime/qa/pipeline.

Implementation defects found and corrected during testing: mouse-only hover did not bubble Escape to the diagram's keyboard handler (added a scoped document listener); the older Methodology `.pipeline` rules stretched the new toolbar (renamed the new root); global muted `small` text made dark-stage subtitles too faint (explicit high-contrast subtitle color); select labels included nested option text (explicit accessible names); and fit retained previous pan coordinates (fit now resets pan and considers both dimensions). The final browser run passed after these changes.

Scientific inspection used the existing read-only model/dataset/stress scripts and saved predictions/threshold/validation sources. The default case's original score/prediction and shifted score/prediction are read directly from EXP003's saved row. Raw and smoothed maxima are read from registered diagnostic metadata. These checks validate traceability and UI behavior; they are not a new scientific replication or physical-causation/localization validation.

The original manifest remains unchanged. The known parent `F:\SkripsiIndo\run.cmd` was previously authorized and already present before this task; it accounts for an added-file record and the root-level count/size record. See runtime/qa/pipeline-integrity-comparison.json. No training, inference, EXP004, protected research edits or public binding occurred.

Lab Bridge software-only session: `5a088adc64dc457894130e12a97a7852` (integration-test attribution). Session completion records the delivered diagram and validation, without creating a scientific experiment.
