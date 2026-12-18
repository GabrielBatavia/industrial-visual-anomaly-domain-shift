"""Read-only regression checks for learning paths and scientific display context."""

import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runtime" / "qa" / "comprehensive-audit"
OUT.mkdir(parents=True, exist_ok=True)
BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8421"


def contrast(foreground, background):
    def luminance(color):
        rgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
        return sum(a * b for a, b in zip(linear, (0.2126, 0.7152, 0.0722)))
    values = sorted((luminance(foreground), luminance(background)))
    return (values[1] + 0.05) / (values[0] + 0.05)


def run():
    errors = []
    report = {"guide_links": [], "viewports": [], "interactions": [], "contrast": []}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1366, "height": 900})
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)

        def visit(path):
            response = page.goto(BASE + path)
            assert response.status == 200, path
            page.wait_for_selector("main h1")
            expect(page.locator("main .loading")).to_have_count(0, timeout=30000)
            expect(page.locator("main")).not_to_contain_text("Could not load this view")

        visit("/")
        page.get_by_role("link", name="Buka panduan memahami penelitian").click()
        expect(page.locator(".study-step")).to_have_count(6)
        assert page.locator(".study-guide").get_attribute("lang") == "id"
        page.screenshot(path=str(OUT / "study-desktop.png"))
        guide_links = page.locator(".study-guide a").evaluate_all("els => [...new Set(els.map(el => el.getAttribute('href')))]")
        for index, href in enumerate(guide_links):
            visit("/study")
            link = page.locator(f'.study-guide a[href="{href}"]').first
            link.click()
            if href.startswith("#"):
                expect(page.locator(href)).to_be_in_viewport()
            else:
                page.wait_for_selector("main h1")
                expect(page.locator("main .loading")).to_have_count(0, timeout=30000)
                expect(page.locator("main")).not_to_contain_text("Could not load this view")
                parsed = urlparse(href)
                query = parse_qs(parsed.query)
                if parsed.path == "/archives":
                    preview = page.locator(".source")
                    expect(preview).to_be_visible()
                    assert len(preview.inner_text()) > 20, href
                if parsed.path == "/theory" and "level" in query:
                    expect(page.get_by_label("Explanation level")).to_have_value(query["level"][0])
                    assert page.locator("main details").count() > 0
                if parsed.path == "/results":
                    expect(page.get_by_role("button", name=query.get("tab", ["exp003"])[0].upper(), exact=True)).to_have_attribute("aria-pressed", "true")
                    if "condition" in query:
                        expect(page.get_by_role("combobox", name="Condition", exact=True)).to_have_value(query["condition"][0])
                if parsed.path == "/review":
                    expect(page.get_by_role("button", name=query["tab"][0], exact=True)).to_have_attribute("aria-pressed", "true")
            report["guide_links"].append(href)
            if index % 10 == 0:
                print(f"PASS guide links {index + 1}/{len(guide_links)}", flush=True)

        visit("/study")
        for index in range(6):
            summary = page.locator(".study-question summary").nth(index)
            summary.focus()
            page.keyboard.press("Enter")
            assert summary.locator("..").get_attribute("open") is not None
            page.keyboard.press("Enter")
            assert summary.locator("..").get_attribute("open") is None
        report["interactions"].append("All six hints open/close with keyboard; every unique guide link clicked")

        visit("/results?tab=exp001")
        expect(page.locator(".baseline-context")).to_contain_text("10 dari 89")
        expect(page.locator(".baseline-context")).to_contain_text("6.22% sampai 19.46%")
        expect(page.locator(".baseline-context")).to_contain_text("physical capture dependence unresolved")
        page.screenshot(path=str(OUT / "baseline-context.png"))
        page.get_by_role("button", name="EXP003", exact=True).click()
        page.get_by_role("combobox", name="Condition", exact=True).select_option("contrast_1.30")
        page.reload()
        expect(page.get_by_role("combobox", name="Condition", exact=True)).to_have_value("contrast_1.30")
        page.go_back()
        expect(page.get_by_role("combobox", name="Condition", exact=True)).to_have_value("brightness_0.60")
        page.go_back()
        expect(page.get_by_role("button", name="EXP001", exact=True)).to_have_attribute("aria-pressed", "true")
        page.go_forward()
        expect(page.get_by_role("button", name="EXP003", exact=True)).to_have_attribute("aria-pressed", "true")
        report["interactions"].append("Result tab and condition survive reload and Back/Forward")

        visit("/results?tab=not-an-experiment&condition=not-a-condition")
        expect(page.get_by_role("button", name="EXP003", exact=True)).to_have_attribute("aria-pressed", "true")
        expect(page.get_by_role("combobox", name="Condition", exact=True)).to_have_value("brightness_0.60")
        visit("/review?record=F01")
        expect(page.locator("main details")).to_have_count(1)
        expect(page.locator("main details")).to_contain_text("F01")
        visit("/review?tab=questions")
        expect(page.locator("main details")).to_have_count(25)
        page.get_by_label("Search review").fill("__absent_audit__")
        expect(page.locator("main")).to_contain_text("No matching review records")
        page.get_by_role("button", name="Reset review filters").click()
        expect(page.locator("main details")).to_have_count(25)
        page.get_by_role("button", name="insights", exact=True).click()
        page.reload()
        expect(page.locator("main details")).to_have_count(8)
        page.go_back()
        expect(page.get_by_role("button", name="questions", exact=True)).to_have_attribute("aria-pressed", "true")
        visit("/theory?q=__absent_audit__")
        expect(page.locator("main")).to_contain_text("No matching theory records")
        page.get_by_role("button", name="Reset theory search").click()
        expect(page.locator("main details")).to_have_count(29)
        report["interactions"].append("Invalid URL fallbacks, legacy record links, review refresh/Back, empty/reset states")

        visit("/journey")
        page.locator(".journey-stage summary").first.click()
        expect(page.locator("main")).to_contain_text("Methods Investigated", ignore_case=True)
        sources = page.locator(".source-links a").evaluate_all("els => [...new Set(els.map(el => el.getAttribute('href')))]")
        report["journey_sources"] = []
        for href in sources:
            query = parse_qs(urlparse(href).query)
            response = page.request.get(BASE + "/api/artifacts/read", params={"root_id": query["root"][0], "path": query["path"][0]})
            assert response.status == 200, (href, response.status)
            report["journey_sources"].append(href)
        for index in [0, 1, 3, 6]:
            visit("/journey")
            stage = page.locator(".journey-stage").nth(index)
            stage.locator("summary").click()
            stage.locator(".source-links a").first.click()
            expect(page.locator(".source")).to_be_visible()
        report["interactions"].append("All mapped journey sources returned 200; A/B/D/E source links clicked in UI")

        for width in [320, 390, 768, 1024, 1366, 1920]:
            page.set_viewport_size({"width": width, "height": 900})
            for route in ["/study", "/review", "/journey", "/results?tab=exp001"]:
                visit(route)
                dimensions = page.evaluate("({document:document.documentElement.scrollWidth,viewport:innerWidth,main:document.querySelector('main').scrollWidth,client:document.querySelector('main').clientWidth})")
                assert dimensions["document"] <= width, (route, dimensions)
                assert dimensions["main"] <= dimensions["client"] + 1, (route, dimensions)
                report["viewports"].append({"width": width, "route": route, **dimensions})
                if width == 390 and route in {"/study", "/review"}:
                    page.screenshot(path=str(OUT / ("mobile-" + route.strip("/") + ".png")))
        page.set_viewport_size({"width": 1366, "height": 900})
        visit("/")
        page.screenshot(path=str(OUT / "overview-after.png"))

        for fg, bg in [("#37352f", "#ffffff"), ("#37352f", "#f7f7f5"), ("#66645f", "#ffffff"), ("#276b92", "#ffffff"), ("#337ea9", "#ffffff")]:
            ratio = contrast(fg, bg)
            assert ratio >= (3 if fg == "#337ea9" else 4.5)
            report["contrast"].append({"foreground": fg, "background": bg, "ratio": round(ratio, 3)})

        errors_before_fixture = len(errors)
        page.route("**/api/theory", lambda route: route.fulfill(status=503, content_type="application/json", body=json.dumps({"detail": "Non-scientific availability fixture"})))
        visit_response = page.goto(BASE + "/theory")
        assert visit_response.status == 200
        expect(page.locator("main [role=alert]")).to_contain_text("Could not load this view")
        page.unroute("**/api/theory")
        page.get_by_role("button", name="Retry", exact=True).click()
        expect(page.locator("main details")).to_have_count(29)
        expected_errors = errors[errors_before_fixture:]
        assert all("503" in message for message in expected_errors), expected_errors
        report["expected_fixture_console_errors"] = expected_errors
        report["browser_errors"] = errors[:errors_before_fixture]
        assert not report["browser_errors"], report["browser_errors"]
        report["interactions"].append("Simulated theory API 503 displayed error; Retry recovered actual content")
        browser.close()
    report["status"] = "passed"
    (OUT / "learning-browser-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"status": report["status"], "guide_links": len(report["guide_links"]), "journey_sources": len(report["journey_sources"]), "viewport_cases": len(report["viewports"]), "interactions": report["interactions"], "browser_errors": report["browser_errors"]}, indent=2))


if __name__ == "__main__":
    run()
