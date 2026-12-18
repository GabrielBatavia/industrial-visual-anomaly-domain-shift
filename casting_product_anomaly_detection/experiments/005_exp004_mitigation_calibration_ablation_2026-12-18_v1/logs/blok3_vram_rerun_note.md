# Blok 3 run 1 (archived, not used for reporting)

Run 1 (11:56-12:23 local) measured valid per-config latency but its VRAM peak columns were contaminated by a
cumulative allocation artifact: FlexPatchCore/PatchCore registers forward hooks (bound methods) that form
reference cycles, so `del model; torch.cuda.empty_cache()` between configurations did not release the previous
model before Python cyclic GC ran. `baseline_vram_allocated_mib` therefore grew across configurations
(294 MiB for the first configuration up to 2657 MiB for the last), inflating `peak_vram_allocated_mib` /
`peak_vram_reserved_mib` cumulatively. The raw files are archived in logs/ and are NOT reported.

Run 2 (after patch: gc.collect() before baseline reset and after each config) re-measures all 96 cells with the
same script, checkpoints, warmup/iteration counts, and no concurrent workload. Only run 2 tables are reported
in tables/exp004_blok3_latency_vram_benchmark.csv.
