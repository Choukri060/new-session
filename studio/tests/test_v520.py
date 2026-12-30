"""Reproducible tests for MathSpace Command Center V5.2.0+ (version-agnostic since V5.3.0; set MS_SCRIPT to pick the file).
Run:  python -m unittest tests.test_v520 -v        (from the folder holding the .py)
All fixtures are synthetic (temp dirs, fake files). Server tests start the REAL server in a subprocess;
no AI provider is contacted (the agent CLIs are not invoked)."""
import base64, importlib.util, json, os, pathlib, re, signal, subprocess, sys, tempfile, time, unittest, urllib.request, urllib.error

HERE = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = pathlib.Path(os.environ['MS_SCRIPT']) if os.environ.get('MS_SCRIPT') else sorted(HERE.glob('MathSpace-AI-Command-Center-V*.py'))[-1]

def load():
    spec = importlib.util.spec_from_file_location('mscc', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def fake_repo(base):
    repo = pathlib.Path(base) / 'MathSpace' / 'mathspace-next'
    (repo / 'docs/mathspace-control/tasks').mkdir(parents=True); (repo / 'docs/mathspace-control/goals').mkdir(parents=True)
    (repo / 'index.html').write_text('<html></html>')
    (repo / 'docs/mathspace-control/tasks/T01.json').write_text(json.dumps({'id': 'T01', 'goal': 'G01', 'title': 't', 'state': 'open', 'checks': [{'label': 'a'}], 'files': []}))
    subprocess.run(['git', 'init', '-q', str(repo)], check=True)
    subprocess.run(['git', '-C', str(repo), 'add', '-A'], check=True)
    subprocess.run(['git', '-C', str(repo), '-c', 'user.email=a@b', '-c', 'user.name=x', 'commit', '-qm', 'i'], check=True)
    return repo

class Unit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.m = load()
        self.repo = fake_repo(self.tmp.name); self.m.ROOT = self.repo.resolve(); self.m.BASE = self.m.ROOT.parent
        self.m.JOBDIR = self.m.BASE / 'Command-Center-Sessions'; self.m.JOBDIR.mkdir()
    def tearDown(self): self.tmp.cleanup()

    def test_token_non_ascii(self):                                   # MS-20 / bug 1
        self.assertFalse(self.m.tok_ok('é', 'abc')); self.assertTrue(self.m.tok_ok('abc', 'abc')); self.assertFalse(self.m.tok_ok(None, 'abc'))

    def test_classify_failure(self):                                   # MS-06
        c = self.m.classify_failure
        self.assertEqual(c('finished', 0, ''), 'success'); self.assertEqual(c('interrupted', None, ''), 'interrupted')
        self.assertEqual(c('failed', None, 'Délai de 20 minutes dépassé'), 'timeout')
        self.assertEqual(c('failed', 1, "'codex.CMD' is not recognized as an internal command"), 'launch')
        self.assertEqual(c('failed', 1, 'Error 401 Unauthorized: please log in'), 'auth')
        self.assertEqual(c('failed', 1, 'HTTP 429 rate limit exceeded'), 'quota')
        self.assertEqual(c('failed', 1, 'getaddrinfo ENOTFOUND api.openai.com'), 'network')
        self.assertEqual(c('failed', 1, 'bwrap: Operation not permitted'), 'sandbox')
        self.assertEqual(c('failed', 2, 'something odd'), 'tool-error')
        self.assertNotEqual(c('failed', 0, 'ok'), 'success')           # a failure never turns into success

    def test_android_kinds_and_identity(self):                         # MS-03 / MS-04
        m = self.m; base = pathlib.Path(self.tmp.name)
        g = base / 'gradle'; g.mkdir(); (g / 'settings.gradle').write_text('x')
        w = base / 'wv'; (w / 'out').mkdir(parents=True); (w / 'out/app.apk').write_bytes(b'PK\x03\x04fake'); (w / 'patch_ui_v12.py').write_text('PKG="com.choukrisadiki.mathspace"')
        b = base / 'bonly'; b.mkdir(); (b / 'x.apk').write_bytes(b'PK'); (b / 'n.json').write_text('{"id":"com.choukrisadiki.mathspacenative"}')
        u = base / 'unknown'; u.mkdir(); (u / 'x.apk').write_bytes(b'PK')
        e = base / 'empty'; e.mkdir()
        self.assertEqual(m.android_kind(g), 'gradle'); self.assertEqual(m.android_kind(w), 'webview-assets-apk'); self.assertIsNone(m.android_kind(e))
        self.assertTrue(m.android_identity(w)['verified']); self.assertFalse(m.android_identity(b)['verified']); self.assertFalse(m.android_identity(u)['verified'])
        r = m.android_config({'path': str(w)}); self.assertEqual(r['kind'], 'webview-assets-apk'); self.assertEqual(m.android_repo(), w.resolve()); self.assertEqual(m.coord_android(), w.resolve())
        r = m.android_config({'path': str(u)}); self.assertIn('NON confirmée', r['message']); self.assertIsNone(m.coord_android())      # linked, but A missions blocked
        with self.assertRaises(m.FieldError) as cm: m.android_config({'path': str(b)})                                                     # B refused
        self.assertEqual(cm.exception.field, 'path')

    def test_android_config_errors_are_field_errors(self):             # MS-03
        for bad in ({}, {'path': ''}, {'path': '   '}, {'path': str(self.repo)}, {'path': str(self.repo / 'docs')}, {'path': '/nonexistent/zz'}):
            with self.assertRaises(self.m.FieldError, msg=str(bad)) as cm: self.m.android_config(bad)
            self.assertEqual(cm.exception.field, 'path')

    def test_secret_files_never_listed(self):                          # MS-04 / MS-20
        d = pathlib.Path(self.tmp.name) / 'sec'; d.mkdir()
        for n in ('release.jks', 'upload.keystore', 'local.properties', 'google-services.json', '.env', 'a.apk'): (d / n).write_bytes(b'SECRET')
        names = {f.name for f in self.m.bounded_files(d)}
        self.assertEqual(names, {'a.apk'})

    def test_candidates_exclude_web_repo(self):                        # MS-03
        m = self.m; a = m.BASE / 'AppA'; a.mkdir(); (a / 'patch_x.py').write_text('1')
        paths = [c['path'] for c in m.android_candidates()]
        self.assertIn(str(a.resolve()), paths); self.assertNotIn(str(m.ROOT), paths); self.assertNotIn(str(m.BASE), paths)

    def test_boot_lock_backup_interrupted(self):                       # MS-13
        m = self.m; J = m.JOBDIR; m.PORT = 1
        jd = J / ('a' * 32); jd.mkdir(); (jd / 'job.json').write_text(json.dumps({'id': 'a' * 32, 'status': 'running', 'start': 'x', 'agent': 'codex', 'task': 'T01'}))
        (J / 'acceptance-v50.json').write_text('[]')
        info = m.studio_boot()
        self.assertTrue(any('sauvegarde' in i for i in info)); self.assertTrue(any('interrompue' in i for i in info))
        self.assertEqual(json.loads((jd / 'job.json').read_text())['status'], 'interrupted')
        self.assertTrue(list((J / 'backups').glob('*/acceptance-v50.json')))
        self.assertEqual(json.loads((J / 'schema.json').read_text())['studio'], m.STUDIO_VERSION)
        self.assertEqual(m.studio_boot(), [])                          # same version: no new backup, same pid: no refusal
        # another live instance (our parent process) must be refused
        (J / 'studio.lock').write_text(json.dumps({'pid': os.getppid(), 'port': 9}))
        with self.assertRaises(SystemExit): m.studio_boot()
        (J / 'studio.lock').write_text(json.dumps({'pid': 2 ** 22 + 12345, 'port': 9}))     # dead pid: stale lock is replaced
        m.studio_boot()

    @unittest.skipIf(os.name == 'nt', 'POSIX process groups')
    def test_stop_process_kills_children(self):                        # bug 4 / T11
        m = self.m; pidf = pathlib.Path(self.tmp.name) / 'c.pid'
        p = subprocess.Popen(['bash', '-c', f'sleep 300 & echo $! > {pidf}; wait'], start_new_session=True); time.sleep(.6)
        child = int(pidf.read_text()); m.stop_process(p); time.sleep(.5)
        state = ''
        try:
            with open(f'/proc/{child}/stat') as fh: state = fh.read().split()[2]
        except OSError: pass
        self.assertIn(state, ('', 'Z'))                                # gone or zombie awaiting reaping by init

    def test_scan_markers_with_dark_desk(self):                        # bug 3
        try: import cv2, numpy as np
        except ImportError: self.skipTest('opencv missing')
        W, H = 1240, 1754; img = np.full((H, W, 3), 255, np.uint8)
        for x, y in [(77, 77), (W - 78, 77), (W - 78, H - 78), (77, H - 78)]: cv2.rectangle(img, (x - 25, y - 25), (x + 25, y + 25), (0, 0, 0), -1)
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, H], [0, H]]), np.float32([[80, 60], [1150, 20], [1210, 1650], [40, 1700]]))
        out = cv2.warpPerspective(img, M, (1300, 1800), borderValue=(120, 120, 120))
        d = pathlib.Path(self.tmp.name) / 'scan'; d.mkdir(); cv2.imwrite(str(d / 'o.jpg'), out, [cv2.IMWRITE_JPEG_QUALITY, 95]); (d / 'o.jpg').rename(d / 'original.bin')
        (d / 'worker-request.json').write_text(json.dumps({'action': 'image'}))
        res = self.m.scan_worker(d); self.assertTrue(res['processed']); self.assertEqual(res['method'], 'four-markers')

class Server(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); cls.repo = fake_repo(cls.tmp.name); cls.port = 18000 + os.getpid() % 1000
        # SIMULATED agent CLI (synthetic): fails with an auth error, so no provider is ever contacted.
        fake = pathlib.Path(cls.tmp.name) / 'bin'; fake.mkdir(); cli = fake / 'codex'
        cli.write_text('#!/bin/sh\ncat >/dev/null\necho "Error 401 Unauthorized: please log in" >&2\nexit 1\n'); cli.chmod(0o755)
        env = {**os.environ, 'PATH': str(fake) + os.pathsep + os.environ['PATH']}
        cls.proc = subprocess.Popen([sys.executable, str(SCRIPT), '--repo', str(cls.repo), '--port', str(cls.port), '--no-browser'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
        for _ in range(50):
            try: html = urllib.request.urlopen(f'http://127.0.0.1:{cls.port}/', timeout=2).read().decode(); break
            except OSError: time.sleep(.2)
        cls.tok = re.search(r'[A-Za-z0-9_-]{43}', html).group(0)
    @classmethod
    def tearDownClass(cls):
        cls.proc.send_signal(signal.SIGINT); cls.proc.wait(10); cls.proc.stdout.close(); cls.tmp.cleanup()
    def call(self, path, body=None, token=True, host=None):
        h = {'Origin': f'http://127.0.0.1:{self.port}'}
        if token: h['X-MS-Token'] = self.tok
        if host: h['Host'] = host
        r = urllib.request.Request(f'http://127.0.0.1:{self.port}{path}', data=json.dumps(body).encode() if body is not None else None, headers=h)
        try:
            with urllib.request.urlopen(r, timeout=30) as x: return x.status, json.loads(x.read())
        except urllib.error.HTTPError as e:
            raw = e.read(); return e.code, (json.loads(raw) if raw[:1] == b'{' else raw)

    def test_all_get_routes_need_token(self):                          # MS-20 (re-verified for every API GET)
        for p in ('state', 'jobs', 'queue', 'captures', 'commands', 'workflows', 'skills', 'skill-audit', 'sync', 'scan', 'coordination', 'acceptance', 'development', 'orchestration', 'conversations', 'terminal', 'android-candidates'):
            self.assertEqual(self.call('/api/' + p, token=False)[0], 403, p)
            self.assertEqual(self.call('/api/' + p)[0], 200, p)
        self.assertEqual(self.call('/api/job?id=' + 'a' * 32, token=False)[0], 403)
        self.assertEqual(self.call('/api/thread?id=' + 'a' * 32, token=False)[0], 403)

    def test_post_needs_token_and_origin(self):
        self.assertEqual(self.call('/api/refresh', {}, token=False)[0], 403)
        r = urllib.request.Request(f'http://127.0.0.1:{self.port}/api/refresh', data=b'{}', headers={'Origin': 'http://evil.example', 'X-MS-Token': self.tok})
        with self.assertRaises(urllib.error.HTTPError) as cm: urllib.request.urlopen(r)
        self.assertEqual(cm.exception.code, 403)

    def test_bad_host_rejected_localhost_ok(self):
        self.assertEqual(self.call('/api/state', host='evil.example')[0], 403)
        self.assertEqual(self.call('/api/state', host=f'localhost:{self.port}')[0], 200)

    def test_android_link_field_error_over_http(self):                 # MS-03
        code, body = self.call('/api/android-config', {'path': ''}); self.assertEqual(code, 400); self.assertEqual(body['field'], 'path'); self.assertIn('Chemin vide', body['error'])
        code, body = self.call('/api/android-config', {}); self.assertEqual(code, 400); self.assertEqual(body['field'], 'path')

    def test_android_link_webview_over_http(self):                     # MS-04
        w = pathlib.Path(self.tmp.name) / 'MathSpace' / 'A-webview'; w.mkdir(); (w / 'a.apk').write_bytes(b'PK12'); (w / 'patch_ui_v12.py').write_text('com.choukrisadiki.mathspace')
        code, body = self.call('/api/android-config', {'path': str(w)}); self.assertEqual(code, 200); self.assertEqual(body['kind'], 'webview-assets-apk'); self.assertTrue(body['identity']['verified'])
        code, body = self.call('/api/android-candidates'); self.assertEqual(body['linked']['kind'], 'webview-assets-apk'); self.assertEqual(len(body['linked']['apks'][0]['sha256']), 64)

    def test_invalid_post_body_is_json_error(self):
        code, body = self.call('/api/job', {'agent': 'codex', 'prompt': 'x', 'consent': True, 'task': 'ZZ'}); self.assertEqual(code, 400); self.assertIn('error', body)

    @unittest.skipIf(os.name == 'nt', 'uses a POSIX shell stub')
    def test_failed_session_is_classified_and_never_success(self):    # MS-06 (simulated CLI)
        time.sleep(1.5)                                                # let the startup diagnostics finish
        code, body = self.call('/api/job', {'agent': 'codex', 'prompt': 'x', 'consent': True, 'task': 'T01'}); self.assertEqual(code, 200, body)
        jid = body['id']
        for _ in range(50):
            code, j = self.call('/api/job?id=' + jid)
            if j['status'] != 'running': break
            time.sleep(.2)
        self.assertEqual(j['status'], 'failed'); self.assertEqual(j['exit'], 1); self.assertEqual(j['failure_kind'], 'auth')
        self.assertTrue(j['head']); self.assertTrue(j['branch']); self.assertIn('401', j['output'])
        rows = self.call('/api/jobs')[1]['jobs']; self.assertEqual(rows[0]['error_kind'], 'auth')

    def test_state_schema_and_backup_on_disk(self):
        base = pathlib.Path(self.repo).parent / 'Command-Center-Sessions'
        self.assertEqual(json.loads((base / 'schema.json').read_text())['studio'], load().STUDIO_VERSION); self.assertTrue((base / 'studio.lock').exists())

    def test_second_instance_refused(self):                            # MS-13
        p = subprocess.run([sys.executable, str(SCRIPT), '--repo', str(self.repo), '--port', str(self.port + 1), '--no-browser'], capture_output=True, text=True, timeout=30)
        self.assertNotEqual(p.returncode, 0); self.assertIn('autre instance', p.stdout + p.stderr)

if __name__ == '__main__': unittest.main(verbosity=2)
