"""Exercise public pages, media, figure lightbox, natural single-page flow, redirects, and resume links."""
import json
import os
from pathlib import Path
import sys
from playwright.sync_api import expect, sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:5178'
OUT = Path(__file__).resolve().parents[1] / 'artifacts'
OUT.mkdir(exist_ok=True)
errors = []
routes = ['/', '/projects/embodied/', '/teaching', '/talks']
expected_home_sections = ['about', 'news', 'research', 'experience', 'education', 'publications', 'projects']
legacy_redirects = [
    ('/about', '/'),
    ('/researches', '/#research'),
    ('/publications', '/#publications'),
    ('/projects', '/#projects'),
]
hash_redirects = [
    ('/researches/#uiuc', '/#uiuc'),
    ('/publications/#trace', '/#trace'),
    ('/projects/#embodied-ai', '/#embodied-ai'),
]


def assert_link_chips_fit(page) -> None:
    overflow = page.locator('.chip, .button').evaluate_all('''links => links.flatMap(link => {
        const box = link.getBoundingClientRect();
        const range = document.createRange();
        range.selectNodeContents(link);
        const outside = [...range.getClientRects()].some(text =>
            text.top < box.top - 1 || text.bottom > box.bottom + 1 ||
            text.left < box.left - 1 || text.right > box.right + 1);
        return outside ? [link.textContent] : [];
    })''')
    assert not overflow, {'url': page.url, 'viewport': page.viewport_size, 'overflowing_links': overflow}


def assert_no_internal_scrollboxes(page) -> None:
    scrollboxes = page.evaluate('''() => [...document.querySelectorAll('main section, main ol, main ul, main div')].filter(el => {
        const style = getComputedStyle(el);
        const scrollsY = ['auto', 'scroll'].includes(style.overflowY);
        return scrollsY && el.scrollHeight > el.clientHeight + 2;
    }).map(el => el.className || el.id || el.tagName)''')
    assert not scrollboxes, {'url': page.url, 'viewport': page.viewport_size, 'scrollboxes': scrollboxes}


SNAPSHOT = Path(__file__).resolve().parents[1] / 'frontend/src/assets/visitor-map.png'

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get('CHROME_BIN', '/usr/bin/google-chrome'), headless=True, args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 1440, 'height': 1000}, reduced_motion='reduce')
    page.route('https://mapmyvisitors.com/**', lambda route: route.fulfill(path=SNAPSHOT, content_type='image/png'))
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)
    page.on('response', lambda response: errors.append(f'{response.status} {response.url}') if response.url.startswith(BASE) and response.status >= 400 else None)
    layouts = {}
    for route in routes:
        response = page.goto(BASE + route, wait_until='networkidle')
        assert response.status == 200, route
        page.evaluate('() => document.fonts.ready')
        expect(page.locator('main')).to_be_visible()
        expect(page.locator('.site-header, .nav, .nav-toggle')).to_have_count(0)
        for image in page.locator('main img:not([hidden])').all():
            image.scroll_into_view_if_needed()
        page.wait_for_timeout(200)
        page.evaluate('scrollTo(0,0)')
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth'), route
        assert page.locator('main h1').count() == 1
        assert page.locator('img').evaluate_all('(images)=>images.every(i=>i.complete && i.naturalWidth>0)'), route
        assert_link_chips_fit(page)
        assert_no_internal_scrollboxes(page)
        layouts[route] = page.locator('main section').evaluate_all('(sections)=>sections.map(s=>({id:s.id,rect:s.getBoundingClientRect().toJSON()}))')
        name = route.strip('/').replace('/', '-') or 'home'
        page.screenshot(path=str(OUT / f'{name}-desktop.png'), full_page=True)
        page.screenshot(path=str(OUT / f'{name}-hero.png'))

    # Verify unified homepage section flow and natural vertical order
    home_sections = [item['id'] for item in layouts['/'] if item['id']]
    assert home_sections == expected_home_sections, home_sections
    tops = [item['rect']['top'] for item in layouts['/']]
    assert tops == sorted(tops), tops
    assert page.locator('a[href="/cv"], a[href="/CV.pdf"], a[href="/resume.pdf"]').count() == 0
    for path in ['/cv', '/CV.pdf', '/resume.pdf', '/previews/cv-1.png']:
        assert page.request.get(BASE + path).status == 404, path
    for path, filename in [
        ('/resume/Hongkang_Chu_CV_ZH.pdf', 'Hongkang_Chu_CV_ZH.pdf'),
        ('/resume/Hongkang_Chu_CV_EN.pdf', 'Hongkang_Chu_CV_EN.pdf'),
    ]:
        pdf_res = page.request.get(BASE + path)
        assert pdf_res.status == 200, path
        assert 'pdf' in pdf_res.headers.get('content-type', '').lower(), (path, pdf_res.headers)
        assert pdf_res.body().startswith(b'%PDF-'), path

    page.goto(BASE + '/', wait_until='networkidle')
    for path, filename in [
        ('/resume/Hongkang_Chu_CV_ZH.pdf', 'Hongkang_Chu_CV_ZH.pdf'),
        ('/resume/Hongkang_Chu_CV_EN.pdf', 'Hongkang_Chu_CV_EN.pdf'),
    ]:
        link = page.locator(f'.hero__links a[href="{path}"][download="{filename}"]')
        expect(link).to_be_visible()
        footer_link = page.locator(f'.profile-card__links a[href="{path}"][download="{filename}"]')
        expect(footer_link).to_be_visible()

    # Expandable publication summary & figure lightbox on homepage
    summary = page.locator('#trace .pub__summary summary')
    summary.click()
    expect(page.locator('#trace .pub__summary')).to_have_attribute('open', '')
    figure = page.locator('#trace .frame')
    figure.click()
    expect(page.locator('.lightbox img')).to_have_attribute('src', '/papers/trace-fig2.webp')
    expect(page.locator('.lightbox__close')).to_be_focused()
    page.keyboard.press('Escape')
    expect(page.locator('.lightbox')).to_have_count(0)
    expect(figure).to_be_focused()

    # Independent embodied detail page round-trip
    page.locator('a[href="/projects/embodied/"]').first.click()
    expect(page).to_have_url(BASE + '/projects/embodied/')
    page.go_back()
    expect(page).to_have_url(BASE + '/')

    # Legacy route redirects to homepage sections
    for old_path, expected in legacy_redirects:
        page.goto(BASE + old_path, wait_until='networkidle')
        expect(page).to_have_url(BASE + expected)
        expect(page.locator('main')).to_be_visible()
    # Static redirect pages (GitHub Pages) also preserve incoming hash anchors
    if page.request.get(BASE + '/researches/', max_redirects=0).status == 200:
        for old_path, expected in hash_redirects:
            page.goto(BASE + old_path, wait_until='networkidle')
            expect(page).to_have_url(BASE + expected)
            expect(page.locator('main')).to_be_visible()

    # Responsive checks across widths (no nav toggle, no overflow)
    page.goto(BASE + '/', wait_until='networkidle')
    for width in [960, 768, 640, 412, 390, 360, 320]:
        page.set_viewport_size({'width': width, 'height': 844})
        expect(page.locator('.site-header, .nav, .nav-toggle')).to_have_count(0)
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth'), width
        assert_link_chips_fit(page)
        assert_no_internal_scrollboxes(page)

    page.set_viewport_size({'width': 390, 'height': 844})
    for route in routes:
        page.goto(BASE + route, wait_until='networkidle')
        for image in page.locator('main img:not([hidden])').all():
            image.scroll_into_view_if_needed()
        page.wait_for_timeout(200)
        page.evaluate('scrollTo(0,0)')
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth'), route
        assert_link_chips_fit(page)
        name = route.strip('/').replace('/', '-') or 'home'
        page.screenshot(path=str(OUT / f'{name}-mobile.png'), full_page=True)
    browser.close()
assert not errors, errors
(OUT / 'verification.json').write_text(json.dumps({
    'status': 'passed',
    'routes': routes,
    'legacy_redirects': legacy_redirects,
    'widths': [320, 360, 390, 412, 640, 768, 960, 1440],
    'errors': errors,
    'layouts': layouts,
}, indent=2))
print(json.dumps({
    'status': 'passed',
    'pages': len(routes),
    'redirects': len(legacy_redirects),
    'widths': [320, 360, 390, 412, 640, 768, 960, 1440],
    'errors': errors,
}, indent=2))
