"""V5.5.0 tests — MS-09 isolation. Synthetic git repos in temp dirs; nothing is ever pushed."""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile, unittest

HERE = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = pathlib.Path(os.environ['MS_SCRIPT']) if os.environ.get('MS_SCRIPT') else sorted(HERE.glob('MathSpace-AI-Command-Center-V*.py'))[-1]
def load():
    spec = importlib.util.spec_from_file_location('mscc55', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def git(*a, cwd=None): return subprocess.run(['git', *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()

class Iso(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); b = pathlib.Path(self.tmp.name).resolve(); self.m = load()
        web = b / 'MathSpace' / 'mathspace-next'; web.mkdir(parents=True); git('init', '-q', '-b', 'main', cwd=web)
        (web / 'content').mkdir(); (web / 'content/a.txt').write_text('x'); (web / 'index.html').write_text('<html/>')
        git('add', '-A', cwd=web); git('-c', 'user.email=a@b', '-c', 'user.name=x', 'commit', '-qm', 'i', cwd=web)
        self.m.ROOT = web; self.m.BASE = web.parent; self.m.JOBDIR = b / 'state'; self.m.JOBDIR.mkdir(); self.web = web; self.b = b
    def tearDown(self): self.tmp.cleanup()
    def a(self, **k): return self.m.iso_action(k)

    def test_plan_creates_nothing_and_create_needs_confirmation(self):
        r = self.a(action='plan', task='C01'); self.assertTrue(r['can_create']); self.assertFalse((self.m.JOBDIR / 'worktrees').exists())
        with self.assertRaises(self.m.FieldError) as c: self.a(action='create', task='C01')
        self.assertEqual(c.exception.field, 'confirmed')
        self.assertEqual(git('worktree', 'list', '--porcelain', cwd=self.web).count('worktree '), 1)

    def test_create_is_outside_repo_on_new_branch_main_untouched(self):
        head = git('rev-parse', 'HEAD', cwd=self.web); br0 = git('rev-parse', '--abbrev-ref', 'HEAD', cwd=self.web)
        l = self.a(action='create', task='C01', confirmed=True)['lease']; p = pathlib.Path(l['path'])
        self.assertTrue((p / 'content/a.txt').is_file()); self.assertFalse(p.is_relative_to(self.web))
        self.assertTrue(l['branch'].startswith('studio/c01-')); self.assertEqual(git('rev-parse', '--abbrev-ref', 'HEAD', cwd=p), l['branch'])
        self.assertEqual((git('rev-parse', 'HEAD', cwd=self.web), git('rev-parse', '--abbrev-ref', 'HEAD', cwd=self.web)), (head, br0))
        self.assertEqual(git('status', '--porcelain', cwd=self.web), ''); self.assertEqual(git('remote', cwd=self.web), '')
        self.assertEqual(l['dirty'], False); self.assertEqual(l['commits_ahead'], 0)

    def test_scope_conflicts_blocked_until_released(self):
        l = self.a(action='create', task='C01', confirmed=True)['lease']          # content/1APIC/ + manifest + docs
        self.assertFalse(self.a(action='plan', task='C02')['can_create'])         # shares content/manifest.js
        with self.assertRaises(self.m.FieldError): self.a(action='create', task='C02', confirmed=True)
        ok = self.a(action='plan', task='C02', scope=['docs/other'])              # disjoint explicit scope
        self.assertTrue(ok['can_create'])
        self.a(action='release', id=l['id'], confirmed=True)
        self.assertTrue(self.a(action='plan', task='C02')['can_create'])

    def test_release_refuses_dirty_keeps_branch_never_deletes_work(self):
        l = self.a(action='create', task='U01', confirmed=True)['lease']; p = pathlib.Path(l['path']); (p / 'new.txt').write_text('wip')
        with self.assertRaises(self.m.FieldError): self.a(action='release', id=l['id'], confirmed=True)
        self.assertTrue((p / 'new.txt').exists())
        git('add', '-A', cwd=p); git('-c', 'user.email=a@b', '-c', 'user.name=x', 'commit', '-qm', 'w', cwd=p)
        self.assertEqual(self.a(action='check', id=l['id'])['commits_ahead'], 1)
        with self.assertRaises(self.m.FieldError): self.a(action='release', id=l['id'])           # unconfirmed
        self.a(action='release', id=l['id'], confirmed=True)
        self.assertFalse(p.exists()); self.assertIn(l['branch'], git('branch', '--list', cwd=self.web))   # branch + commit kept
        with self.assertRaises(self.m.FieldError): self.a(action='release', id=l['id'], confirmed=True)  # already released

    def test_bad_inputs(self):
        for kw in ({'task': 'ZZ'}, {'task': 'C01', 'project': 'nope'}, {'task': 'C01', 'scope': ['../x', '/etc']}):
            with self.assertRaises(self.m.FieldError): self.a(action='plan', **kw)
        with self.assertRaises(ValueError): self.a(action='bogus')
        self.assertEqual(self.m.iso_norm(['content/1APIC/', 'content/manifest.js (append only, serialized)', 'C:/x', 'a/../b']), ['content/1APIC', 'content/manifest.js'])
        self.assertEqual(self.a(action='list')['leases'], [])

    def test_non_repo_project_refused_and_registry_corruption_not_overwritten(self):
        d = self.b / 'plain'; d.mkdir(); self.m.projects_action({'action': 'add', 'path': str(d), 'confirmed': True, 'label': 'p'})
        pid = [r['id'] for r in self.m.projects_state()['projects'] if r['path'] == str(d)][0]
        with self.assertRaises(self.m.FieldError): self.a(action='plan', task='C01', project=pid)
        (self.m.JOBDIR / 'isolation-v55.json').write_text('{bad')
        with self.assertRaises(ValueError): self.a(action='plan', task='C01')
        self.assertEqual((self.m.JOBDIR / 'isolation-v55.json').read_text(), '{bad')

class Http(unittest.TestCase):
    def test_route_requires_token(self):
        import urllib.request, urllib.error, time, re
        tmp = tempfile.TemporaryDirectory(); from tests.test_v520 import fake_repo
        repo = fake_repo(tmp.name); port = 19000 + os.getpid() % 900
        proc = subprocess.Popen([sys.executable, str(SCRIPT), '--repo', str(repo), '--port', str(port), '--no-browser', '--state-dir', str(pathlib.Path(tmp.name) / 'st')], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            for _ in range(60):
                try: html = urllib.request.urlopen(f'http://127.0.0.1:{port}/projects', timeout=1).read().decode(); break
                except OSError: time.sleep(.2)
            tok = re.search(r"[A-Za-z0-9_-]{43}", html).group(0)
            with self.assertRaises(urllib.error.HTTPError) as c: urllib.request.urlopen(f'http://127.0.0.1:{port}/api/isolation', timeout=3)
            self.assertEqual(c.exception.code, 403)
            r = urllib.request.Request(f'http://127.0.0.1:{port}/api/isolation', headers={'X-MS-Token': tok})
            self.assertEqual(json.load(urllib.request.urlopen(r, timeout=3))['leases'], [])
        finally: proc.terminate(); proc.wait(5); tmp.cleanup()
