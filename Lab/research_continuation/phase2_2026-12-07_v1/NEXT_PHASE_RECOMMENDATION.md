# Next-phase recommendation

No robustness intervention is justified for deployment or a confirmatory performance claim by Phase 2 alone. No mitigation is implemented here.

If one intervention hypothesis is prioritized for a separately authorized next study, use **robust upper-tail patch aggregation** in place of a single maximum, with its rule and parameter selected on source development/normal validation data before target evaluation. This is a research priority, not a selected winning configuration: no k, percentile or threshold has been optimized on these test labels.

The measured rationale is the large positive selection increment B and low top-k overlap in normal images: p0 selection is required for 19/29 new dark false positives, 29/34 at brightness 1.10, and 54/79 at contrast 1.30. These exact computational diagnostics motivate testing sensitivity to extremes. They do not prove that top-k averaging will work. No general target-only method has access to the original p0.

Counterevidence constrains that proposal: only 18/79 severe-bright new false positives require B, and the full distance distribution and ranking also deteriorate. Aggregation alone may fail there. Smooth-boundary controls are probes that alter stimuli and do not establish a deployable illumination repair; mean matching and absence of hard clipping do not restore the frozen threshold. Threshold-only recalibration cannot be presumed to fix ranking collapse. Rounding-policy changes do not remove the severe failure.

The prerequisite is a frozen development/evaluation plan with credible grouping and an independent component/session holdout if obtainable. Without it, a follow-up aggregation study remains exploratory. Do not start it, rebuild the bank, alter deployed scoring or acquire data under the Phase 2 authorization.
