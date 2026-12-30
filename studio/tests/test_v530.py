"""V5.3.0 tests — MS-07 multi-project registry. Synthetic temp dirs only. Run: python -m unittest tests.test_v530 -v"""
import importlib.util, json, os, pathlib, re, signal, subprocess, sys, tempfile, time, unittest, urllib.request, urllib.error

HERE = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = pathlib.Path(os.environ['MS_SCRIPT']) if os.environ.get('MS_SCRIPT') else sorted(HERE.glob('MathSpace-AI-Command-Center-V*.py'))[-1]

def load():
    spec = importlib.util.spec_from_file_location('mscc53', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def git(*a, cwd=None): return subprocess.run(['git', *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()
def mk_git(path):
    path.mkdir(parents=True); git('init', '-q', cwd=path); (path / 'a.txt').write_text('x'); git('add', '-A', cwd=path)
    git('-c', 'user.email=a@b', '-c', 'user.name=x', 'commit', '-qm', 'i', cwd=path); return path

class Registry(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.m = load(); b = pathlib.Path(self.tmp.name).resolve()
        self.web = mk_git(b / 'MathSpace' / 'mathspace-next'); (self.web / 'index.html').write_text('<html/>'); (self.web / 'docs/mathspace-control/tasks').mkdir(parents=True)
        self.m.ROOT = self.web; self.m.BASE = self.web.parent; self.m.JOBDIR = b / 'state'; self.m.JOBDIR.mkdir(); self.b = b
    def tearDown(self): self.tmp.cleanup()
    def add(self, path, **kw): return self.m.projects_action({'action': 'add', 'path': str(path), 'confirmed': True, **kw})

    def test_probe_kinds_and_roles(self):
        m, b = self.m, self.b
        g = mk_git(b / 'cosmos'); f = b / 'plain'; f.mkdir(); (f / 'n.txt').write_text('x')
        a = b / 'AppA'; a.mkdir(); (a / 'x.apk').write_bytes(b'PK12'); (a / 'patch_ui_v12.py').write_text('com.choukrisadiki.mathspace')
        bb = b / 'AppB'; bb.mkdir(); (bb / 'x.apk').write_bytes(b'PK'); (bb / 'c.json').write_text('com.choukrisadiki.mathspacenative')
        gr = b / 'gr'; gr.mkdir(); (gr / 'settings.gradle').write_text('x'); z = b / 'w.zip'; z.write_bytes(b'PK\x03\x04zz')
        P = m.project_probe
        self.assertEqual((P(g)['kind'], P(g)['git']['root']), ('git-repo', True)); self.assertEqual(P(f)['kind'], 'folder')
        self.assertEqual((P(a)['kind'], P(a)['role']), ('webview-assets-apk', 'android-a')); self.assertEqual(P(bb)['role'], 'android-b-suspended')
        self.assertEqual(P(gr)['kind'], 'gradle'); self.assertEqual(P(z)['kind'], 'archive'); self.assertEqual(len(P(z)['sha256']), 64)
        self.assertEqual(P(self.web)['role'], 'web'); self.assertEqual(P(b / 'nope')['status'], 'missing')

    def test_add_requires_confirmation_and_persists(self):
        m = self.m; p = mk_git(self.b / 'cosmos')
        with self.assertRaises(m.FieldError) as c: m.projects_action({'action': 'add', 'path': str(p)})
        self.assertEqual(c.exception.field, 'confirmed')
        for bad in ('', '   ', str(self.b / 'zzz')):
            with self.assertRaises(m.FieldError): self.add(bad)
        r = self.add(p, label='Cosmos', owner='claude'); pid = r['id']
        self.assertTrue(pid.startswith('p-')); self.assertEqual(json.loads((m.JOBDIR / 'projects-v53.json').read_text())['projects'][0]['label'], 'Cosmos')
        rows = {x['id']: x for x in m.projects_state()['projects']}
        self.assertIn(pid, rows); self.assertIn('web-main', rows); self.assertTrue(rows['web-main']['virtual'])
        with self.assertRaises(m.FieldError): self.add(p)                                        # duplicate

    def test_overlap_and_android_b_and_state_dir_refused(self):
        m = self.m; parent = self.b / 'proj'; child = mk_git(parent / 'inner')
        self.add(child)
        with self.assertRaises(m.FieldError) as c: self.add(parent)
        self.assertIn('Chevauche', str(c.exception)); self.add(parent, allow_overlap=True)
        bb = self.b / 'AppB'; bb.mkdir(); (bb / 'x.apk').write_bytes(b'PK'); (bb / 'c.json').write_text('com.choukrisadiki.mathspacenative')
        with self.assertRaises(m.FieldError): self.add(bb)
        with self.assertRaises(m.FieldError): self.add(m.JOBDIR)
        old = self.b / 'MathSpace' / 'Command-Center-Sessions'; old.mkdir(); (old / 'x.json').write_text('{}')      # an OLD state folder (private data) is never a project
        with self.assertRaises(m.FieldError): self.add(old)
        self.assertNotIn(str(old), {x['path'] for x in m.project_candidates(m.projects_read())})
        with self.assertRaises(m.FieldError): self.add(self.web / 'docs')                        # inside the Web repo

    def test_readonly_refresh_never_changes_git_and_detects_missing(self):
        m = self.m; p = mk_git(self.b / 'cosmos'); pid = self.add(p)['id']
        before = (git('rev-parse', 'HEAD', cwd=p), git('rev-parse', '--abbrev-ref', 'HEAD', cwd=p), git('status', '--porcelain', cwd=p))
        (p / 'dirty.txt').write_text('d'); r = m.projects_action({'action': 'refresh', 'id': pid}); self.assertEqual(r['probe']['git']['changes'], 1)
        self.assertEqual(git('rev-parse', 'HEAD', cwd=p), before[0]); self.assertEqual(git('rev-parse', '--abbrev-ref', 'HEAD', cwd=p), before[1])
        import shutil; shutil.rmtree(p); r = m.projects_action({'action': 'refresh', 'id': pid})
        self.assertEqual(next(x for x in m.projects_state()['projects'] if x['id'] == pid)['status'], 'missing')

    def test_remove_never_deletes_files(self):
        m = self.m; p = mk_git(self.b / 'cosmos'); pid = self.add(p)['id']
        with self.assertRaises(m.FieldError): m.projects_action({'action': 'remove', 'id': pid})
        m.projects_action({'action': 'remove', 'id': pid, 'confirmed': True}); self.assertTrue((p / 'a.txt').exists())
        self.assertFalse([x for x in m.projects_state()['projects'] if x['id'] == pid])

    def test_update_validation_and_branch_ok(self):
        m = self.m; p = mk_git(self.b / 'cosmos'); pid = self.add(p)['id']; cur = git('rev-parse', '--abbrev-ref', 'HEAD', cwd=p)
        U = lambda **k: m.projects_action({'action': 'update', 'id': pid, **k})
        with self.assertRaises(m.FieldError): U(branch_allowed='x')                              # needs confirmation
        U(branch_allowed=cur, confirmed=True); self.assertTrue(next(x for x in m.projects_state()['projects'] if x['id'] == pid)['branch_ok'])
        U(branch_allowed='other', confirmed=True); self.assertFalse(next(x for x in m.projects_state()['projects'] if x['id'] == pid)['branch_ok'])
        for bad in ('../x', 'a b', 'x;rm'):
            with self.assertRaises(m.FieldError): U(branch_allowed=bad, confirmed=True)
        U(preview_route='/soutien-tc.html'); U(preview_route='/cours.html?ms-course=1apic-eq'); U(preview_route='')
        for bad in ('//evil', '/a/../b', 'http://x', '/x?evil=1', '/x?ms-course=a b', '/x?ms-course=<s>'):
            with self.assertRaises(m.FieldError, msg=bad): U(preview_route=bad)
        U(excluded=['*.jks', 'secrets/']); 
        for bad in (['../x'], ['a' * 200], 'x', ['ok'] * 60):
            with self.assertRaises(m.FieldError): U(excluded=bad)
        with self.assertRaises(m.FieldError): U(owner='root')

    def test_outward_symlink_reported(self):
        m = self.m; p = self.b / 'proj'; p.mkdir(); out = self.b / 'outside'; out.mkdir(); (p / 'link').symlink_to(out); (p / 'ok').mkdir()
        self.assertEqual(m.project_probe(p)['outward_links'], ['link'])

    def test_candidates_exclude_registered_state_and_web(self):
        m = self.m; a = mk_git(m.BASE / 'cosmos'); c0 = {x['path'] for x in m.project_candidates(m.projects_read())}
        self.assertIn(str(a), c0); self.assertNotIn(str(m.ROOT), c0); self.assertNotIn(str(m.JOBDIR), c0)
        self.add(a); self.assertNotIn(str(a), {x['path'] for x in m.project_candidates(m.projects_read())})

    def test_corrupt_registry_not_overwritten(self):
        m = self.m; (m.JOBDIR / 'projects-v53.json').write_text('{"schema":9}')
        with self.assertRaises(ValueError): m.projects_state()
        self.assertEqual((m.JOBDIR / 'projects-v53.json').read_text(), '{"schema":9}')

class Server(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); b = pathlib.Path(cls.tmp.name).resolve(); cls.web = mk_git(b / 'MathSpace' / 'mathspace-next')
        (cls.web / 'index.html').write_text('<html/>'); (cls.web / 'docs/mathspace-control/tasks').mkdir(parents=True); (cls.web / 'docs/mathspace-control/tasks/T01.json').write_text('{"id":"T01","goal":"G01","title":"t"}')
        git('add', '-A', cwd=cls.web); git('-c', 'user.email=a@b', '-c', 'user.name=x', 'commit', '-qm', 'j', cwd=cls.web)
        cls.state = b / 'custom state dir'; cls.port = 19000 + os.getpid() % 900
        cls.proc = subprocess.Popen([sys.executable, str(SCRIPT), '--repo', str(cls.web), '--port', str(cls.port), '--no-browser', '--state-dir', str(cls.state)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        for _ in range(50):
            try: html = urllib.request.urlopen(f'http://127.0.0.1:{cls.port}/', timeout=2).read().decode(); break
            except OSError: time.sleep(.2)
        cls.tok = re.search(r'[A-Za-z0-9_-]{43}', html).group(0); cls.b = b
    @classmethod
    def tearDownClass(cls): cls.proc.send_signal(signal.SIGINT); cls.proc.wait(10); cls.proc.stdout.close(); cls.tmp.cleanup()
    def call(self, path, body=None, token=True):
        h = {'Origin': f'http://127.0.0.1:{self.port}'}
        if token: h['X-MS-Token'] = self.tok
        r = urllib.request.Request(f'http://127.0.0.1:{self.port}{path}', data=json.dumps(body).encode() if body is not None else None, headers=h)
        try:
            with urllib.request.urlopen(r, timeout=30) as x: return x.status, json.loads(x.read())
        except urllib.error.HTTPError as e: return e.code, json.loads(e.read())

    def test_state_dir_is_explicit(self): self.assertTrue((self.state / 'schema.json').exists()); self.assertFalse((self.web.parent / 'Command-Center-Sessions').exists())
    def test_projects_routes_need_token(self):
        self.assertEqual(self.call('/api/projects', token=False)[0], 403); self.assertEqual(self.call('/api/projects', {'action': 'detect'}, token=False)[0], 403)
        code, s = self.call('/api/projects'); self.assertEqual(code, 200); self.assertEqual(s['projects'][0]['id'], 'web-main'); self.assertEqual(s['state_dir'], str(self.state))
    def test_page_served_with_token_and_csp(self):
        r = urllib.request.urlopen(f'http://127.0.0.1:{self.port}/projects'); html = r.read().decode()
        self.assertIn('__TOKEN__' not in html, [True]); self.assertIn(self.tok, html); self.assertIn("default-src 'none'", r.headers['Content-Security-Policy'])
    def test_add_over_http_and_field_errors(self):
        p = mk_git(self.b / 'cosmos-http')
        code, r = self.call('/api/projects', {'action': 'add', 'path': str(p), 'confirmed': False}); self.assertEqual((code, r['field']), (400, 'confirmed'))
        code, r = self.call('/api/projects', {'action': 'add', 'path': str(p), 'confirmed': True, 'label': 'Cosmos'}); self.assertEqual(code, 200)
        code, s = self.call('/api/projects'); self.assertIn('Cosmos', [x['label'] for x in s['projects']])
        self.assertEqual(self.call('/api/projects', {'action': 'add', 'path': '', 'confirmed': True})[1]['field'], 'path')
    def test_ui_page_renders_without_errors(self):
        try: from playwright.sync_api import sync_playwright
        except ImportError: self.skipTest('playwright missing')
        import shutil
        with sync_playwright() as pw:
            b = pw.chromium.launch(headless=True, executable_path=shutil.which('chromium') or None, args=['--no-sandbox']); pg = b.new_page(viewport={'width': 390, 'height': 844}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(f'http://127.0.0.1:{self.port}/projects'); pg.wait_for_selector('#list .card')       # real page => real CSP (no unsafe-eval), so selectors not eval'd predicates
            self.assertTrue(pg.evaluate('() => document.documentElement.scrollWidth<=innerWidth && document.documentElement.scrollHeight<=innerHeight')); pg.click('#detect'); pg.wait_for_selector('#cands', state='visible'); b.close()
        self.assertEqual(errs, [])

if __name__ == '__main__': unittest.main(verbosity=2)
