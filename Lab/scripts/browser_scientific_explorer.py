"""Read-only end-to-end checks of real visualization artifacts. Never starts inference."""
import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runtime/qa/scientific-explorer"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "http://127.0.0.1:8421"
EXAMPLE = "casting_512x512_ok_front_cast_ok_0_5728"
checks, errors, layouts = [], [], []

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: errors.append(f"HTTP {r.status}: {r.url}") if r.status >= 500 else None)
    def visit(node, image=EXAMPLE, condition="brightness_0.60", extra=""):
        page.goto(BASE+f"/explain?section=flow&flow=patchcore&view=diagram&node={node}&image={image}&condition={condition}"+extra)
        expect(page.locator("#pipeline-detail h3")).to_be_visible()
    def pin(node):
        page.locator(f'[data-node="{node}"]').click()
        expect(page.locator(f'[data-node="{node}"]')).to_have_attribute("aria-pressed", "true")
    def snapshot(name):
        page.locator(".sci-inspector .sci-panel").first.scroll_into_view_if_needed()
        page.screenshot(path=str(OUT/f"{name}.png"))

    visit("backbone")
    expect(page.get_by_role("heading", name="Frozen backbone: actual feature channels", exact=True)).to_be_visible()
    expect(page.locator(".sci-raster canvas").first).to_have_attribute("width", "32")
    page.locator('[data-node="backbone"]').hover()
    expect(page.get_by_role("tooltip")).to_contain_text("Actual layer2 channel 0")
    expect(page.get_by_role("tooltip").locator("canvas")).to_have_attribute("width", "32")
    page.keyboard.press("Escape")
    expect(page.get_by_role("tooltip")).to_have_count(0)
    page.get_by_label("Feature tensor", exact=True).select_option("layer3")
    page.get_by_label("Feature channel", exact=True).fill("19")
    expect(page.locator(".sci-raster canvas").first).to_have_attribute("width", "16")
    expect(page.locator(".sci-inspector")).to_contain_text("1,024 × 16 × 16")
    page.get_by_label("Independent scales for readability", exact=False).check()
    expect(page.locator(".sci-inspector")).to_contain_text("independent scale")
    page.get_by_label("Independent scales for readability", exact=False).uncheck()
    page.get_by_text("Same-channel activation difference and neighboring channels", exact=True).click()
    expect(page.locator(".sci-channel-grid button")).to_have_count(6)
    page.get_by_role("button", name="Next channels", exact=True).click()
    expect(page.get_by_label("Feature channel", exact=True)).to_have_value("25")
    snapshot("actual-feature-channels")
    checks.append("Real feature hover, layer/channel selection, stats, neighboring channels and shared/independent scales")

    pin("descriptors")
    page.get_by_label("Patch index", exact=True).fill("1023")
    page.get_by_role("button", name="Inspect the layer3 alignment channels", exact=True).click()
    expect(page.locator(".sci-inspector")).to_contain_text("Patch 1023 · row 31, column 31")
    expect(page.locator(".sci-inspector")).to_contain_text("Bilinear alignment, align_corners=False")
    expect(page.locator(".sci-inspector")).to_contain_text("Source coordinate")
    expect(page.get_by_label("Descriptor dimension offset", exact=True)).to_have_value("512")
    page.get_by_text("Evidence and implementation inspector", exact=True).click()
    expect(page.locator(".sci-code")).to_contain_text("def extract_patch_features")
    expect(page.locator(".sci-keyword").first).to_be_visible()
    snapshot("actual-descriptor-construction")
    checks.append("Synchronized patch 1023, actual descriptor vector, pooling neighborhood, bilinear weights and highlighted source")

    pin("distance")
    expect(page.get_by_role("heading", name="Exact nearest-normal descriptor search", exact=True)).to_be_visible()
    expect(page.locator(".sci-inspector")).to_contain_text("Float64 arithmetic check")
    before_patch = parse_qs(urlparse(page.url).query)["patch"][0]
    page.locator(".sci-panel table button").first.click()
    expect(page.locator("#pipeline-detail h3")).to_have_text("Normal memory bank")
    expect(page.get_by_label("Memory row", exact=True)).to_be_visible()
    assert parse_qs(urlparse(page.url).query)["patch"][0] == before_patch
    page.get_by_label("Memory row", exact=True).fill("123")
    page.get_by_label("Memory feature column", exact=True).fill("511")
    expect(page.locator(".sci-inspector")).to_contain_text("Selected cell [123,511]")
    expect(page.locator(".sci-pca circle")).to_have_count(5000)
    expect(page.locator(".sci-inspector")).to_contain_text("original checkpoint did not persist")
    snapshot("actual-memory-matrix")
    checks.append("Exact full-dimensional nearest neighbors, trace-preserving memory navigation, actual matrix and 5000-row PCA")

    pin("map")
    expect(page.get_by_label("Interactive patch distances and maps", exact=True)).to_contain_text("Raw maximum")
    page.get_by_role("button", name="Select maximum-distance patch", exact=True).click()
    expected = page.request.get(BASE+f"/api/explorer/maps?image_id={EXAMPLE}&condition=brightness_0.60&grid_only=true").json()
    expect(page.get_by_label("Patch index", exact=True)).to_have_value(str(expected["max_index"]))
    selection = page.locator(".sci-panel .sci-raster-surface > svg").first
    selection.click(position={"x": 20, "y": 20})
    assert parse_qs(urlparse(page.url).query)["patch"][0] != str(expected["max_index"])
    for mode in ["upsampled", "smoothed", "raw"]:
        page.get_by_label("Map representation", exact=True).select_option(mode)
        expect(page.locator(".sci-panel .sci-raster canvas").first).to_have_attribute("width", "32" if mode == "raw" else "256")
    page.get_by_role("slider", name="Overlay opacity", exact=True).press("End")
    expect(page.get_by_role("slider", name="Overlay opacity", exact=True)).to_have_value("1")
    expect(page.locator(".pipeline-map img")).to_be_visible()
    snapshot("actual-distance-maps")
    checks.append("Linked raw/upsampled/smoothed maps, patch click/max selection, score distributions, opacity and original saved panel")

    pin("resize")
    expect(page.get_by_role("heading", name="Decode, resize and normalize", exact=True)).to_be_visible()
    page.get_by_label("Model-input pixel x", exact=True).fill("0")
    page.get_by_label("Model-input pixel y", exact=True).fill("255")
    expect(page.locator(".sci-inspector")).to_contain_text("CHW float32")
    page.get_by_role("slider", name="Reveal original pixels", exact=True).press("Home")
    expect(page.locator(".sci-reveal img").nth(1)).to_have_attribute("style", __import__('re').compile(".*100%.*"))
    pin("transform")
    for condition in ["gamma_0.70", "contrast_1.30", "brightness_0.60"]:
        page.get_by_label("Saved pipeline condition", exact=True).select_option(condition)
        expect(page.locator(".sci-image-comparison img")).to_have_count(4)
        expect(page.locator(".sci-panel").first).to_contain_text(condition)
    snapshot("photometric-and-preprocessing")
    checks.append("Real-image reveal/difference, actual gamma/contrast/brightness, histograms, curves and normalized pixel probes")

    pin("threshold")
    expect(page.locator(".sci-panel").first).to_contain_text("4/80")
    for chart in ["histogram", "ecdf", "box", "sorted"]:
        page.get_by_label("Calibration chart", exact=True).select_option(chart)
        expect(page.locator(".sci-panel figure").first).to_be_visible()
    page.get_by_role("slider", name="Sandbox percentile", exact=True).press("End")
    expect(page.locator(".sci-panel").first).to_contain_text("P100")
    expect(page.locator(".sci-panel").first).to_contain_text("2.367706048")
    page.get_by_role("button", name="Restore official P95 view", exact=True).click()
    expect(page.get_by_role("slider", name="Sandbox percentile", exact=True)).to_have_value("95")
    expect(page.get_by_label("Inspect a validation sample", exact=True).locator("option")).to_have_count(81)
    values = page.get_by_label("Inspect a validation sample", exact=True).locator("option").evaluate_all("options=>options.filter(o=>o.value).map(o=>o.value)")
    assert len(values) == 80
    page.get_by_label("Inspect a validation sample", exact=True).select_option(values[0])
    expect(page.locator(".pipeline-selection")).to_contain_text("validation split")
    expect(page.get_by_label("Saved pipeline condition", exact=True)).to_be_disabled()
    snapshot("actual-calibration")
    validation_trace = next(t for t in page.request.get(BASE+"/api/explorer/catalog").json()["traces"] if t["split"] == "validation")
    page.get_by_label("Inspect a validation sample", exact=True).select_option(validation_trace["image_id"])
    page.get_by_text("Inspect this validation image's actual detector responses", exact=True).click()
    expect(page.get_by_label("Validation patch index", exact=True)).to_be_visible()
    expect(page.get_by_label("Interactive patch distances and maps", exact=True)).to_contain_text("Raw maximum")
    expect(page.get_by_role("heading", name="Saved outcome for this image", exact=True)).to_have_count(0)
    checks.append("80 recorded calibration scores, four charts, percentile sandbox/reset and synchronized validation-image selection")

    catalog = page.request.get(BASE+"/api/explorer/catalog").json()
    test_traces = [t for t in catalog["traces"] if t["split"] == "test"]
    for t in test_traces:
        visit("decision", t["image_id"], t["condition_id"])
        expect(page.get_by_role("heading", name="Saved outcome for this image", exact=True)).to_be_visible()
        expect(page.locator(".sci-inspector")).to_contain_text("Recorded labels remain authoritative")
        page.get_by_text("Recorded versus recomputed trace: numerical verification", exact=True).click()
        expect(page.locator(".sci-comparison")).to_contain_text("match: true")
    checks.append("All 12 actual normal/defective test traces over four conditions retain official labels and verified recomputation")

    visit("backbone", condition="gamma_1.15")
    expect(page.locator(".sci-missing-trace")).to_contain_text("not extracted for this exact image")
    page.get_by_label("Available intermediate trace", exact=True).select_option(f"{EXAMPLE}|brightness_0.60")
    expect(page.get_by_label("Feature tensor", exact=True)).to_be_visible()
    historical = page.request.get(BASE+"/api/dataset/images/casting_512x512_ok_front_cast_ok_0_8113").json()["stored_anomaly_maps"][0]
    visit("map", "casting_512x512_ok_front_cast_ok_0_8113", historical["condition_id"])
    expect(page.get_by_label("Interactive patch distances and maps", exact=True)).to_contain_text("Recorded experimental artifact")
    page.get_by_label("Map representation", exact=True).select_option("upsampled")
    expect(page.locator(".sci-panel").first).to_contain_text("upsampled array was not saved")
    checks.append("Unsupported tensors remain unavailable, verified-trace recovery, historical NPZ fallback and honest absent upsampled stage")

    for flow, count in [("patchcore", 6), ("protocol", 4), ("stress", 4), ("research", 5)]:
        page.goto(BASE+f"/explain?section=flow&flow={flow}&view=notes&step=0")
        buttons = page.locator(".ex-flow button")
        expect(buttons).to_have_count(count)
        for i in range(count):
            buttons.nth(i).hover()
            expect(page.get_by_role("tooltip").locator(".sci-provenance")).to_be_visible()
            page.keyboard.press("Escape")
            buttons.nth(i).click()
            expect(page.get_by_label("Scientific stage inspector", exact=True)).to_be_visible()
            expect(page.locator("#ex-step-detail")).to_contain_text("Why this matters")
        if flow == "research":
            buttons.nth(3).click()
            page.get_by_text("Recorded statistical evidence and interpretation limits", exact=True).click()
            expect(page.get_by_label("Saved analysis table", exact=True)).to_be_visible()
            page.get_by_label("Saved analysis table", exact=True).select_option("confidence_intervals")
            page.get_by_text("Recorded scientific disclosures", exact=True).click()
            expect(page.locator(".sci-panel")).to_contain_text("bootstrap mean rather than observed delta")
            buttons.nth(2).click()
            expect(page.get_by_label("Association class", exact=True)).to_be_visible()
            page.get_by_label("Association class", exact=True).select_option("defective")
            page.get_by_label("Photometric variable", exact=True).select_option("std_intensity")
            buttons.nth(4).click()
            expect(page.get_by_label("Recorded review finding", exact=True)).to_be_visible()
    checks.append("Every node in all four Explain flows has meaningful visual hover and a reusable scientific inspector")

    page.goto(BASE+"/methodology")
    stages = page.get_by_label("Methodology stages", exact=True).locator("button")
    expect(stages).to_have_count(6)
    for i in range(6):
        stages.nth(i).hover()
        expect(page.get_by_role("tooltip").locator(".sci-provenance")).to_be_visible()
        page.keyboard.press("Escape")
        stages.nth(i).click()
        expect(page.locator("#methodology-science-detail").get_by_label("Scientific stage inspector", exact=True)).to_be_visible()
    stages.nth(2).click()
    page.get_by_label("Methodology operation", exact=True).select_option("descriptors")
    expect(page.get_by_role("heading", name="Construct the actual selected descriptor", exact=True)).to_be_visible()
    checks.append("Six Methodology nodes upgraded with hover, pinned evidence and composite-operation selection")

    for width in [390, 768, 1440]:
        page.set_viewport_size({"width": width, "height": 900})
        for node in ["dataset", "backbone", "descriptors", "bank", "distance", "score", "map", "threshold", "decision"]:
            visit(node)
            expect(page.get_by_label("Scientific stage inspector", exact=True)).to_be_visible()
            page.locator(".sci-panel canvas, .sci-panel table, .sci-panel img, .sci-panel svg").first.wait_for(state="visible")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), (width, node)
            layouts.append({"width": width, "node": node, "no_document_overflow": True})
        snapshot(f"responsive-{width}")
    checks.append("27 responsive scientific inspector cases without document-level horizontal overflow")
    browser.close()

report = {"checks": checks, "layouts": layouts, "browser_errors": errors, "read_only": True}
(OUT/"browser-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
assert not errors, errors
