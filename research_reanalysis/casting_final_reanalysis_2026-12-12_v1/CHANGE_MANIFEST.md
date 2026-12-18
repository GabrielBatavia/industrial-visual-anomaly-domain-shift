# Perubahan paket dan integrasi

12 Desember 2026, Asia/Taipei.

New versioned package: research_reanalysis/casting_final_reanalysis_2026-12-12_v1. It contains the20 requested documents (including source manifest JSON), scripts/config/tests, CSV/JSON results,16 PNG/SVG figure pairs, execution logs, source preservation and UI evidence. Previous packages are not overwritten.

Intentional application/status edits:

- Lab/backend/app/main.py
- Lab/frontend/src/main.tsx
- Lab/backend/app/api/reanalysis.py
- Lab/frontend/src/Reanalysis.tsx
- Lab/frontend/src/Reanalysis.test.tsx
- Lab/tests/test_reanalysis.py
- Lab/runtime/final_reanalysis_current.json
- RESEARCH_STATUS.md
- Lab/README.md
- Lab/docs/AGENT_HANDOVER.md
- Lab/docs/IMPLEMENTATION_STATUS.md
- Lab/docs/ACCEPTANCE_CHECKLIST.md
- Lab/docs/CHANGELOG.md

Existing main.py/main.tsx receive only router/import/navigation additions; inherited user changes remain. New UI/API/tests implement read-only final reanalysis, not experiments. Documentation continuity and current research status link this package. Original status/continuity documents before this task's final update are backed up under original_documentation/. Compiled frontend/dist and runtime service/Bridge metadata change as expected from build and local launch; no dependencies were installed. No Git staging/commit/history rewrite or external publishing.

Integrity: protected source manifest hashes every registered input, including1,300 primary files and the entire previous reassessment package. Some historical MVTec paths are hashed solely to preserve the inherited integrity baseline; no historical experiment outcomes are analyzed or reactivated. PRESERVATION_VERIFICATION.json reports the exact count and mismatches; it is not a full-disk hash policy. Scientific configs, splits, checkpoint/bank, old scores, Phase1/Phase2 and prior review outputs are unchanged. Only files inside this new package are regenerated during implementation. ANALYSIS_PROTOCOL.md/config.json remain frozen inputs.

See logs for resolved failed attempts and passing checks. One analysis with different S0 Monte Carlo weights was recomputed so S0 uses exactly the same primary bootstrap draws as the primary table; this was an implementation consistency correction, not outcome selection or protocol revision.
