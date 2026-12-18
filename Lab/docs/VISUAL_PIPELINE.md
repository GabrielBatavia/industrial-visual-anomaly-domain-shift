# Dataset-linked visual method pipeline

The subsequent [evidence-grounded upgrade](EXPLORER_DELIVERY.md) supersedes this initial diagram's limited intermediate coverage: actual selective features/descriptors/neighbors are now available through isolated verified extraction. The web application still never starts a model. See [EXPLORER_GUIDE.md](EXPLORER_GUIDE.md) for current usage and exact availability limits.

Added 2 December 2026 (Asia/Taipei). Open `/explain?section=flow&flow=patchcore&view=diagram`. The original step-by-step explanations remain available, including existing `step` deep links. The default PatchCore view now opens the branching diagram.

The user's reference requests a branching flowchart with actual selectable dataset images and image previews on hover. The implementation uses native HTML stage buttons over an SVG arrow layer, within the existing React architecture. It adds no dependency, database migration or backend endpoint. Inter, neutral document surfaces, restrained dark stage nodes and the existing blue selection indicator follow DESIGN.md. The dark nodes indicate the selected image's dataset role; source/decision text supplies the meaning independently of color. Solid arrows indicate data flow and dashed arrows frozen dependencies.

## Interactions

- Select any of the 1,300 registered primary collection images using filename/ID search, split filters and pagination. The excluded secondary collection is not used.
- Hover or focus one of 19 stages for a real photograph or relevant stored panel and a short explanation. Escape dismisses the preview, including a mouse-only hover. Click/Enter pins full input/output, action, scientific significance, limitations and source links below the diagram. Touch users can pin the same details.
- Zoom in/out (20–150%), restore 100%, fit both graph dimensions and reset the pan, and scroll or drag the background to inspect the graph. The canvas scrolls locally on narrow screens; text explanations retain ordinary reading size.
- Choose among the saved EXP003 conditions for test images. Training and validation selections use original pixels. Pinned stage, image and saved condition are URL state and survive reload or evidence drill-down/back navigation. Hover and zoom are local inspection state.
- At feature stages, move the descriptor-index slider to locate one of the 1,024 positions on the selected input photograph. This is explicitly a conceptual lattice overlay, not an activation map or independent pixel crops.

## Scientific roles and evidence

The upper branch preprocesses training normals, extracts frozen WideResNet50-2 features, aligns/aggregates descriptors and describes the recorded coreset memory fit. The calibration branch scores validation normals against that bank and freezes the saved P95 threshold. The evaluation branch applies original pixels or a saved EXP003 photometric condition, resizes/normalizes, extracts/aligns/aggregates features, computes nearest-normal distances, takes the maximum raw patch distance and applies the frozen decision rule. A separate distance-map branch describes upsampling/smoothing for visualization. It does not feed the decision score.

The selected image is never shown as an input to a different split's branch. Test/defective images do not build the memory bank or calibrate the threshold. Validation selections link to their own saved `validation_scores.csv` row without assigning test outcomes. Training selections have no fabricated score.

Actual photographs use the registered source file. Reconstructed model-input previews call the existing hash-checked deterministic pixel endpoint and display the transformation provenance and original SHA-256. RGB previews are before ImageNet channel normalization. The full-resolution transform, clip/round and PIL Bilinear resize order follows the local EXP003 script. No torch/model code is invoked by this layer.

Test predictions come from saved per-image EXP003 records, or registered EXP001 baseline predictions for original pixels. They retain recorded label decisions instead of recalculating them from rounded scores. Ground truth, prediction, FP/FN/TP/TN, original/shifted score and threshold are distinct. The CSV's six-decimal threshold and EXP001 JSON's five-decimal summary are labeled according to their precision.

Only eight selected EXP003 diagnostic cases have stored raw maps. For those cases, the graph displays the original saved diagnostic PNG and links its NPZ provenance. Raw versus smoothed maxima are distinguished. Other image/condition combinations have an explicit missing-map state and a control to select a genuine saved example. No feature activations are fabricated: backbone feature tensors were not persisted for arbitrary images. Heatmaps represent uncalibrated distance responses, not defect probabilities or validated localization.

The default image `casting_512x512_ok_front_cast_ok_0_5728` under `brightness_0.60` is a saved normal image whose prediction changes from normal to defective. This is a traceable example, not a general proof of causation.

## Code and validation

Frontend files: `explain/pipelineData.ts`, `PipelineCanvas.tsx`, `PipelineImagePicker.tsx`, `PipelineDiagram.tsx`, `pipeline.css`; existing `Flows.tsx` integrates the diagram/notes switch. Existing API request-path guards prevent previous selections' responses from appearing as current evidence. The diagram's CSS root is `ex-pipeline` to avoid colliding with the older Methodology page's `pipeline` styles.

Validation commands and measured results belong in VISUAL_PIPELINE_VALIDATION.md. Browser coverage lives in `scripts/browser_pipeline.py`; scientific role and saved-label regression checks live in `pipelineData.test.ts`. Run the existing explainability browser suite after shared flow changes. Source artifacts, research environments and the original integrity manifest remain read only.
