import hashlib, pathlib, sys
from playwright.sync_api import sync_playwright
d = pathlib.Path(__file__).parent; code = 'sesame-test'; h = hashlib.sha256(code.encode()).hexdigest()
js = (d / 'ms-dev-card.js').read_text().replace("var DEV_HASH = '';", f"var DEV_HASH = '{h}';")
(d / 'page_test.js').write_text(js)
(d / 'page_test.html').write_text('<!doctype html><meta charset=utf-8><img id=l data-ms-logo width=40 height=40 alt=logo>' + (d / 'ms-dev-card.html').read_text().replace('ms-dev-card.js', 'page_test.js'))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox']); pg = b.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    url = 'file://' + str(d / 'page_test.html')
    pg.goto(url); vis = lambda: pg.locator('#ms-dev-card').is_visible()
    assert not vis(), 'hidden by default'
    pg.click('#l'); pg.click('#l'); assert not vis(), '2 clicks no'
    pg.click('#l'); assert vis(), '3rd click shows'
    pg.reload(); assert vis(), 'persisted'
    pg.click('#l'); pg.click('#l'); pg.click('#l'); assert not vis(), '3 clicks hide'
    pg.reload(); assert not vis()
    pg.click('#l'); pg.wait_for_timeout(900); pg.click('#l'); pg.wait_for_timeout(900); pg.click('#l'); assert not vis(), 'slow clicks no'
    pg.goto(url + '?dev=wrong'); pg.wait_for_timeout(300); assert not vis(); assert 'dev=' not in pg.url
    pg.goto(url + '?dev=' + code); pg.wait_for_timeout(300); assert vis(), 'code works'; assert 'dev=' not in pg.url
    assert pg.get_attribute('#ms-dev-card a', 'href') == 'http://127.0.0.1:8767/studio'
    assert not errs, errs; print('ALL OK'); b.close()
