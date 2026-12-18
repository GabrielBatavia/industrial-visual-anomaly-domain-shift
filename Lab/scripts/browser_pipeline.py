"""Read-only browser validation of dataset-linked method diagrams; no model run."""
import json
import time
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runtime/qa/pipeline"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "http://127.0.0.1:8421"
FLOW = BASE + "/explain?section=flow&flow=patchcore&view=diagram"
EXAMPLE = "casting_512x512_ok_front_cast_ok_0_5728"
checks, errors, layouts, sources = [], [], [], set()

def wait_loaded(page, selector, width=None):
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        dimensions = page.locator(selector).evaluate_all("images=>images.map(i=>({complete:i.complete,width:i.naturalWidth}))")
        if dimensions and all(i["complete"] and i["width"] > 0 and (width is None or i["width"] == width) for i in dimensions):
            return
        page.wait_for_timeout(100)
    raise AssertionError(f"Images did not load: {selector}")

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: errors.append(f"HTTP {r.status}: {r.url}") if r.status >= 500 else None)
    page.goto(FLOW)
    expect(page.locator(".pipeline-selection")).to_contain_text("cast_ok_0_5728.jpeg")
    expect(page.locator(".pipeline-counts")).to_contain_text("350 training normals")
    expect(page.locator(".pipeline-counts")).to_contain_text("80 validation normals")
    expect(page.locator(".pipeline-counts")).to_contain_text("870 test images")
    expect(page.locator(".pipeline-node")).to_have_count(19)
    expect(page.locator('[data-node="bank"]')).not_to_have_class(__import__("re").compile("is-route"))
    page.locator('[data-node="dataset"]').hover()
    expect(page.get_by_role("tooltip")).to_contain_text("Actual registered source photograph")
    wait_loaded(page, '.pipeline-hover img', 512)
    page.screenshot(path=str(OUT / "source-hover.png"))
    page.keyboard.press("Escape")
    expect(page.get_by_role("tooltip")).to_have_count(0)
    page.locator('[data-node="dataset"]').focus()
    expect(page.get_by_role("tooltip")).to_be_visible()
    page.keyboard.press("Enter")
    expect(page.locator("#pipeline-detail h3")).to_have_text("Source dataset")
    checks.append("Actual source hover, keyboard focus/Enter/Escape, three distinct split roles")

    for node_id in page.locator(".pipeline-node").evaluate_all("nodes => nodes.map(n => n.dataset.node)"):
        page.locator(f'[data-node="{node_id}"]').click()
        expect(page.locator("#pipeline-detail")).to_contain_text("Why this matters")
        href = page.locator("#pipeline-detail > a").first.get_attribute("href")
        path = parse_qs(urlparse(href).query)["path"][0]
        sources.add(path)
        r = page.request.get(BASE + "/api/artifacts/read", params={"root_id": "casting_active", "path": path})
        assert r.status == 200, (path, r.status)
    page.locator('[data-node="decision"]').click()
    detail = page.locator("#pipeline-detail")
    expect(detail).to_contain_text("2.39947")
    expect(detail).to_contain_text("2.367706")
    expect(detail).to_contain_text("Defective · FP")
    expect(detail).to_contain_text("original prediction: normal")
    expect(page.locator('[data-node="defective"]')).to_contain_text("Saved prediction")
    page.locator('[data-node="normal"]').click()
    expect(detail).to_contain_text("alternative decision branch")
    page.locator('[data-node="bank"]').click()
    expect(detail).to_contain_text("does not enter this train branch")
    expect(detail.locator("img")).to_have_count(0)
    checks.append("All 19 stages and sources, saved FP/paired change, alternative branch, no test-to-fit leakage")

    page.locator('[data-node="descriptors"]').click()
    page.get_by_role("slider", name="Patch location", exact=True).press("End")
    expect(detail).to_contain_text("row 31, column 31")
    expect(detail).to_contain_text("actual slice, not a generated vector")
    expect(detail.locator(".sci-raster canvas").first).to_have_attribute("width", "32")
    checks.append("Actual descriptor values and synchronized spatial indexing on the chosen input photograph")
    page.locator('[data-node="map"]').click()
    expect(page.get_by_label("Stored map evidence")).to_contain_text("Original saved diagnostic panel")
    wait_loaded(page, '.pipeline-map img')
    page.locator(".pipeline-map").screenshot(path=str(OUT / "saved-map.png"))
    page.reload()
    expect(page.locator("#pipeline-detail h3")).to_have_text("Visualize distances")
    checks.append("Actual saved map panel and raw versus smoothed score, URL reload retains stage/image/condition")

    page.get_by_role("button", name="100%", exact=True).click()
    expect(page.get_by_label("Diagram zoom", exact=True)).to_have_text("100%")
    page.get_by_role("button", name="Zoom in diagram").click()
    expect(page.get_by_label("Diagram zoom", exact=True)).to_have_text("110%")
    page.get_by_role("button", name="Zoom out diagram").click()
    viewport = page.get_by_label("Scrollable pipeline diagram", exact=True)
    viewport.evaluate("el=>{el.scrollLeft=180;el.scrollTop=180}")
    bounds = viewport.bounding_box()
    page.mouse.move(bounds["x"]+20, bounds["y"]+20)
    start = viewport.evaluate("el=>({x:el.scrollLeft,y:el.scrollTop})")
    page.mouse.down()
    page.mouse.move(bounds["x"]+80, bounds["y"]+70, steps=5)
    page.mouse.up()
    end = viewport.evaluate("el=>({x:el.scrollLeft,y:el.scrollTop})")
    assert end["x"] < start["x"] and end["y"] < start["y"], (start, end)
    page.get_by_role("button", name="Fit diagram").click()
    page.locator(".pipeline-canvas").screenshot(path=str(OUT / "diagram.png"))
    checks.append("Functional zoom, fit, background drag and local scrolling")

    page.get_by_text("Choose an image from the actual dataset", exact=True).click()
    picker = page.locator(".pipeline-picker")
    expect(picker).to_contain_text("1300 matching registered images")
    first = picker.locator(".pipeline-thumbnails button").first.inner_text()
    picker.get_by_role("button", name="Next images", exact=True).click()
    expect(picker).to_contain_text("page 2 of")
    assert picker.locator(".pipeline-thumbnails button").first.inner_text() != first
    picker.get_by_role("button", name="Previous images", exact=True).click()
    expect(picker).to_contain_text("page 1 of")
    page.get_by_label("Find a dataset image", exact=True).fill("no_such_casting_source_000")
    expect(picker).to_contain_text("No registered images match")
    page.get_by_label("Find a dataset image", exact=True).fill("")
    page.get_by_label("Dataset split", exact=True).select_option("train")
    expect(picker).to_contain_text("350 matching registered images")
    picker.locator(".pipeline-thumbnails button").first.click()
    expect(page.locator(".pipeline-selection")).to_contain_text("train split")
    expect(page.get_by_label("Saved pipeline condition", exact=True)).to_be_disabled()
    expect(page.get_by_label("Saved pipeline condition", exact=True)).to_have_value("reference_1.00")
    expect(detail).not_to_contain_text("Saved outcome for this image")
    page.locator('[data-node="test"]').click()
    expect(detail).to_contain_text("does not enter this test branch")
    checks.append("All 1,300 primary images accessible by real pagination/search; empty state and training selection")

    page.get_by_text("Choose an image from the actual dataset", exact=True).click()
    page.get_by_label("Dataset split", exact=True).select_option("validation")
    expect(picker).to_contain_text("80 matching registered images")
    picker.locator(".pipeline-thumbnails button").first.click()
    expect(page.locator(".pipeline-selection")).to_contain_text("validation split")
    expect(detail).to_contain_text("This image’s saved validation score:")
    expect(detail).to_contain_text("No test outcome is assigned here")
    checks.append("Validation photograph links to its saved calibration score without assigning a test prediction")

    response = page.request.get(BASE+"/api/dataset/images?split=test&ground_truth_class=defective&page_size=18").json()
    generated_ids = {t['image_id'] for t in page.request.get(BASE+'/api/explorer/catalog').json()['traces']}
    missing = next(i['image_id'] for i in response['items'] if i['image_id'] not in generated_ids and not any(m['condition_id']=='gamma_0.70' for m in page.request.get(BASE+'/api/dataset/images/'+i['image_id']).json()['stored_anomaly_maps']))
    page.goto(FLOW+f"&image={missing}&condition=gamma_0.70&node=map")
    expect(page.locator("#pipeline-detail")).to_contain_text("No precomputed raw anomaly map")
    expect(page.locator(".pipeline-map img")).to_have_count(0)
    page.get_by_role("button", name="Show an actual saved map case", exact=True).click()
    expect(page.locator(".pipeline-selection")).to_contain_text("cast_ok_0_5728.jpeg")
    expect(page.locator(".pipeline-map img")).to_be_visible()
    for condition in ["reference_1.00", "gamma_0.70", "contrast_1.30", "brightness_0.60"]:
        page.get_by_label("Saved pipeline condition", exact=True).select_option(condition)
        expect(page.get_by_label("Saved pipeline condition", exact=True)).to_have_value(condition)
        page.locator('[data-node="resize"]').click()
        expect(page.locator(".sci-panel").first).to_contain_text(condition)
        wait_loaded(page, '.sci-image-comparison img')
    checks.append("Explicit missing-map state, saved-case recovery and condition changes without stale images/evidence")

    for width in [390, 768, 1440]:
        page.set_viewport_size({"width": width, "height": 900})
        page.goto(FLOW+"&node=descriptors")
        expect(page.get_by_role("heading", name="Construct the actual selected descriptor", exact=True)).to_be_visible()
        page.get_by_role("button", name="Fit diagram").click()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), width
        layouts.append({"width": width, "no_document_overflow": True})
        page.screenshot(path=str(OUT / f"pipeline-{width}.png"), full_page=True)
    page.get_by_role("button", name="Step-by-step notes", exact=True).click()
    expect(page.get_by_label("Pipeline stages", exact=True)).to_be_visible()
    page.get_by_role("button", name="Interactive pipeline", exact=True).click()
    expect(page.get_by_label("Interactive method diagram", exact=True)).to_be_visible()
    checks.append("390/768/1440 responsive views, local canvas overflow, notes/diagram compatibility")
    browser.close()

report = {"checks": checks, "layouts": layouts, "sources": sorted(sources), "errors": errors}
(OUT / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
assert not errors, errors
