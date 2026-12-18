"""Read-only layout and readable-chart checks after the final scientific UI build."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runtime/qa/scientific-explorer"
OUT.mkdir(parents=True, exist_ok=True)
checks, errors = [], []
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    for width in [390, 768, 1440]:
        page.set_viewport_size({"width": width, "height": 900})
        for node in ["dataset", "backbone", "descriptors", "bank", "distance", "score", "map", "threshold", "decision", "methodology"]:
            path = "/methodology?methodstage=meth_03_feature_construction" if node == "methodology" else f"/explain?section=flow&flow=patchcore&view=diagram&node={node}"
            page.goto("http://127.0.0.1:8421" + path)
            expect(page.get_by_label("Scientific stage inspector", exact=True)).to_be_visible()
            page.locator(".sci-panel canvas, .sci-panel table, .sci-panel img, .sci-panel svg").first.wait_for(state="visible")
            dimensions = page.locator("main").evaluate("el=>({scroll:el.scrollWidth,client:el.clientWidth,document:document.documentElement.scrollWidth,window:innerWidth})")
            assert dimensions["scroll"] <= dimensions["client"] + 1, (width, node, dimensions)
            assert dimensions["document"] <= dimensions["window"] + 1, (width, node, dimensions)
            if node == "decision":
                axis = page.locator(".sci-axis")
                axis.scroll_into_view_if_needed()
                if width == 390:
                    assert axis.bounding_box()["width"] >= 650
                    container = axis.locator("..").evaluate("el=>({scroll:el.scrollWidth,client:el.clientWidth})")
                    assert container["scroll"] > container["client"]
                    axis.locator("..").evaluate("el=>el.scrollLeft=el.scrollWidth")
                page.screenshot(path=str(OUT / f"readable-chart-{width}.png"))
            checks.append({"width": width, "node": node, **dimensions})
    browser.close()
report = {"checks": checks, "browser_errors": errors}
(OUT / "layout-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
assert not errors, errors
