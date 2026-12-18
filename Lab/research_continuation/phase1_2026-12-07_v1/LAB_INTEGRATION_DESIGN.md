# Lab integration design

Integrate only after the new analytical release passes its identity and numerical gates. Preserve the existing Explain flows, source viewers, Results and teaching generations.

Chosen approach: add a Phase 1 evidence section inside the existing `/explain` interface. An alternative separate application would duplicate navigation and plotting. Merely linking static reports would hide paired identities and make failure exploration harder. The section reuses existing Plot, DataTable, State and document styles without a redesign or new dependency.

Read-only API contracts load a hash-verified published release, validate source identities, expose a summary and one selected condition's actual per-image rows, serve selected case figures, and allow a fixed list of protocol/result/report downloads. Missing/unvalidated releases show unavailable; changed artifacts/sources are withheld. No HTTP endpoint imports torch or executes scientific work.

The view answers: how ranking and fixed-threshold decisions differ; how actual full-dimensional patch/layer drift changes; how paired score distributions move; how one fixed training-bank PCA displays image-mean descriptor proxies; which cases are stable, newly wrong or corrected; and which configuration/source hashes support each result. Labels distinguish reused scores, newly measured features, derived statistics and projection proxies. All conditions remain explicitly exploratory and not severity matched.

Controls: URL-persisted historical condition, class/transition filters, case selection, existing chart zoom/legend/reset and report downloads. Loading/error/empty/reference-only states are explicit. Native labels/controls/links retain keyboard access. Galleries use actual generated, validated PNGs with dimensions and descriptive alt text; no synthetic scientific placeholders.

Reading this as: scientific evidence inspection for an S1 researcher, using Lab's existing document canvas and blue link accent. ENERGY 1 / RHYTHM 2 / MOTION 1. White canvas/Inter preserve long-form consistency; tables support exact values; scatterplots explain shared projection; paired galleries explain concrete errors; no decorative assets or motion are added. Build and browser checks must finish before claiming this integration verified.
