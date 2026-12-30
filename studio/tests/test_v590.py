"""V5.9.0 tests — write sessions confined to isolated worktrees; protected-branch guard. Fake codex stub."""
import importlib.util, json, os, pathlib, subprocess, tempfile, time, unittest

HERE = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = pathlib.Path(os.environ['MS_SCRIPT']) if os.environ.get('MS_SCRIPT') else sorted(HERE.glob('MathSpace-AI-Command-Center-V*.py'))[-1]
def load():
    spec = importlib.util.spec_from_file_location('mscc59', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def git(*a, cwd=None): return subprocess.run(['git', *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()

@unittest.skipIf(os.name == 'nt', 'POSIX shell stub')
class Lease(unittest.TestCase):
    def setUp(self):
        from tests.test_v520 import fake_repo
        self.tmp = tempfile.TemporaryDirectory(); self.m = load(); self.repo = fake_repo(self.tmp.name).resolve()
        git('branch', '-M', 'main', cwd=self.repo)
        self.m.ROOT = self.repo; self.m.BASE = self.repo.parent; self.m.JOBDIR = pathlib.Path(self.tmp.name) / 'state'; self.m.JOBDIR.mkdir()
        b = pathlib.Path(self.tmp.name) / 'bin'; b.mkdir(); c = b / 'codex'
        c.write_text('#!/bin/sh\ncat >/dev/null\npwd > "$MS_PWD_OUT"\necho changed > touched.txt\nexit 0\n'); c.chmod(0o755)
        self.old = dict(os.environ); os.environ['PATH'] = str(b) + os.pathsep + os.environ['PATH']; os.environ['MS_PWD_OUT'] = str(pathlib.Path(self.tmp.name) / 'pwd.txt')
    def tearDown(self): os.environ.clear(); os.environ.update(self.old); self.tmp.cleanup()
    def job(self, **k):
        r = self.m.new_job({'agent': 'codex', 'prompt': 'x', 'consent': True, 'mode': 'workspace-write', 'write_ok': True, 'task': 'T01', **k})
        for _ in range(100):
            if self.m.get_job(r['id'])['status'] != 'running': break
            time.sleep(.1)
        return self.m.get_job(r['id'])

    def test_write_on_main_refused_without_lease(self):
        with self.assertRaises(ValueError) as c: self.job()
        self.assertIn('branche protégée', str(c.exception)); self.assertFalse((self.repo / 'touched.txt').exists())

    def test_write_with_lease_runs_in_worktree_and_main_untouched(self):
        l = self.m.iso_action({'action': 'create', 'task': 'U01', 'confirmed': True})['lease']
        head = git('rev-parse', 'HEAD', cwd=self.repo)
        j = self.job(lease=l['id']); self.assertEqual(j['lease'], l['id']); self.assertEqual(j['project'], l['path']); self.assertEqual(j['status'], 'finished')
        self.assertEqual(pathlib.Path(os.environ['MS_PWD_OUT']).read_text().strip(), l['path'])
        self.assertTrue((pathlib.Path(l['path']) / 'touched.txt').exists()); self.assertFalse((self.repo / 'touched.txt').exists())
        self.assertEqual((git('rev-parse', 'HEAD', cwd=self.repo), git('status', '--porcelain', cwd=self.repo)), (head, ''))
        self.assertTrue(self.m.iso_action({'action': 'check', 'id': l['id']})['dirty'])            # work visible for review, not lost

    def test_bad_or_released_lease_refused(self):
        with self.assertRaises(ValueError): self.job(lease='iso-nope')
        l = self.m.iso_action({'action': 'create', 'task': 'U01', 'confirmed': True})['lease']
        self.m.iso_action({'action': 'release', 'id': l['id'], 'confirmed': True})
        with self.assertRaises(ValueError): self.job(lease=l['id'])
        with self.assertRaises(ValueError): self.m.new_job({'agent': 'codex', 'prompt': 'x', 'consent': True, 'mode': 'read-only', 'lease': l['id']})

    def test_read_only_unchanged(self):
        j = self.m.new_job({'agent': 'codex', 'prompt': 'x', 'consent': True, 'mode': 'read-only'})
        for _ in range(100):
            if self.m.get_job(j['id'])['status'] != 'running': break
            time.sleep(.1)
        self.assertEqual(self.m.get_job(j['id'])['project'], str(self.repo))
