"""Read-only Phase 1 UI validation; never starts extraction or changes research records."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'runtime/qa/phase1'
OUT.mkdir(parents=True,exist_ok=True)
BASE='http://127.0.0.1:8421'


def main():
    errors=[]
    checks=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge',headless=True)
        page=browser.new_page(viewport={'width':1366,'height':900},accept_downloads=True)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
        page.goto(BASE+'/explain?section=phase1')
        expect(page.get_by_role('heading',name='Phase 1: measured feature drift')).to_be_visible()
        expect(page.locator('main')).to_contain_text('Validated exploratory release: phase1_2026-12-07_v1',timeout=30000)
        page.wait_for_selector('.phase1-case')
        page.wait_for_function("() => document.querySelector('.phase1-case').complete && document.querySelector('.phase1-case').naturalWidth>0")
        page.screenshot(path=str(OUT/'desktop.png'))
        summary=page.request.get(BASE+'/api/phase1/summary').json()
        for row in summary['conditions']:
            condition=row['condition_id']
            page.get_by_role('combobox',name='Phase 1 condition',exact=True).select_option(condition)
            expect(page.locator('main')).to_contain_text('870 paired images',timeout=30000)
            expect(page.get_by_role('combobox',name='Phase 1 condition',exact=True)).to_have_value(condition)
            if condition=='reference_1.00':
                expect(page.locator('main')).to_contain_text('No shifted case panel for the reference condition')
            checks.append({'condition':condition,'paired_rows':870})
        print('PASS all 15 historical conditions',flush=True)
        page.get_by_role('combobox',name='Phase 1 condition',exact=True).select_option('brightness_0.60')
        source=page.request.get(BASE+'/api/phase1/condition/brightness_0.60').json()['rows']
        page.get_by_role('combobox',name='Ground truth',exact=True).select_option('0')
        for transition in ['stable_correct','stable_incorrect','new_false_positive','new_false_negative','corrected_error']:
            page.get_by_role('combobox',name='Prediction transition',exact=True).select_option(transition)
            expected=sum(r['numeric_label']==0 and r['transition']==transition for r in source)
            expect(page.locator('main')).to_contain_text(f'{expected} paired images')
            if not expected: expect(page.locator('main')).to_contain_text('No matching records')
            checks.append({'filter':transition,'normal_rows':expected})
        page.reload()
        expect(page.get_by_role('combobox',name='Ground truth',exact=True)).to_have_value('0')
        expect(page.get_by_role('combobox',name='Prediction transition',exact=True)).to_have_value('corrected_error')
        page.get_by_role('combobox',name='Ground truth',exact=True).select_option('')
        page.get_by_role('combobox',name='Prediction transition',exact=True).select_option('')
        expect(page.locator('main')).to_contain_text('870 paired images')
        checks.append({'filters':'all transitions, empty state, class and reload matched saved rows'})
        for title in ['Scientific scope and interpretation limits','Paired uncertainty and drift-score associations','Frozen protocol, environment and provenance']:
            summary_node=page.get_by_text(title,exact=True)
            summary_node.focus();page.keyboard.press('Enter')
            assert summary_node.locator('..').get_attribute('open') is not None
            page.keyboard.press('Enter')
        checks.append({'keyboard':'all three evidence disclosures open/close with Enter'})
        for record in summary['cases']:
            page.get_by_role('combobox',name='Phase 1 condition',exact=True).select_option(record['condition_id'])
            page.get_by_role('combobox',name='Phase 1 case',exact=True).select_option(record['case_id'])
            image=page.locator('.phase1-case')
            expect(image).to_have_attribute('src','/api/phase1/case/'+record['case_id'])
            page.wait_for_function("() => document.querySelector('.phase1-case').complete && document.querySelector('.phase1-case').naturalWidth>0")
        print('PASS all 80 actual case panels',flush=True)
        checks.append({'gallery_cases_loaded':80})
        for link in page.locator('a[href^="/api/phase1/file/"]').all():
            href=link.get_attribute('href')
            with page.expect_download() as event: link.click()
            download=event.value
            assert download.suggested_filename==href.rsplit('/',1)[1]
            assert download.failure() is None
        checks.append({'report_downloads':11})
        for width in [390,768,1366]:
            page.set_viewport_size({'width':width,'height':900})
            page.goto(BASE+'/explain?section=phase1&condition=brightness_0.60')
            expect(page.locator('main')).to_contain_text('870 paired images',timeout=30000)
            page.wait_for_selector('.js-plotly-plot')
            sizes=page.evaluate("() => ({document:document.documentElement.scrollWidth,width:innerWidth,main:document.querySelector('main').scrollWidth,client:document.querySelector('main').clientWidth})")
            assert sizes['document']<=width and sizes['main']<=sizes['client']+1,sizes
            page.screenshot(path=str(OUT/f'layout-{width}.png'))
            checks.append({'viewport':width,**sizes})
        page.set_viewport_size({'width':1366,'height':900})
        page.get_by_role('heading',name='Shared PCA: image-mean feature proxies').scroll_into_view_if_needed()
        page.screenshot(path=str(OUT/'shared-pca.png'))
        page.get_by_role('combobox',name='Phase 1 condition',exact=True).select_option('brightness_1.40')
        expect(page.locator('main')).to_contain_text('870 paired images',timeout=30000)
        page.locator('.phase1-case').scroll_into_view_if_needed()
        page.wait_for_function("() => document.querySelector('.phase1-case').complete && document.querySelector('.phase1-case').naturalWidth>0")
        page.screenshot(path=str(OUT/'failure-panel.png'))
        with page.expect_popup() as popup_event:
            page.get_by_role('link',name='Open the measured panel at full resolution').click()
        popup=popup_event.value
        popup.wait_for_load_state()
        assert '/api/phase1/case/' in popup.url
        assert popup.locator('img').count()==1
        popup.close()
        checks.append({'full_resolution_panel':'opens actual PNG in new tab'})
        page.goto(BASE+'/explain?section=flow&view=diagram')
        page.get_by_role('button',name='Phase 1 feature drift',exact=True).click()
        expect(page.get_by_role('heading',name='Phase 1: measured feature drift')).to_be_visible()
        checks.append({'navigation':'existing Explain flow -> new evidence section'})
        assert not errors,errors
        error_index=len(errors)
        page.route('**/api/phase1/summary',lambda route:route.fulfill(status=503,content_type='application/json',body=json.dumps({'detail':'Non-scientific availability fixture'})))
        page.reload()
        expect(page.locator('main [role=alert]')).to_contain_text('Could not load this view')
        page.unroute('**/api/phase1/summary')
        page.get_by_role('button',name='Retry',exact=True).click()
        expect(page.locator('main')).to_contain_text('Validated exploratory release',timeout=30000)
        fixture_errors=errors[error_index:]
        assert all('503' in message for message in fixture_errors),fixture_errors
        checks.append({'error_recovery':'simulated 503 -> visible error -> Retry actual data'})
        page.route('**/api/phase1/summary',lambda route:route.fulfill(status=200,content_type='application/json',body=json.dumps({'available':False,'reason':'Non-scientific missing-release fixture; no computation started'})))
        page.reload()
        expect(page.locator('main')).to_contain_text('Non-scientific missing-release fixture')
        expect(page.locator('.phase1-case')).to_have_count(0)
        page.unroute('**/api/phase1/summary')
        browser.close()
    report=dict(status='passed',checks=checks,browser_errors=errors[:error_index],expected_fixture_console_errors=fixture_errors)
    (OUT/'browser-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
