"""Exercise the built local evidence viewer without running research computations."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
HERE=Path(__file__).resolve().parent;OUT=HERE/'logs';BASE='http://127.0.0.1:8421'

def main():
    checks=[];errors=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge',headless=True);page=browser.new_page(viewport={'width':1440,'height':1000})
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(BASE+'/reanalysis')
        expect(page.get_by_role('heading',name='Final Research Reanalysis',exact=True)).to_be_visible(timeout=90000)
        expect(page.get_by_text('Verified release:',exact=False)).to_be_visible(timeout=90000)
        data=page.request.get(BASE+'/api/reanalysis/summary').json()
        assert data['threshold']==2.3677060484886168
        expect(page.locator('.reanalysis-count')).to_contain_text('870 of 870',timeout=30000)
        slider=page.get_by_role('slider',name='Hypothetical reanalysis threshold');original=slider.input_value()
        slider.fill('0');expect(slider).to_have_value('0')
        expect(page.get_by_text('No setting is saved or recommended.',exact=False)).to_be_visible()
        page.get_by_role('button',name='Return to original tau').click();expect(slider).to_have_value(original)
        slider.focus();page.keyboard.press('ArrowRight');assert slider.input_value()!=original
        page.get_by_role('button',name='Return to original tau').click()
        checks.append('Slider updates hypothetical results, keyboard works, original tau reset')
        page.get_by_role('combobox',name='Reanalysis ground truth').select_option('0')
        page.get_by_role('combobox',name='Reanalysis transition').select_option('new_false_positive')
        expect(page.locator('.reanalysis-count')).to_contain_text('29 of 870')
        page.get_by_role('combobox',name='Reanalysis ground truth').select_option('1')
        expect(page.locator('.reanalysis-count')).to_contain_text('0 of 870')
        page.get_by_role('button',name='Reset paired filters').click()
        checks.append('Actual paired normal29 newFP; empty state and reset')
        for condition in data['conditions']:
            if condition=='reference_1.00':continue
            page.get_by_role('combobox',name='Reanalysis condition').select_option(condition)
            expect(page.locator('.reanalysis-count')).to_contain_text('870 of 870',timeout=30000)
            response=page.request.get(BASE+'/api/reanalysis/pairs/'+condition)
            assert response.status==200 and len(response.json()['rows'])==870
        checks.append('All20 shifted/control conditions retain870 paired IDs')
        page.get_by_role('combobox',name='Reanalysis condition').select_option('brightness_0.60')
        for report in ['THRESHOLD_CALIBRATION_AUDIT.md','FINAL_RESEARCH_CLAIM_MATRIX.md','ANALYSIS_PROTOCOL.md']:
            assert page.request.get(BASE+'/api/reanalysis/artifact/'+report).status==200
        for route in ['/','/study','/dataset','/explain','/results','/review','/journey','/methodology','/literature','/experiments','/inspector','/pages','/live','/sessions','/logs','/resources','/decisions','/presentations','/meetings','/archives','/settings']:
            assert page.request.get(BASE+route).status==200
        checks.append('Reports and21 existing SPA routes remain reachable')
        for width in [1440,900,390]:
            page.set_viewport_size({'width':width,'height':1000});page.reload()
            expect(page.locator('.reanalysis-count')).to_contain_text('870 of 870',timeout=30000)
            page.wait_for_selector('.js-plotly-plot .main-svg',timeout=30000)
            overflow=page.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
            assert not overflow,f'Global overflow at{width}'
            page.screenshot(path=str(OUT/f'lab-reanalysis-{width}.png'))
            checks.append(f'Rendered charts and no global overflow at{width}px')
        assert not errors,errors
        browser.close()
    (OUT/'browser-verification.json').write_text(json.dumps(dict(status='passed',checks=checks,page_errors=errors),indent=2),encoding='utf-8')
    print('PASS',len(checks),'browser groups',flush=True)
if __name__=='__main__':main()
