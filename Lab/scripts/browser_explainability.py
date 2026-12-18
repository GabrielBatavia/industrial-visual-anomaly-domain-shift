"""Read-only Edge checks for the English explainability layer; no science is run."""
import json
from pathlib import Path
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'runtime/qa/explainability'
OUT.mkdir(parents=True,exist_ok=True)
BASE='http://127.0.0.1:8421'
checks=[]
errors=[]
layout=[]
sources=set()

with sync_playwright() as p:
    browser=p.chromium.launch(channel='msedge',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':900})
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.on('response',lambda response:errors.append(f'HTTP {response.status}: {response.url}') if response.status>=500 else None)
    page.goto(BASE+'/explain')
    expect(page.get_by_role('heading',name='Explain the research',exact=True)).to_be_visible()
    for flow in ['patchcore','protocol','stress','research']:
        page.get_by_label('Method flow',exact=True).select_option(flow)
        buttons=page.locator('.ex-flow button')
        for i in range(buttons.count()):
            buttons.nth(i).click()
            expect(page.locator('#ex-step-detail')).to_contain_text('Why this matters')
            href=page.locator('#ex-step-detail > a').first.get_attribute('href')
            source=parse_qs(urlparse(href).query)
            path=source['path'][0]
            sources.add(path)
            response=page.request.get(BASE+'/api/artifacts/read',params={'root_id':'casting_active','path':path})
            assert response.status==200,(path,response.text()[:200])
    page.goto(BASE+'/explain?section=flow&flow=patchcore&step=2')
    page.get_by_role('slider',name='Patch location',exact=True).press('End')
    expect(page.locator('.sci-trace-controls')).to_contain_text('row 31, column 31')
    page.screenshot(path=str(OUT/'method-flow.png'),full_page=True)
    checks.append('Four flows, every stage and source, spatial indexing through 1023')
    page.goto(BASE+'/explain?section=transform')
    page.wait_for_selector('.ex-preview-pair img')
    expect(page.locator('main')).to_contain_text('brightness_0.60')
    for family in ['brightness','gamma','contrast']:
        page.get_by_label('Transformation family').select_option(family)
        page.wait_for_selector('.ex-preview-pair img')
        expect(page.locator('main')).to_contain_text('reference_1.00')
        page.get_by_role('slider',name='Transformation parameter',exact=True).press('End')
        expect(page.locator('.ex-summary')).to_be_visible()
        expect(page.locator('main')).to_contain_text('No saved condition matches this setting')
        page.wait_for_selector('.js-plotly-plot')
    page.get_by_role('button',name='Reset to identity').click()
    expect(page.locator('main')).to_contain_text('reference_1.00')
    page.get_by_label('Find a test image',exact=True).fill('cast_ok_0_8113')
    page.get_by_label('Source image').select_option('casting_512x512_ok_front_cast_ok_0_8113')
    page.wait_for_selector('.ex-preview-pair img')
    expect(page.locator('main a').filter(has_text='Read registered image metadata')).to_have_attribute('href',__import__('re').compile('.*8113.*'))
    page.screenshot(path=str(OUT/'transformation.png'),full_page=True)
    page.locator('.ex-preview-pair').scroll_into_view_if_needed()
    page.screenshot(path=str(OUT/'transformation-evidence.png'))
    checks.append('Brightness/gamma/contrast controls, identity reset, measured versus unmeasured distinction')
    page.goto(BASE+'/explain?section=results&condition=brightness_0.60')
    expect(page.locator('.ex-summary')).to_contain_text('43.82%')
    page.wait_for_selector('.ex-chart-pair .js-plotly-plot')
    score_ranges=page.locator('.ex-chart-pair .js-plotly-plot').evaluate_all('(plots)=>plots.map(p=>p.layout.xaxis.range)')
    page.get_by_text('Explore how the decision threshold changes counts',exact=True).click()
    for _ in range(4):
        page.get_by_label('Use exploratory threshold (saved scores only)').check()
        expect(page.get_by_role('slider',name='Exploratory threshold',exact=True)).to_have_value('2.367706')
        page.get_by_label('Use exploratory threshold (saved scores only)').uncheck()
        page.get_by_text('Explore how the decision threshold changes counts',exact=True).click()
    page.get_by_label('Use exploratory threshold (saved scores only)').check()
    expect(page.get_by_role('slider',name='Exploratory threshold',exact=True)).to_have_value('2.367706')
    page.get_by_role('slider',name='Exploratory threshold',exact=True).press('Home')
    expect(page.locator('.ex-summary')).to_contain_text('100.00%')
    expect(page.locator('.ex-summary')).to_contain_text('99.62%')
    page.get_by_label('Threshold score',exact=True).fill('100')
    expect(page.locator('main')).to_contain_text('All-negative collapse')
    assert page.locator('.ex-chart-pair .js-plotly-plot').evaluate_all('(plots)=>plots.map(p=>p.layout.xaxis.range)')==score_ranges
    page.get_by_role('button',name='Restore recorded decisions',exact=True).click()
    expect(page.locator('.ex-summary')).to_contain_text('43.82%')
    page.get_by_role('button',name='TN → FP: 29',exact=True).click()
    expect(page.get_by_role('status')).to_contain_text('29 image IDs')
    link=page.locator('main a[href^="/inspector"]').first
    link.click()
    expect(page.get_by_role('heading',name='Image inspector',exact=True)).to_be_visible()
    page.go_back()
    expect(page.locator('.ex-summary')).to_contain_text('43.82%')
    page.reload()
    expect(page.get_by_role('status')).to_contain_text('29 image IDs')
    page.get_by_label('Saved condition').select_option('brightness_1.40')
    expect(page.locator('main')).to_contain_text('All-positive collapse')
    expect(page.locator('main')).to_contain_text('Ranking also deteriorates')
    page.get_by_label('Transition class').select_option('defective')
    page.get_by_role('button',name='TP → FN: 0',exact=True).click()
    expect(page.locator('main')).to_contain_text('No image IDs follow this transition')
    page.get_by_text('Vulnerable normal images: choose the condition scope',exact=True).click()
    expect(page.locator('main')).to_contain_text('83 of 89')
    page.get_by_label('Vulnerability scope',exact=True).select_option('all')
    expect(page.locator('main')).to_contain_text('89 of 89')
    page.screenshot(path=str(OUT/'result-explainer.png'),full_page=True)
    page.locator('.ex-summary').scroll_into_view_if_needed()
    page.screenshot(path=str(OUT/'result-evidence.png'))
    checks.append('Saved FPR/threshold scenario, AUROC independence, crossing IDs, inspector drill-down/back, collapse and vulnerability')
    page.goto(BASE+'/explain?section=compare')
    for name in ['Representation','Memory and coreset','Distance and image score','Decision and localization']:
        page.get_by_role('button',name=name,exact=True).click()
        expect(page.locator('.ex-compare')).to_contain_text('Official implementation')
        for href in page.locator('.ex-compare a').evaluate_all('(links)=>links.map(a=>a.getAttribute("href"))'):
            path=parse_qs(urlparse(href).query)['path'][0]
            sources.add(path)
            response=page.request.get(BASE+'/api/artifacts/read',params={'root_id':'casting_active','path':path})
            assert response.status==200,(path,response.status)
    page.get_by_role('button',name='Supervised binary classifier',exact=True).click()
    expect(page.locator('.ex-paradigm')).to_contain_text('Conceptual alternative, not an experiment run here')
    page.get_by_label('Comparison research question').select_option('association')
    expect(page.locator('main')).to_contain_text('Pooled and within-class relationships can differ')
    page.screenshot(path=str(OUT/'comparison.png'),full_page=True)
    checks.append('All comparison facets, fitting paradigm and baseline/association/robustness questions')
    for width,height in [(390,844),(768,1024),(1280,720),(1920,1080)]:
        page.set_viewport_size({'width':width,'height':height})
        for section in ['flow','transform','results','compare']:
            page.goto(BASE+'/explain?section='+section)
            if section=='transform':page.wait_for_selector('.ex-preview-pair img')
            elif section=='results':page.wait_for_selector('.ex-summary')
            else:page.wait_for_selector('.ex-evidence:visible')
            if section in ['transform','results']:page.wait_for_selector('.js-plotly-plot')
            page.wait_for_timeout(450)
            sizes=page.locator('main').evaluate('(e)=>({scroll:e.scrollWidth,client:e.clientWidth,document:document.documentElement.scrollWidth,window:innerWidth})')
            assert sizes['scroll']<=sizes['client']+2 and sizes['document']<=sizes['window']+2,(width,section,sizes)
            layout.append({'width':width,'section':section,**sizes})
            if width==390:page.screenshot(path=str(OUT/f'mobile-{section}.png'),full_page=True)
    checks.append('16 route/viewport combinations without page/main horizontal overflow')
    page.goto(BASE+'/explain?section=flow&flow=protocol')
    page.locator('.ex-flow button').nth(1).focus()
    page.keyboard.press('Enter')
    expect(page.locator('#ex-step-detail h3')).to_have_text('Fit only on training normals')
    checks.append('Native keyboard stage activation')
    for tab,target in [('exp001','flow=protocol'),('exp002','section=compare'),('exp003','condition=brightness_0.60')]:
        page.goto(BASE+'/results?tab='+tab)
        link=page.locator('main > p a[href^="/explain"]')
        expect(link).to_have_attribute('href',__import__('re').compile('.*'+target+'.*'))
    checks.append('Context-specific explanation links for EXP001, EXP002 and EXP003')
    browser.close()

report={'passed':checks,'source_paths':sorted(sources),'responsive_cases':layout,'browser_errors':errors,'read_only':True}
(OUT/'browser-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
assert not errors,errors
