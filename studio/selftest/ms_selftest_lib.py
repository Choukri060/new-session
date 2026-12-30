"""Shared helpers: start an ISOLATED Studio instance (synthetic repo, temp state dir, NO agent CLIs on PATH).
Nothing here touches your real MathSpace data and no provider can be contacted."""
import json, os, pathlib, re, shutil, socket, subprocess, sys, tempfile, time, urllib.request

def find_script(arg=None):
    if arg: return pathlib.Path(arg).resolve()
    here = pathlib.Path(__file__).resolve().parent
    bases = [here.parent, here.parent.parent]
    try: bases.append(pathlib.Path.cwd())          # cwd may no longer exist (deleted folder): never fatal
    except OSError: pass
    for base in bases:
        c = sorted(base.glob('MathSpace-AI-Command-Center-V*.py'), key=lambda p: [int(x) for x in re.findall(r'\d+', p.stem)])
        if c: return c[-1]
    raise SystemExit('MathSpace-AI-Command-Center-V*.py introuvable: utilisez --script <chemin>')

def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

def make_fixture(root):
    repo = pathlib.Path(root) / 'MathSpace' / 'mathspace-next'
    (repo / 'docs/mathspace-control/tasks').mkdir(parents=True); (repo / 'docs/mathspace-control/goals').mkdir(parents=True)
    (repo / 'index.html').write_text('<!doctype html><title>demo</title><h1>demo</h1>')
    (repo / 'docs/mathspace-control/tasks/T01.json').write_text(json.dumps({'id': 'T01', 'goal': 'G01', 'title': 'Tâche de test', 'state': 'open', 'checks': [{'label': 'a'}], 'files': []}))
    (repo / 'docs/mathspace-control/goals/G01.json').write_text(json.dumps({'id': 'G01', 'title': 'Objectif de test', 'state': 'open'}))
    git = shutil.which('git')
    if git:
        for a in (['init', '-q'], ['add', '-A'], ['-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'init']):
            subprocess.run([git, *a], cwd=repo, capture_output=True)
    return repo

class Instance:
    def __init__(self, script=None, port=None):
        self.script = find_script(script); self.port = port or free_port(); self.tmp = tempfile.TemporaryDirectory(prefix='ms-selftest-')
        self.repo = make_fixture(self.tmp.name); self.proc = None; self.token = None; self.base = f'http://127.0.0.1:{self.port}'
    def start(self):
        dirs = {str(pathlib.Path(sys.executable).parent)}
        for tool in ('git',):
            p = shutil.which(tool)
            if p: dirs.add(str(pathlib.Path(p).parent))
        # restricted PATH: only python + git (their folders may hold other tools; agent CLIs are checked below)
        env = {k: v for k, v in os.environ.items() if not k.startswith(('MATHSPACE_OPENAI', 'OPENAI', 'ANTHROPIC'))}
        shim = pathlib.Path(self.tmp.name) / 'bin'; shim.mkdir()
        for tool in ('python3', 'python', 'git'):
            p = shutil.which(tool)
            if p: os.symlink(p, shim / tool) if not (shim / tool).exists() else None
        env['PATH'] = str(shim)            # ONLY python + git: claude/codex/opencode/ollama are invisible
        env['PYTHONUTF8'] = '1'
        self.proc = subprocess.Popen([sys.executable, str(self.script), '--repo', str(self.repo), '--port', str(self.port), '--no-browser', '--state-dir', str(pathlib.Path(self.tmp.name) / 'state')],
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
        for _ in range(100):
            try:
                html = urllib.request.urlopen(self.base + '/projects', timeout=1).read().decode()
                self.token = re.search(r'[A-Za-z0-9_-]{43}', html).group(0); return self
            except OSError: time.sleep(.2)
        out = self.proc.stdout.read(2000).decode(errors='replace') if self.proc.poll() is not None else ''
        raise SystemExit('Le serveur de test n’a pas démarré. ' + out)
    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try: self.proc.wait(5)
            except subprocess.TimeoutExpired: self.proc.kill()
        self.tmp.cleanup()
    def __enter__(self): return self.start()
    def __exit__(self, *a): self.stop()

def write_report(rows, out_dir, name, title):
    out = pathlib.Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / f'{name}.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')
    counts = {}
    for r in rows: counts[r['status']] = counts.get(r['status'], 0) + 1
    md = [f'# {title}', '', 'Résumé: ' + ', '.join(f'{k}={v}' for k, v in sorted(counts.items())), '', '| Statut | Élément | Détail |', '|---|---|---|']
    for r in rows: md.append(f"| {r['status']} | {r['name']} | {str(r.get('detail',''))[:160].replace('|','/')} |")
    (out / f'{name}.md').write_text('\n'.join(md), encoding='utf-8'); return counts
