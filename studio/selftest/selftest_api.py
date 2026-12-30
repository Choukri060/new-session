#!/usr/bin/env python3
"""Auto-test of every HTTP route of MathSpace Studio (stdlib only: runs in Termux/Windows/Linux).
Starts its OWN isolated instance (synthetic repo + temp state, no agent CLI visible). Never touches real data.
  python selftest_api.py [--script <Studio.py>] [--out report-dir]
Status: PASS = works; REJECTED = validation message returned (normal for empty/invalid input); FAIL = 5xx / invalid JSON / crash."""
import argparse, json, sys, time, urllib.request, urllib.error
from ms_selftest_lib import Instance, write_report

GET_JSON = ['/api/state', '/api/jobs', '/api/queue', '/api/captures', '/api/commands', '/api/workflows', '/api/skills', '/api/skill-audit', '/api/coordination',
            '/api/acceptance', '/api/projects', '/api/android-candidates', '/api/isolation', '/api/preview', '/api/agents', '/api/scan', '/api/sync',
            '/api/development', '/api/orchestration', '/api/conversations', '/api/terminal', '/api/thread', '/api/job']
POSTS = [('/api/coordination', {'action': 'cont'}), ('/api/coordination', {'action': 'prepare', 'id': 'C01'}), ('/api/coordination', {'action': 'export', 'id': 'C01'}),
         ('/api/coordination', {'action': 'nope'}), ('/api/acceptance', {'action': 'list'}), ('/api/projects', {'action': 'detect'}), ('/api/projects', {'action': 'add'}),
         ('/api/isolation', {'action': 'list'}), ('/api/isolation', {'action': 'plan', 'task': 'C01'}), ('/api/preview', {'action': 'list'}), ('/api/preview', {'action': 'start', 'project': 'x'}),
         ('/api/agents', {'action': 'list'}), ('/api/agents', {'action': 'probe', 'agent': 'claude'}), ('/api/development', {'action': 'list'}), ('/api/orchestration', {'action': 'list'}),
         ('/api/conversations', {'action': 'list'}), ('/api/terminal', {'action': 'list'}), ('/api/sync', {'action': 'status'}), ('/api/scan', {'action': 'list'}),
         ('/api/scan', {'action': 'upload'}), ('/api/queue', {'action': 'list'}), ('/api/workflows', {'action': 'list'}), ('/api/refresh', {}), ('/api/preferences', {}),
         ('/api/registry', {}), ('/api/android-config', {}), ('/api/skill-draft', {}), ('/api/skill-review', {}), ('/api/launch', {}), ('/api/captures', {}), ('/api/commands', {}), ('/api/job', {})]

def call(inst, method, path, body=None, token=True, host=None, origin=True):
    h = {}
    if token: h['X-MS-Token'] = inst.token
    if host: h['Host'] = host
    data = None
    if body is not None:
        data = json.dumps(body).encode(); h['Content-Type'] = 'application/json'
        if origin: h['Origin'] = inst.base
    r = urllib.request.Request(inst.base + path, data=data, headers=h, method=method); t = time.time()
    try:
        with urllib.request.urlopen(r, timeout=40) as x: return x.status, x.read(), dict(x.headers), time.time() - t
    except urllib.error.HTTPError as e: return e.code, e.read(), dict(e.headers), time.time() - t
    except Exception as e: return 0, str(e).encode(), {}, time.time() - t

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--script'); ap.add_argument('--out', default='selftest-report'); a = ap.parse_args(); rows = []
    def add(name, status, detail='', ms=None): rows.append({'name': name, 'status': status, 'detail': detail, 'ms': round(ms * 1000) if ms else None})
    with Instance(a.script) as inst:
        for p in ('/', '/studio', '/projects'):
            c, b, h, dt = call(inst, 'GET', p, token=False); t = b.decode(errors='replace')
            ok = c == 200 and 'text/html' in h.get('Content-Type', '') and '__TOKEN__' not in t and 'Content-Security-Policy' in h
            add(f'PAGE {p}', 'PASS' if ok else 'FAIL', f'HTTP {c}', dt)
        for p in GET_JSON:
            c, b, h, dt = call(inst, 'GET', p + ('?id=x' if p in ('/api/job', '/api/thread') else ''))
            try: j = json.loads(b); jok = True
            except ValueError: j, jok = None, False
            if c == 200 and jok: add('GET ' + p, 'PASS', 'JSON', dt)
            elif c in (400, 404) and jok and 'error' in j: add('GET ' + p, 'REJECTED', f"HTTP {c}: {j['error'][:100]}", dt)
            else: add('GET ' + p, 'FAIL', f'HTTP {c} {b[:120]!r}', dt)
            c2 = call(inst, 'GET', p, token=False)[0]
            add('AUTH GET ' + p + ' sans jeton', 'PASS' if c2 == 403 else 'FAIL', f'HTTP {c2} (403 attendu)')
        for p, body in POSTS:
            name = f"POST {p} {json.dumps(body, ensure_ascii=False)}"; c, b, h, dt = call(inst, 'POST', p, body)
            try: j = json.loads(b); jok = True
            except ValueError: j, jok = None, False
            if c == 200 and jok: add(name, 'PASS', str(j)[:100], dt)
            elif c in (400, 404, 409) and jok and 'error' in j: add(name, 'REJECTED', f"HTTP {c}: {j['error'][:110]}", dt)
            else: add(name, 'FAIL', f'HTTP {c} {b[:140]!r}', dt)
            c2 = call(inst, 'POST', p, body, token=False)[0]
            if c2 != 403: add('AUTH ' + name + ' sans jeton', 'FAIL', f'HTTP {c2} (403 attendu)')
        c = call(inst, 'GET', '/api/state', host='evil.example:80')[0]; add('Host étranger refusé', 'PASS' if c == 403 else 'FAIL', f'HTTP {c}')
        c = call(inst, 'POST', '/api/coordination', {'action': 'cont'}, origin=False)[0]; add('POST sans Origin refusé', 'PASS' if c == 403 else 'FAIL', f'HTTP {c}')
        c = call(inst, 'GET', '/capture/' + 'a' * 32 + '-web.png', token=False)[0]; add('capture sans jeton refusée', 'PASS' if c == 403 else 'FAIL', f'HTTP {c}')
        add('Serveur toujours vivant après tout', 'PASS' if inst.proc.poll() is None and call(inst, 'GET', '/api/state')[0] == 200 else 'FAIL')
    counts = write_report(rows, a.out, 'api-report', 'MathSpace Studio — auto-test API')
    for r in rows:
        if r['status'] == 'FAIL': print('FAIL', r['name'], r['detail'])
    print('RÉSUMÉ', counts, '→', a.out + '/api-report.md'); sys.exit(1 if counts.get('FAIL') else 0)
main()
