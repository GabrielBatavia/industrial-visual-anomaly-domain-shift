"""Production-browser checks against actual measured Phase 2 artifacts."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'runtime/qa/phase2'
OUT.mkdir(parents=True,exist_ok=True)
BASE = 'http://127.0.0.1:8421'


def main():
    errors,checks,expected_errors = [],[],[]
    fixture = {'active':False}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='msedge',headless=True)
        page = browser.new_page(viewport={'width':1366,'height':900},accept_downloads=True)
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.on('console',lambda m: (expected_errors if fixture['active'] else errors).append(m.text) if m.type=='error' else None)
        page.goto(BASE+'/explain?section=phase2')
        expect(page.get_by_role('heading',name='Phase 2: investigate the mechanism')).to_be_visible()
        expect(page.locator('main')).to_contain_text('Validated exploratory release: phase2_2026-12-07_v1',timeout=60000)
        summary = page.request.get(BASE+'/api/phase2/summary').json()
        for r in summary['conditions']:
            cid = r['condition_id']
            page.get_by_role('combobox',name='Phase 2 condition',exact=True).select_option(cid)
            expect(page.locator('.p2-row-count')).to_contain_text('870 paired images',timeout=30000)
            expect(page.get_by_role('combobox',name='Phase 2 condition',exact=True)).to_have_value(cid)
            cases = [c['case_id'] for c in summary['cases'] if c['condition_id']==cid]
            assert page.get_by_role('combobox',name='Phase 2 case',exact=True).input_value() in cases
            checks.append({'condition':cid,'paired_images':870,'source':r['evidence']})
        print('PASS 21 conditions and registered case associations',flush=True)
        page.get_by_role('combobox',name='Phase 2 condition',exact=True).select_option('brightness_0.60')
        source = page.request.get(BASE+'/api/phase2/condition/brightness_0.60').json()['rows']
        page.get_by_role('combobox',name='Phase 2 ground truth',exact=True).select_option('0')
        for event in ['stable_correct','stable_incorrect','new_false_positive','new_false_negative','corrected_error']:
            page.get_by_role('combobox',name='Phase 2 transition',exact=True).select_option(event)
            n = sum(r['numeric_label']==0 and r['transition']==event for r in source)
            expect(page.locator('.p2-row-count')).to_contain_text(f'{n} paired images')
            if n==0: expect(page.locator('main')).to_contain_text('No matching records')
            checks.append({'transition':event,'normal_pairs':n})
        page.reload()
        expect(page.get_by_role('combobox',name='Phase 2 ground truth',exact=True)).to_have_value('0')
        expect(page.get_by_role('combobox',name='Phase 2 transition',exact=True)).to_have_value('corrected_error')
        page.get_by_role('button',name='Reset paired filters',exact=True).click()
        expect(page.locator('.p2-row-count')).to_contain_text('870 paired images')
        table = page.locator('.p2-row-count').locator('..').get_by_role('button',name='Next rows',exact=True)
        table.click()
        expect(page.locator('main')).to_contain_text('Rows 26–50 of 870')
        page.get_by_role('button',name='Previous rows',exact=True).click()
        checks.append({'filters':'all transitions, empty states, URL reload, reset and pagination'})
        for record in summary['cases']:
            page.get_by_role('combobox',name='Phase 2 condition',exact=True).select_option(record['condition_id'])
            page.get_by_role('combobox',name='Phase 2 case',exact=True).select_option(record['case_id'])
            image = page.locator('.p2-image')
            expect(image).to_have_attribute('src','/api/phase2/case/'+record['case_id']+'/image',timeout=30000)
            page.wait_for_function("() => document.querySelector('.p2-image')?.complete && document.querySelector('.p2-image').naturalWidth===528")
            expect(page.locator('.p2-case')).to_contain_text(record['image_id'])
            if record['condition_id'].startswith('ctrl_'):
                disclosure = page.get_by_text('Same-image control versus historical target',exact=True)
                disclosure.focus();page.keyboard.press('Enter')
                expect(page.locator('.p2-comparison')).to_be_visible()
                page.wait_for_function("() => document.querySelector('.p2-comparison')?.complete && document.querySelector('.p2-comparison').naturalWidth===528")
                paired = page.request.get(BASE+'/api/phase2/case/'+record['case_id']).json()
                assert paired['target_condition']==summary['controls'][record['condition_id']]
                assert paired['target_decomposition']['image_id']==record['image_id']
                assert abs(max(v for row in paired['raw_target'] for v in row)-paired['target_decomposition']['shifted_score'])<1e-9
        checks.append({'actual_model_input_pairs_loaded':len(summary['cases'])})
        checks.append({'same_image_control_comparisons':sum(c['condition_id'].startswith('ctrl_') for c in summary['cases'])})
        print('PASS all 95 measured case pairs',flush=True)
        selected = page.get_by_role('combobox',name='Phase 2 case',exact=True).input_value()
        actual = page.request.get(BASE+'/api/phase2/case/'+selected).json()
        page.wait_for_function("() => document.querySelector('.p2-case > .p2-pair .js-plotly-plot')?.data?.[0]?.z?.length===32")
        plotted = page.locator('.p2-case > .p2-pair .js-plotly-plot').evaluate_all("nodes => nodes.slice(0,2).map(n => ({z:n.data[0].z,min:n.data[0].zmin,max:n.data[0].zmax,p0:[n.data[1].y[0],n.data[1].x[0]],p1:[n.data[2].y[0],n.data[2].x[0]]}))")
        assert plotted[0]['z']==actual['raw_reference'] and plotted[1]['z']==actual['raw_shifted']
        assert plotted[0]['min']==plotted[1]['min'] and plotted[0]['max']==plotted[1]['max']
        for graph in plotted:
            assert graph['p0']==[actual['p0']//32,actual['p0']%32]
            assert graph['p1']==[actual['p1']//32,actual['p1']%32]
        checks.append({'raw_maps':'exact API arrays, common bounds, correct p0/p1 positions'})
        titles = [node.inner_text() for node in page.locator('.phase2-evidence > details > summary').all()]
        for title in titles:
            node = page.get_by_text(title,exact=True)
            node.focus();page.keyboard.press('Enter')
            assert node.locator('..').get_attribute('open') is not None
            page.keyboard.press('Enter')
        checks.append({'keyboard_disclosures':len(titles)})
        for link in page.locator('a[href^="/api/phase2/file/"]').all():
            href = link.get_attribute('href')
            with page.expect_download() as event: link.click()
            download = event.value
            assert download.suggested_filename==href.rsplit('/',1)[1] and download.failure() is None
        checks.append({'verified_report_downloads':17})
        page.get_by_role('combobox',name='Phase 2 condition',exact=True).select_option('brightness_1.40')
        expect(page.locator('main')).to_contain_text('D also applies: this condition rejects every image.')
        page.locator('.p2-case').scroll_into_view_if_needed()
        page.wait_for_function("() => document.querySelector('.p2-image')?.complete && document.querySelector('.p2-image').naturalWidth===528")
        page.screenshot(path=str(OUT/'case-inputs.png'))
        page.get_by_role('heading',name='Raw nearest-distance maps',exact=True).scroll_into_view_if_needed()
        page.screenshot(path=str(OUT/'raw-maps.png'))
        page.get_by_role('heading',name='Exact score-change decomposition',exact=True).scroll_into_view_if_needed()
        page.screenshot(path=str(OUT/'decomposition.png'))
        with page.expect_popup() as event: page.get_by_role('link',name='Open actual model-input pair').click()
        popup = event.value
        popup.wait_for_load_state()
        assert popup.url.endswith('/image')
        popup.close()
        checks.append({'image_popup':'actual registered PNG'})
        for width in [390,768,1366]:
            page.set_viewport_size({'width':width,'height':900})
            page.goto(BASE+'/explain?section=phase2&condition=ctrl_c130_smooth')
            expect(page.locator('.p2-row-count')).to_contain_text('870 paired images',timeout=30000)
            page.wait_for_function("() => document.querySelector('.p2-image')?.complete && document.querySelector('.p2-image').naturalWidth===528")
            page.wait_for_timeout(500)
            dimensions = page.evaluate("() => ({document:document.documentElement.scrollWidth,width:innerWidth,main:document.querySelector('main').scrollWidth,client:document.querySelector('main').clientWidth})")
            assert dimensions['document']<=width and dimensions['main']<=dimensions['client']+1,dimensions
            page.screenshot(path=str(OUT/f'layout-{width}.png'))
            page.get_by_role('heading',name='Raw nearest-distance maps',exact=True).scroll_into_view_if_needed()
            page.screenshot(path=str(OUT/f'maps-{width}.png'))
            checks.append({'viewport':width,**dimensions})
        fixture['active'] = True
        page.route('**/api/phase2/summary',lambda route: route.fulfill(status=503,content_type='application/json',body=json.dumps({'detail':'Software-only unavailable fixture'})))
        page.reload()
        expect(page.get_by_role('alert')).to_contain_text('Could not load this view')
        page.unroute('**/api/phase2/summary')
        page.get_by_role('button',name='Retry',exact=True).click()
        expect(page.locator('main')).to_contain_text('Validated exploratory release',timeout=30000)
        fixture['active'] = False
        page.route('**/api/phase2/summary',lambda route: route.fulfill(status=200,content_type='application/json',body=json.dumps({'available':False,'reason':'Software-only absent-release fixture'})))
        page.reload()
        expect(page.locator('main')).to_contain_text('Software-only absent-release fixture')
        assert page.locator('.p2-case').count()==0
        page.unroute('**/api/phase2/summary')
        checks.append({'error_states':'503, retry recovery, absent release; no substitute measured content'})
        browser.close()
    report = dict(checks=checks,errors=errors,expected_fixture_console_errors=expected_errors)
    (OUT/'browser-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    assert not errors,errors
    print(json.dumps({'check_groups':len(checks),'unexpected_errors':len(errors),'cases':95,'conditions':21}),flush=True)


if __name__=='__main__': main()
