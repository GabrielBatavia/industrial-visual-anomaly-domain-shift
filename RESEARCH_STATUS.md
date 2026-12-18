# Active casting research status

Updated 12 December 2026. Dataset: casting_512x512 from the Kaggle Casting Product source. Researcher-selected scope is active; final approved thesis title is unverified.

Completed technical work: dataset/split preparation, normal-only baseline, reproduction A/B, AUDIT002, observational EXP002, digital stress EXP003, Phase 1 frozen feature extraction and Phase 2 diagnostic controls. Their completion is documented, not a claim that all inference was reproduced during this review.

Current verification: this review recomputes saved-score metrics and performs bounded dataset, checkpoint and stored-array checks. See [research_reassessments/casting_research_reassessment_2026-12-12_v1](research_reassessments/casting_research_reassessment_2026-12-12_v1/README.md) and its verification JSON/CSV. Scientific status remains exploratory, conditional on one dataset/split/pipeline. No physical identities, untouched component holdout, physical-lighting causality or validated mitigation is established. Historical MVTec and acoustic results are excluded from current evidence.

Independent verdict: **REFINE SUBSTANTIALLY**. Preserve casting and existing method for a descriptive undergraduate thesis; narrow claims, reconcile calibration/dependence/novelty limitations, and approve a final question with the supervisor. A second dataset, new algorithm and official implementation are not mandatory for that bounded aim. They become relevant only for broader claims. Do not begin the next experimental phase.


## Final casting reanalysis, 12 December 2026

Verified package: [Final Research Reanalysis](/F:/SkripsiIndo/research_reanalysis/casting_final_reanalysis_2026-12-12_v1/README.md). Calibration/precision and paired/dependence reanalysis completed using stored scores/grids only. Primary deltaFPR+32.58pp, image-bootstrap95% CI22.47–42.70pp. Direction persists across validation-supported threshold and strong/broad scenarios; magnitude depends on tau. DeltaAUROC is small and changes sign under broad exclusion; no equivalence established. No new inference/training/mitigation or EXP004. Original tau preserved. Exact reconstruction of80 original unrounded validation outputs BLOCKED; rounded-envelope audit completed. Physical component/session IDs, untouched confirmation and expert visibility labels remain absent.

Technical verdict: READY FOR THESIS DRAFTING for a bounded descriptive exploratory study, not final scientific/academic approval. Proposed contribution/title/RQs require supervisor approval. Lab read-only viewer: http://127.0.0.1:8421/reanalysis . Statistical tests15, relevant API/Phase1/Phase2 tests33, frontend tests26, build and browser checks passed; raw logs and scope of checks are in the package. No remaining mandatory model experiment for this aim; extended claims need new authorized evidence.
