# Eksekusi dan verifikasi

12 Desember 2026, Asia/Taipei.

Status: verified for the specified stored-evidence reanalysis. No CNN/model forward pass, feature extraction, training, bank reconstruction, mitigation, dataset acquisition or test-optimal threshold selection was performed.

Scientific fixtures/data tests: **15 passed**, logs/statistical-tests.log. Coverage: confusion, equality>=, weighted AUC with tied/repeated observations versus sklearn, ID alignment/missingness, rounding ambiguity, deterministic class-preserving image bootstrap, whole mixed-label groups, degeneracy, Holm, primary transitions, fixed-domain/AUROC invariance and actual source hashes. Fixtures are synthetic only for software tests and are never included in scientific tables.

Lab API and existing Phase1/Phase2 regressions: **33 passed**, logs/lab-api-tests.log; one existing Starlette/httpx deprecation warning retained. Tests include actual2100-ish source release validation, all registered condition pairing contract, missing release, whitelist/path rejection and isolated tamper fixture. This is not a claim of the entire Lab backend suite.

Frontend: **26 passed**, logs/frontend-tests.log; build passed, logs/frontend-build.log. The pre-existing large Plotly chunk warning remains; no unmeasured web-vitals claim. Browser: **7 groups passed**, logs/browser-verification.json. Slider and keyboard/reset,870 actual pairs for each20 condition,29 normal newFP filter,empty states,reports,21 existing SPA route responses and chart rendering/no global overflow at1440/900/390px. No page errors. Route HTTP smoke does not replace exhaustive old-route interaction testing.

Scientific figures:16 actual-data figures, each PNG and SVG, with sources/captions in artifacts/figure_manifest.json. Representative failure images link to existing local Lab evidence; no new image/model output or public redistribution. Visual QA inspected selected statistical figures and desktop/mobile screenshots, not every individual source panel.

Calibration B=20,000 plus independent20,000 Monte Carlo check; test B=10,000 per specified resampling scheme. Source-image and cluster weights preserve paired conditions. All seeds/methods in config.json and frozen ANALYSIS_PROTOCOL.md. Statistical code and environment are recorded; no inference reproduction is claimed. Exact original80 unrounded validation outputs remain BLOCKED; rounded calibration reconstruction and documented half-unit envelope are complete.

Execution: run_analysis.py → render_package.py → statistical/data tests → publish_lab.py → API/frontend/build/browser verification → finish_package.py. Source code final hashes: CODE_MANIFEST.json. First attempts exposed an empty legacy CSV schema, a render f-string typo, a missing jsdom test annotation, and browser startup wait; corrected runs passed. Earlier attempt logs retained. No source scientific artifact was edited to fix those software issues.

Lab page: http://127.0.0.1:8421/reanalysis . Read-only API serves only hash-registered artifacts. Source-file checks and missing/tamper states fail closed; no HTTP analysis execution. Final focused visual checks additionally verify rendered axis labels and all3 responsive widths, logs/visual-verification.json. Local publishing is the explicitly authorized Lab integration, not external publication.

Readiness: READY FOR THESIS DRAFTING within the bounded descriptive objective. Academic title/contribution approval, independent confirmation and production robustness are not complete.
