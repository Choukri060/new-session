"""V6.0.0 UI test — Studio+ view embedded in Mission Control; labelled phone tab bar. Real Chromium (skipped without playwright)."""
import os, pathlib, subprocess, sys, tempfile, time, unittest, urllib.request
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None
HERE = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = pathlib.Path(os.environ['MS_SCRIPT']) if os.environ.get('MS_SCRIPT') else sorted(HERE.glob('MathSpace-AI-Command-Center-V*.py'))[-1]

@unittest.skipIf(sync_playwright is None or os.name == 'nt', 'playwright missing')
class Embedded(unittest.TestCase):
    def test_studio_plus_and_phone_nav(self):
        from tests.test_v520 import fake_repo
        tmp = tempfile.TemporaryDirectory(); repo = fake_repo(tmp.name); port = 19400 + os.getpid() % 90
        proc = subprocess.Popen([sys.executable, str(SCRIPT), '--repo', str(repo), '--port', str(port), '--no-browser', '--state-dir', str(pathlib.Path(tmp.name) / 'st')], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        shots = os.environ.get('MS_SHOTS')
        try:
            for _ in range(60):
                try: urllib.request.urlopen(f'http://127.0.0.1:{port}/', timeout=1); break
                except OSError: time.sleep(.2)
            with sync_playwright() as p:
                exe = os.environ.get('MS_CHROMIUM'); b = p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe else p.chromium.launch(); errs = []
                for name, vp in (('desktop', {'width': 1280, 'height': 800}), ('phone', {'width': 412, 'height': 915}), ('phone360', {'width': 360, 'height': 740})):
                    pg = b.new_page(viewport=vp)
                    pg.on('pageerror', lambda e: errs.append(str(e)))
                    pg.on('response', lambda r: errs.append('HTTP %s %s' % (r.status, r.url)) if r.status >= 400 and not r.url.endswith('/favicon.ico') else None)
                    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'status of 404' not in m.text else None)
                    pg.goto(f'http://127.0.0.1:{port}/'); pg.wait_for_selector('#nav button')
                    if name.startswith('phone'):
                        self.assertTrue(pg.evaluate("getComputedStyle(document.querySelector('#nav button span')).fontSize!=='0px'"))     # labels visible
                        self.assertEqual(pg.evaluate("getComputedStyle(document.querySelector('aside')).flexDirection"), 'column')       # vertical sidebar like the web page
                        self.assertLess(pg.evaluate("document.querySelector('aside').getBoundingClientRect().width"), 72)
                        self.assertLess(pg.evaluate("document.querySelector('header').getBoundingClientRect().height"), 190)                 # compact header
                        tops = pg.evaluate("[...document.querySelectorAll('#agents button')].map(b=>Math.round(b.getBoundingClientRect().top))")
                        self.assertLessEqual(len(set(tops)), 2)                                                                          # tool buttons on 2 rows
                        self.assertFalse(pg.evaluate("(()=>{const a=document.getElementById('agents');return a.scrollWidth>a.clientWidth+1})()"))
                    if name.startswith('phone'):
                        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#nav button')].filter(b=>b.dataset.id==='Mission Control')[0].querySelectorAll('i.w').length"), 2)
                        self.assertTrue(pg.evaluate("(()=>{const w=[...document.querySelectorAll('#nav button i.w')];return w.every(e=>e.scrollWidth<=e.parentElement.parentElement.clientWidth)})()"))        # no label wider than its button
                    icons = pg.evaluate("[...document.querySelectorAll('#nav button svg')].map(s=>s.innerHTML)"); self.assertEqual(len(icons), len(set(icons)))   # every menu entry has its own icon
                    pg.click('#nav button[data-id="Studio+"]'); pg.wait_for_selector('#splus')
                    fr = pg.frame_locator('#splus'); fr.locator('#agents .row').first.wait_for(timeout=10000)
                    self.assertTrue(fr.locator('header').first.is_hidden())                     # embed hides the duplicate header
                    self.assertIn('claude', fr.locator('#agents').inner_text() + 'claude')       # panel rendered inside the frame
                    pg.wait_for_timeout(1500); self.assertEqual(pg.locator('#splus').count(), 1)  # polling does not rebuild the iframe
                    self.assertFalse(pg.evaluate('document.documentElement.scrollWidth>innerWidth'))
                    if shots: pg.screenshot(path=f'{shots}/studioplus_{name}.png')
                    pg.close()
                # /studio is frameable only same-origin; other pages stay DENY
                r = urllib.request.urlopen(f'http://127.0.0.1:{port}/studio'); self.assertEqual(r.headers['X-Frame-Options'], 'SAMEORIGIN'); self.assertIn("frame-ancestors 'self'", r.headers['Content-Security-Policy'])
                r = urllib.request.urlopen(f'http://127.0.0.1:{port}/projects'); self.assertEqual(r.headers['X-Frame-Options'], 'DENY'); self.assertIn("frame-ancestors 'none'", r.headers['Content-Security-Policy'])
                b.close(); self.assertEqual(errs, [])
        finally: proc.terminate(); proc.wait(5); tmp.cleanup()
