import json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
OUT=Path(__file__).resolve().parent/'logs'
with sync_playwright() as p:
    browser=p.chromium.launch(channel='msedge',headless=True);page=browser.new_page();errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    checks=[]
    for width in [1440,900,390]:
        page.set_viewport_size({'width':width,'height':1000});page.goto('http://127.0.0.1:8421/reanalysis')
        expect(page.locator('.reanalysis-count')).to_contain_text('870 of 870',timeout=90000)
        expect(page.locator('.xtitle').filter(has_text='Anomaly score')).to_have_count(1,timeout=30000)
        expect(page.locator('.ytitle').filter(has_text='Image count')).to_have_count(1)
        expect(page.locator('.xtitle').filter(has_text='Hypothetical threshold')).to_have_count(1)
        assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
        page.screenshot(path=str(OUT/f'lab-reanalysis-{width}.png'))
        checks.append(dict(width=width,axes_labels_present=True,no_global_overflow=True))
    browser.close();assert not errors,errors
    (OUT/'visual-verification.json').write_text(json.dumps(dict(status='passed',checks=checks,page_errors=errors),indent=2))
    print('PASS final axis labels and3 responsive widths')
