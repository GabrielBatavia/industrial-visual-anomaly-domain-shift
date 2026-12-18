"""Focused responsive and map-interaction checks for measured control comparisons."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

OUT = Path(__file__).resolve().parents[1]/'runtime/qa/phase2'
checks,errors = [],[]
with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge',headless=True)
    page = browser.new_page(viewport={'width':1366,'height':900})
    page.on('pageerror',lambda e:errors.append(str(e)))
    for width in [390,768,1366]:
        page.set_viewport_size({'width':width,'height':900})
        page.goto('http://127.0.0.1:8421/explain?section=phase2&condition=ctrl_c130_smooth')
        disclosure = page.get_by_text('Same-image control versus historical target',exact=True)
        disclosure.focus();page.keyboard.press('Enter')
        expect(page.locator('.p2-comparison')).to_be_visible()
        page.wait_for_function("() => document.querySelector('.p2-comparison')?.complete && document.querySelector('.p2-comparison').naturalWidth===528")
        page.wait_for_timeout(400)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        disclosure.scroll_into_view_if_needed()
        page.screenshot(path=str(OUT/f'comparison-{width}.png'))
        checks.append({'comparison_width':width,'no_document_overflow':True,'actual_png_width':528})
    graph = page.locator('.p2-case > .p2-pair .js-plotly-plot').first
    graph.scroll_into_view_if_needed()
    before = graph.evaluate('n => n.layout.xaxis.range')
    graph.hover()
    graph.get_by_role('button',name='Zoom in',exact=True).click()
    after = graph.evaluate('n => n.layout.xaxis.range')
    assert before!=after,(before,after)
    graph.get_by_role('button',name='Reset axes',exact=True).click()
    restored = graph.evaluate('n => n.layout.xaxis.range')
    assert all(abs(a-b)<1e-9 for a,b in zip(before,restored))
    checks.append({'raw_map_zoom_and_reset':True,'original_range':before,'zoom_range':after,'restored':restored})
    browser.close()
report = dict(checks=checks,errors=errors)
(OUT/'comparison-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
assert not errors,errors
print(json.dumps(report))
