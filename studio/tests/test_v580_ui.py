"""V5.8.0 UI test — /studio in a real Chromium (needs playwright; skipped otherwise). Synthetic repo + fake CLI."""
import os, pathlib, re, subprocess, sys, tempfile, time, unittest, urllib.request
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None
HERE = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = pathlib.Path(os.environ['MS_SCRIPT']) if os.environ.get('MS_SCRIPT') else sorted(HERE.glob('MathSpace-AI-Command-Center-V*.py'))[-1]

@unittest.skipIf(sync_playwright is None or os.name == 'nt', 'playwright missing')
class Studio(unittest.TestCase):
    def test_studio_page(self):
        from tests.test_v520 import fake_repo
        tmp = tempfile.TemporaryDirectory(); repo = fake_repo(tmp.name); port = 19300 + os.getpid() % 90
        bin = pathlib.Path(tmp.name) / 'bin'; bin.mkdir(); c = bin / 'claude'; c.write_text('#!/bin/sh\nif [ "$1" = "--version" ]; then echo "claude 9.9"; exit 0; fi\ncat >/dev/null; echo OK\n'); c.chmod(0o755)
        env = {**os.environ, 'PATH': str(bin) + os.pathsep + os.environ['PATH']}
        proc = subprocess.Popen([sys.executable, str(SCRIPT), '--repo', str(repo), '--port', str(port), '--no-browser', '--state-dir', str(pathlib.Path(tmp.name) / 'st')], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
        try:
            for _ in range(60):
                try: urllib.request.urlopen(f'http://127.0.0.1:{port}/studio', timeout=1); break
                except OSError: time.sleep(.2)
            with sync_playwright() as p:
                exe = os.environ.get('MS_CHROMIUM'); b = p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe else p.chromium.launch(); errs = []
                for vp in ({'width': 1280, 'height': 800}, {'width': 390, 'height': 844}):
                    pg = b.new_page(viewport=vp); pg.on('response', lambda r: errs.append('HTTP %s %s' % (r.status, r.url)) if r.status >= 400 and not r.url.endswith('/favicon.ico') else None); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'status of 404' not in m.text else None)
                    pg.goto(f'http://127.0.0.1:{port}/studio'); pg.wait_for_selector('#agents .row'); pg.wait_for_selector('#pproj option', state='attached')
                    self.assertIn('claude', pg.inner_text('#agents')); self.assertIn('INSTALLED' if vp['width'] == 1280 else 'CONNECTED', pg.inner_text('#agents'))          # probe from 1st pass persists
                    self.assertEqual(pg.evaluate('document.documentElement.scrollWidth<=innerWidth'), True)     # no horizontal overflow
                    self.assertEqual(pg.evaluate('getComputedStyle(document.body).overflow'), 'hidden')          # no global page scroll
                    pg.click('#plan'); pg.wait_for_selector('#cont pre, #cont .row', timeout=8000)
                    pg.click('#areload'); pg.check('#aconsent'); pg.click('#agents button >> nth=0')
                    pg.wait_for_selector('#agents .ok', timeout=15000)
                    pg.close()
                # main page links to the hub
                pg = b.new_page(); pg.goto(f'http://127.0.0.1:{port}/'); self.assertTrue(pg.locator('a[href="/studio"]').count() >= 1)
                b.close(); self.assertEqual(errs, [])
        finally: proc.terminate(); proc.wait(5); tmp.cleanup()
