"""V5.7.0 tests — MS-10 agent status. Fake CLI stubs only; no provider is contacted."""
import importlib.util, json, os, pathlib, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

HERE = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = pathlib.Path(os.environ['MS_SCRIPT']) if os.environ.get('MS_SCRIPT') else sorted(HERE.glob('MathSpace-AI-Command-Center-V*.py'))[-1]
def load():
    spec = importlib.util.spec_from_file_location('mscc57', SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

@unittest.skipIf(os.name == 'nt', 'POSIX shell stubs')
class Agents(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); b = pathlib.Path(self.tmp.name).resolve(); self.m = load()
        self.m.ROOT = b / 'web'; self.m.ROOT.mkdir(); self.m.BASE = b; self.m.JOBDIR = b / 'state'; self.m.JOBDIR.mkdir()
        self.bin = b / 'bin'; self.bin.mkdir(); self.old = dict(os.environ); os.environ['PATH'] = str(self.bin)
        for k in ('MATHSPACE_OPENAI_API_KEY', 'OPENAI_API_KEY', 'MATHSPACE_OPENAI_MODEL'): os.environ.pop(k, None)
    def tearDown(self): os.environ.clear(); os.environ.update(self.old); self.tmp.cleanup()
    def cli(self, name, body, version='1.2.3'):
        c = self.bin / name; c.write_text(f'#!/bin/sh\nif [ "$1" = "--version" ]; then echo "{name} {version}"; exit 0; fi\n{body}\n'); c.chmod(0o755)
    def row(self, a): return next(r for r in self.m.agents_state()['agents'] if r['agent'] == a)

    def test_absent_installed_and_nothing_simulated(self):
        self.assertEqual(self.row('claude')['status'], 'ABSENT')
        self.cli('claude', 'cat >/dev/null; echo OK')
        r = self.row('claude'); self.assertEqual(r['status'], 'INSTALLED'); self.assertIn('NON prouvée', r['detail']); self.assertEqual(r['version'], 'claude 1.2.3')
        self.assertEqual(self.row('chatgpt')['status'], 'LINK_ONLY')

    def test_probe_requires_consent_and_marks_connected_only_after_success(self):
        self.cli('claude', 'cat >/dev/null; echo OK')
        with self.assertRaises(self.m.FieldError): self.m.agents_action({'action': 'probe', 'agent': 'claude'})
        with self.assertRaises(self.m.FieldError): self.m.agents_action({'action': 'probe', 'agent': 'ollama', 'consent': True})
        self.assertEqual(self.row('claude')['status'], 'INSTALLED')                      # still unproven
        self.m.agents_action({'action': 'probe', 'agent': 'claude', 'consent': True})
        r = self.row('claude'); self.assertEqual(r['status'], 'CONNECTED'); self.assertTrue(r['probe']['at'])

    def test_probe_auth_failure_and_other_failure(self):
        self.cli('codex', 'cat >/dev/null; echo "Error 401 Unauthorized: please log in" >&2; exit 1')
        self.m.agents_action({'action': 'probe', 'agent': 'codex', 'consent': True}); self.assertEqual(self.row('codex')['status'], 'AUTH_REQUIRED')
        self.cli('opencode', 'echo "something odd"; exit 3')
        self.m.agents_action({'action': 'probe', 'agent': 'opencode', 'consent': True}); self.assertEqual(self.row('opencode')['status'], 'FAILED')
        self.cli('claude', 'cat >/dev/null; echo "all good"; exit 0')                    # exit 0 but no "OK" → not connected
        self.m.agents_action({'action': 'probe', 'agent': 'claude', 'consent': True}); self.assertEqual(self.row('claude')['status'], 'FAILED')

    def test_broken_cli_and_corrupt_registry_not_overwritten(self):
        c = self.bin / 'claude'; c.write_text('#!/bin/sh\nexit 2\n'); c.chmod(0o755); self.assertEqual(self.row('claude')['status'], 'BROKEN')
        (self.m.JOBDIR / 'agents-v57.json').write_text('{bad')
        with self.assertRaises(ValueError): self.m.agents_state()
        self.assertEqual((self.m.JOBDIR / 'agents-v57.json').read_text(), '{bad')

    def test_chatgpt_api_flag_and_ollama_qwen(self):
        os.environ['MATHSPACE_OPENAI_API_KEY'] = 'x'; os.environ['MATHSPACE_OPENAI_MODEL'] = 'm'
        r = self.row('chatgpt'); self.assertEqual(r['status'], 'API_CONFIGURED_UNTESTED'); self.assertNotIn('"x"', json.dumps(r))
        class H(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                b = json.dumps({'models': [{'name': 'qwen2.5:3b'}, {'name': 'llama3'}]}).encode(); self.send_response(200); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
        try: srv = HTTPServer(('127.0.0.1', 11434), H)
        except OSError: self.skipTest('port 11434 busy')
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            self.assertEqual(self.row('ollama')['status'], 'RUNNING'); q = self.row('qwen'); self.assertEqual((q['status'], q['models']), ('MODEL_PRESENT', ['qwen2.5:3b']))
        finally: srv.shutdown(); srv.server_close()
        self.assertEqual(self.row('qwen')['status'], 'NEEDS_OLLAMA')
