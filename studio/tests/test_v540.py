"""V5.4.0 tests — MS-08 CONT cycle + mission JSON exchange. Synthetic only; fake CLI stub, no provider contacted."""
import importlib.util, json, os, pathlib, stat, subprocess, sys, tempfile, time, unittest

HERE = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = pathlib.Path(os.environ['MS_SCRIPT']) if os.environ.get('MS_SCRIPT') else sorted(HERE.glob('MathSpace-AI-Command-Center-V*.py'))[-1]
def load():
    spec = importlib.util.spec_from_file_location('mscc54', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def git(*a, cwd=None): return subprocess.run(['git', *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()

@unittest.skipIf(os.name == 'nt', 'POSIX shell stub')
class Cont(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); b = pathlib.Path(self.tmp.name).resolve(); self.m = load()
        web = b / 'MathSpace' / 'mathspace-next'; web.mkdir(parents=True); git('init', '-q', cwd=web); (web / 'index.html').write_text('<html/>')
        git('add', '-A', cwd=web); git('-c', 'user.email=a@b', '-c', 'user.name=x', 'commit', '-qm', 'i', cwd=web)
        (web / 'docs/mathspace-control/tasks').mkdir(parents=True)
        self.m.ROOT = web; self.m.BASE = web.parent; self.m.JOBDIR = b / 'state'; self.m.JOBDIR.mkdir(); self.b = b
        self.oldpath = os.environ['PATH']
    def tearDown(self): os.environ['PATH'] = self.oldpath; self.tmp.cleanup()
    def stub(self, body='cat >/dev/null; echo "audit ok"; exit 0'):
        d = self.b / 'bin'; d.mkdir(exist_ok=True); c = d / 'claude'; c.write_text('#!/bin/sh\n' + body + '\n'); c.chmod(0o755)
        os.environ['PATH'] = str(d) + os.pathsep + self.oldpath
    def act(self, **k): return self.m.coord_action(k)

    def test_cont_no_agent_reports_blocked_without_inventing(self):
        os.environ['PATH'] = str(self.b)  # no CLI at all; git absent is fine
        r = self.act(action='cont')
        self.assertIsNone(r['next']); self.assertTrue(r['blocked'])
        self.assertTrue(any('CLI' in x['reason'] for x in r['blocked']))

    def test_cont_plan_is_dry_run_and_skips_blocked_lanes(self):
        self.stub(); r = self.act(action='cont')
        self.assertTrue(r['next']); self.assertEqual(r['mission']['schema'], self.m.MISSION_SCHEMA)
        self.assertIn('claude', r['agents']); self.assertTrue(r['can_start'])
        self.assertEqual(list((self.m.JOBDIR).glob('*/job.json')), [])               # nothing started
        st = self.m.coord_state(); t = next(x for x in st['tasks'] if x['id'] == r['next'])
        self.assertTrue(t['ready']); self.assertFalse(t['status'].startswith('BLOCKED'))
        self.assertNotIn('prompt', json.dumps(r['mission']))                            # exchange JSON carries no prompt text

    def test_cont_start_needs_consent_and_agent_then_review_required(self):
        self.stub(); nid = self.act(action='cont')['next']
        with self.assertRaises(ValueError): self.act(action='cont', start=True, agent='claude')           # no consent
        with self.assertRaises(ValueError): self.act(action='cont', start=True, consent=True, agent='nope')
        r = self.act(action='cont', start=True, consent=True, agent='claude')
        jid = r['id'] if 'id' in r else r.get('job', {}).get('id')
        self.assertTrue(jid)
        for _ in range(100):
            if self.m.get_job(jid)['status'] != 'running': break
            time.sleep(.1)
        t = next(x for x in self.m.coord_state()['tasks'] if x['id'] == nid)
        self.assertEqual(t['status'], 'REVIEW_REQUIRED')                                  # never auto-VERIFIED
        self.assertNotEqual(self.act(action='cont').get('next'), nid)                      # CONT moves to the next one
        e = self.act(action='export', id=nid, include_output=True)
        self.assertIn('audit ok', e['output_tail_local_only']); self.assertNotIn('output_tail_local_only', self.act(action='export', id=nid))

    def test_import_is_proposal_only_and_validated(self):
        self.stub(); nid = self.act(action='cont')['next']; ok = {'schema': self.m.MISSION_SCHEMA, 'id': nid, 'proposed_status': 'VERIFIED', 'note': 'ras', 'from': 'chatgpt'}
        for bad, field in (({**ok, 'schema': 'x'}, 'payload'), ({**ok, 'id': 'ZZ9'}, 'payload'), ({**ok, 'proposed_status': 'DONE'}, 'payload'),
                           ({**ok, 'note': 'token = ghp_' + 'a' * 30}, 'payload'), ({**ok, 'note': 'x' * 3001}, 'payload')):
            with self.assertRaises(self.m.FieldError): self.act(action='import', id=nid, confirmed=True, payload=bad)
        with self.assertRaises(self.m.FieldError): self.act(action='import', id=nid, payload=ok)               # unconfirmed
        with self.assertRaises(self.m.FieldError): self.act(action='import', id=nid, confirmed=True, payload='{bad')
        before = next(x for x in self.m.coord_state()['tasks'] if x['id'] == nid)['status']
        self.act(action='import', id=nid, confirmed=True, payload=json.dumps(ok))
        after = next(x for x in self.m.coord_state()['tasks'] if x['id'] == nid)['status']
        self.assertEqual(before, after); self.assertNotEqual(after, 'VERIFIED')
        self.assertEqual(self.act(action='export', id=nid)['imports'][-1]['proposed_status'], 'VERIFIED')
        self.assertEqual(self.m.coord_read()['schema'], 1)                                 # registry still valid for V5.2/5.3
