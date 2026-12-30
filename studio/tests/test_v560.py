"""V5.6.0 tests — MS-14 local preview + scan/capture fixes. Synthetic only."""
import base64, importlib.util, json, os, pathlib, re, subprocess, sys, tempfile, threading, time, unittest, urllib.request, urllib.error

HERE = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = pathlib.Path(os.environ['MS_SCRIPT']) if os.environ.get('MS_SCRIPT') else sorted(HERE.glob('MathSpace-AI-Command-Center-V*.py'))[-1]
def load():
    spec = importlib.util.spec_from_file_location('mscc56', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def get(url, host=None):
    r = urllib.request.Request(url, headers={'Host': host} if host else {})
    try:
        with urllib.request.urlopen(r, timeout=5) as x: return x.status, x.read(), dict(x.headers)
    except urllib.error.HTTPError as e: return e.code, e.read(), {}

class Preview(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); b = pathlib.Path(self.tmp.name).resolve(); self.m = load()
        self.site = b / 'site'; (self.site / 'css').mkdir(parents=True); (self.site / 'index.html').write_text('<h1>home</h1>'); (self.site / 'css/a.css').write_text('b{}')
        (self.site / '.env').write_text('SECRET=1'); (self.site / '.git').mkdir(); (self.site / '.git/config').write_text('x')
        (self.site / 'release.jks').write_bytes(b'K'); (self.site / 'google-services.json').write_text('{}')
        (b / 'outside.txt').write_text('OUT'); os.symlink(b / 'outside.txt', self.site / 'link.txt')
        web = b / 'web'; web.mkdir(); (web / 'index.html').write_text('x')
        self.m.ROOT = web; self.m.BASE = b; self.m.JOBDIR = b / 'state'; self.m.JOBDIR.mkdir()
        self.pid = self.m.projects_action({'action': 'add', 'path': str(self.site), 'confirmed': True, 'label': 's'})['id']; self.b = b
    def tearDown(self):
        for k in list(self.m.PREVIEWS): self.m.preview_action({'action': 'stop', 'project': k})
        self.tmp.cleanup()
    def start(self): return self.m.preview_action({'action': 'start', 'project': self.pid, 'confirmed': True})['preview']

    def test_serves_site_only_localhost_and_hides_secrets(self):
        p = self.start(); u = p['url']; self.assertTrue(u.startswith('http://127.0.0.1:'))
        self.assertEqual(get(u)[:2], (200, b'<h1>home</h1>')); self.assertEqual(get(u + 'css/a.css')[0], 200)
        for bad in ('.env', '.git/config', 'release.jks', 'google-services.json', 'link.txt', '../outside.txt', '%2e%2e/outside.txt', 'css/..%2f..%2foutside.txt', 'nope'):
            self.assertEqual(get(u + bad)[0], 404, bad)
        self.assertEqual(get(u, host='evil.example:80')[0], 403)
        self.assertEqual(get(u)[2].get('X-Content-Type-Options'), 'nosniff')
        self.assertEqual(self.m.PREVIEWS[self.pid]['server'].server_address[0], '127.0.0.1')

    def test_confirmation_limits_and_stop(self):
        with self.assertRaises(self.m.FieldError): self.m.preview_action({'action': 'start', 'project': self.pid})
        with self.assertRaises(self.m.FieldError): self.m.preview_action({'action': 'start', 'project': 'nope', 'confirmed': True})
        p = self.start(); self.assertEqual(self.start()['port'], p['port'])         # idempotent
        self.assertEqual(len(self.m.preview_action({'action': 'list'})['previews']), 1)
        self.m.preview_action({'action': 'stop', 'project': self.pid})
        with self.assertRaises(OSError): urllib.request.urlopen(p['url'], timeout=2)
        with self.assertRaises(self.m.FieldError): self.m.preview_action({'action': 'stop', 'project': self.pid})

    def test_project_without_index_refused(self):
        d = self.b / 'noidx'; d.mkdir(); (d / 'a.txt').write_text('x')
        pid = self.m.projects_action({'action': 'add', 'path': str(d), 'confirmed': True})['id']
        with self.assertRaises(self.m.FieldError): self.m.preview_action({'action': 'start', 'project': pid, 'confirmed': True})

class Scan(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); b = pathlib.Path(self.tmp.name).resolve(); self.m = load()
        self.m.ROOT = b / 'web'; self.m.ROOT.mkdir(); self.m.BASE = b; self.m.JOBDIR = b / 'state'; self.m.JOBDIR.mkdir()
    def tearDown(self): self.tmp.cleanup()

    def test_upload_does_not_hold_scan_lock_during_worker(self):
        m = self.m; started = threading.Event(); release = threading.Event()
        def slow(action, folder, options=None): started.set(); release.wait(10); return {'processed': True, 'reason': 'ok'}
        m.scan_worker_call = slow
        png = base64.b64encode(b'\x89PNG\r\n\x1a\n' + b'0' * 64).decode()
        out = {}; t = threading.Thread(target=lambda: out.update(m.scan_action({'action': 'upload', 'local_confirmed': True, 'data': png}))); t.start()
        self.assertTrue(started.wait(5))
        t0 = time.time(); st = m.scan_state(); self.assertLess(time.time() - t0, 1.0)    # state readable while worker runs
        self.assertEqual(len(st['faces']), 1); self.assertEqual(st['faces'][0]['reason'], 'Traitement non effectué')
        release.set(); t.join(10); self.assertIn('id', out)
        f = m.scan_state()['faces'][0]; self.assertTrue(f['processed']); self.assertEqual(f['reason'], 'ok')
        dup = m.scan_action({'action': 'upload', 'local_confirmed': True, 'data': png}); self.assertEqual(dup['id'], out['id'])   # no duplicate

    def test_upload_worker_failure_is_recorded(self):
        m = self.m
        def boom(*a, **k): raise ValueError('worker down')
        m.scan_worker_call = boom
        png = base64.b64encode(b'\x89PNG\r\n\x1a\n' + b'1' * 64).decode(); m.scan_action({'action': 'upload', 'local_confirmed': True, 'data': png})
        self.assertEqual(m.scan_state()['faces'][0]['reason'], 'worker down')

    def test_half_mark_not_multiple_of_quarter_is_refused_not_rounded(self):
        m = self.m
        def q(i, mx, w, **k): return {'id': i, 'face': '1', 'max': mx, 'choice': False, 'written': w, **k}
        s = {'faces': [], 'grades': {}}
        m.scan_groups = lambda s: [{'key': 'k', 'faces': {'1': 'a', '2': 'b'}}]; m.scan_save = lambda s: None
        ok = [q('q1', 19, 'proof'), q('q2', 1, 'wrong')]
        # 0.25 max → result = 0.125 : must be refused
        bad = [q('q1', 19.75, 'proof'), q('q2', 0.25, 'result')]
        with self.assertRaises(ValueError) as c: m.scan_grade({'key': 'k', 'rubric': 'r', 'confirmed': True, 'questions': bad}, s)
        self.assertIn('arrondi', str(c.exception))
        good = [q('q1', 19, 'proof'), q('q2', 1, 'result')]                        # 0.5 is a multiple of .25: accepted
        # still fails later only if maxima != 20; here 20 → passes
        m.scan_grade({'key': 'k', 'rubric': 'r', 'confirmed': True, 'questions': good}, s)
        self.assertEqual(s['grades']['k']['total'], '19.5')

class Http(unittest.TestCase):
    def test_capture_requires_token_and_preview_route(self):
        from tests.test_v520 import fake_repo
        tmp = tempfile.TemporaryDirectory(); repo = fake_repo(tmp.name); st = pathlib.Path(tmp.name) / 'st'; port = 19900 + os.getpid() % 90
        proc = subprocess.Popen([sys.executable, str(SCRIPT), '--repo', str(repo), '--port', str(port), '--no-browser', '--state-dir', str(st)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            html = ''
            for _ in range(60):
                try: html = urllib.request.urlopen(f'http://127.0.0.1:{port}/projects', timeout=1).read().decode(); break
                except OSError: time.sleep(.2)
            tok = re.search(r'[A-Za-z0-9_-]{43}', html).group(0); name = 'a' * 32 + '-web.png'
            cd = st / 'captures'; cd.mkdir(parents=True, exist_ok=True); (cd / name).write_bytes(b'\x89PNG')
            base = f'http://127.0.0.1:{port}'
            files = [p for p in st.rglob(name)]; self.assertTrue(files)
            self.assertEqual(get(f'{base}/capture/{name}')[0], 403)
            self.assertEqual(get(f'{base}/capture/{name}?t=wrong')[0], 403)
            code = get(f'{base}/capture/{name}?t={tok}')[0]
            self.assertIn(code, (200,))
            self.assertEqual(get(f'{base}/api/preview')[0], 403)
        finally: proc.terminate(); proc.wait(5); tmp.cleanup()
