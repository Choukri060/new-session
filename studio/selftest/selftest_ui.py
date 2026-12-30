#!/usr/bin/env python3
"""Clicks EVERY button of every view of MathSpace Studio in a real browser and reports what each one does.
Requires Playwright + Chromium (PC / Linux):  pip install playwright && python -m playwright install chromium
(Termux has no browser: there use selftest_api.py.)   Optional: MS_CHROMIUM=<path to chromium>.
Isolated instance only (synthetic repo, temp state, no agent CLI visible, no consent box ticked) -> nothing real is touched or sent.
  python selftest_ui.py [--script <Studio.py>] [--out dir] [--phone] [--max-per-view 60]
Per button status: OK_NETWORK (call succeeded) · OK_UI (screen changed) · REJECTED (server validation message, normal) ·
                   NO_EFFECT (nothing visible happened) · JS_ERROR · SERVER_ERROR (5xx) · DISABLED (skipped)"""
import argparse, hashlib, os, sys, time
from ms_selftest_lib import Instance, write_report
try:
    from playwright.sync_api import sync_playwright, Error as PWError
except ImportError:
    sys.exit('Playwright absent. Installez:  pip install playwright && python -m playwright install chromium   (ou utilisez selftest_api.py)')

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--script'); ap.add_argument('--out', default='selftest-report'); ap.add_argument('--phone', action='store_true'); ap.add_argument('--max-per-view', type=int, default=60)
    a = ap.parse_args(); rows = []
    with Instance(a.script) as inst, sync_playwright() as pw:
        exe = os.environ.get('MS_CHROMIUM'); b = pw.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe else pw.chromium.launch()
        ctx = b.new_context(viewport={'width': 412, 'height': 915} if a.phone else {'width': 1280, 'height': 800}, accept_downloads=True)
        page = ctx.new_page(); ev = {'js': [], 'net': [], 'dl': []}
        ctx.add_init_script("(()=>{window.__clip=0;try{const c=navigator.clipboard;if(c&&c.writeText){const o=c.writeText.bind(c);c.writeText=t=>{window.__clip++;return o(t).catch(()=>{})}}}catch(e){}})()")
        page.on('download', lambda d: ev['dl'].append(d.suggested_filename))
        ctx.on('page', lambda p: p.close() if p != page else None)                       # popups / target=_blank
        page.on('pageerror', lambda e: ev['js'].append(str(e)[:200])); page.on('dialog', lambda d: d.dismiss())
        page.on('console', lambda m: ev['js'].append('console: ' + m.text[:160]) if m.type == 'error' and 'status of' not in m.text else None)
        page.on('response', lambda r: ev['net'].append((r.request.method, r.status, r.url.replace(inst.base, ''))) if '/api/' in r.url or '/phone/' in r.url else None)
        def snap():
            state = page.evaluate("""()=>JSON.stringify([...document.querySelectorAll('input,textarea,select')].map(e=>e.type==='checkbox'?e.checked:e.value))+[...document.querySelectorAll('[data-pane],[data-view]')].map(e=>e.dataset.pane||e.dataset.view).join()+[...document.querySelectorAll('[hidden]')].length+'|'+(window.__clip||0)""")
            return hashlib.md5((page.inner_text('body') + state).encode()).hexdigest()
        def add(view, label, status, detail=''): rows.append({'name': f'[{view}] {label}', 'status': status, 'detail': detail})
        page.goto(inst.base + '/', wait_until='domcontentloaded'); page.wait_for_selector('#nav button'); page.wait_for_timeout(800)
        views = page.eval_on_selector_all('#nav button', 'els=>els.map(e=>e.dataset.id)')
        add('app', f'{len(views)} vues dans le menu', 'PASS', ', '.join(views))
        def click_all(view, scope_sel):
            page.goto(inst.base + '/', wait_until='domcontentloaded'); page.wait_for_selector('#nav button')
            if view != 'ALL_TOOLS': page.click(f'#nav button[data-id="{view}"]'); page.wait_for_timeout(600)
            n = page.locator(scope_sel + ' button').count(); seen = set()
            if n == 0: add(view, '(aucun bouton dans cette vue)', 'PASS', 'rien à cliquer')
            for i in range(min(n, a.max_per_view)):
                page.goto(inst.base + '/', wait_until='domcontentloaded'); page.wait_for_selector('#nav button')
                if view != 'ALL_TOOLS': page.click(f'#nav button[data-id="{view}"]'); page.wait_for_timeout(350)
                btns = page.locator(scope_sel + ' button')
                if i >= btns.count(): break
                bt = btns.nth(i); label = (bt.inner_text() or bt.get_attribute('title') or bt.get_attribute('aria-label') or f'#{i}').strip().replace('\n', ' ')[:50] or f'#{i}'
                import re as _re
                if _re.fullmatch(r'[A-Z]{1,3}\d{2}', label):
                    seen_ids = globals().setdefault('_ids', {}); seen_ids[view] = seen_ids.get(view, 0) + 1
                    if seen_ids[view] > 3: continue
                if not bt.is_visible(): add(view, label, 'DISABLED', 'non visible'); continue
                if not bt.is_enabled(): add(view, label, 'DISABLED', 'désactivé (attend une condition)'); continue
                key = (label, i)
                before = snap(); ev['js'].clear(); ev['net'].clear(); ev['dl'].clear()
                try: bt.click(timeout=3000)
                except PWError as e: add(view, label, 'NO_EFFECT', 'clic impossible: ' + str(e).splitlines()[0][:100]); continue
                page.wait_for_timeout(450)
                js = list(ev['js']); net = list(ev['net']); after = snap()
                if js: add(view, label, 'JS_ERROR', js[0])
                elif any(s >= 500 for _, s, _ in net): add(view, label, 'SERVER_ERROR', ' '.join(f'{m} {s} {u}' for m, s, u in net if s >= 500))
                elif any(400 <= s < 500 for _, s, _ in net) and not any(s < 400 and m == 'POST' for m, s, _ in net): add(view, label, 'REJECTED', ' '.join(f'{m} {s} {u}' for m, s, u in net if s >= 400)[:150] + ' | ' + page.evaluate("(document.querySelector('[role=status],#msg,.toast,.bad,.amber')||{}).innerText||''")[:100])
                elif any(m != 'GET' and s < 400 for m, s, _ in net): add(view, label, 'OK_NETWORK', ' '.join(f'{m} {u}' for m, s, u in net if m != 'GET')[:150])
                elif ev['dl']: add(view, label, 'OK_UI', 'téléchargement: ' + ev['dl'][0])
                elif after != before or net: add(view, label, 'OK_UI', 'écran modifié' if after != before else 'requête lue')
                else: add(view, label, 'NO_EFFECT', 'aucun changement visible ni requête')
        click_all('ALL_TOOLS', '#agents')
        for v in views: click_all(v, '#main')
        # Studio+ (iframe): its buttons live in a child frame
        page.goto(inst.base + '/', wait_until='domcontentloaded'); page.wait_for_selector('#nav button'); page.click('#nav button[data-id="Studio+"]'); page.wait_for_selector('#splus'); fr = page.frame_locator('#splus'); fr.locator('button').first.wait_for(timeout=10000)
        for i in range(fr.locator('button').count()):
            page.goto(inst.base + '/'); page.click('#nav button[data-id="Studio+"]'); page.wait_for_selector('#splus'); fr = page.frame_locator('#splus'); fr.locator('button').first.wait_for(timeout=10000)
            bt = fr.locator('button').nth(i); label = (bt.inner_text() or f'#{i}').strip()[:50]
            if not bt.is_enabled(): add('Studio+', label, 'DISABLED', 'désactivé (attend une condition)'); continue
            ev['js'].clear(); ev['net'].clear(); bt.click(); page.wait_for_timeout(900); js = list(ev['js']); net = list(ev['net'])
            if js: add('Studio+', label, 'JS_ERROR', js[0])
            elif any(s >= 500 for _, s, _ in net): add('Studio+', label, 'SERVER_ERROR', str(net))
            elif any(400 <= s < 500 for _, s, _ in net): add('Studio+', label, 'REJECTED', str([n for n in net if n[1] >= 400])[:150])
            elif net: add('Studio+', label, 'OK_NETWORK' if any(m != 'GET' for m, _, _ in net) else 'OK_UI', str(net)[:120])
            else: add('Studio+', label, 'NO_EFFECT', 'aucune requête')
        page.goto(inst.base + '/projects'); page.wait_for_timeout(500)
        for sel in ('#reload', '#detect'):
            ev['js'].clear(); page.click(sel); page.wait_for_timeout(900); add('/projects', sel, 'JS_ERROR' if ev['js'] else 'OK_UI', ev['js'][0] if ev['js'] else '')
        b.close(); alive = inst.proc.poll() is None; add('app', 'serveur vivant à la fin', 'PASS' if alive else 'FAIL')
    counts = write_report(rows, a.out, 'ui-report' + ('-phone' if a.phone else ''), 'MathSpace Studio — clic automatique sur chaque bouton')
    for r in rows:
        if r['status'] in ('JS_ERROR', 'SERVER_ERROR', 'FAIL', 'NO_EFFECT'): print(r['status'], r['name'], '-', r['detail'][:140])
    print('RÉSUMÉ', counts, '→', a.out); sys.exit(1 if counts.get('JS_ERROR') or counts.get('SERVER_ERROR') or counts.get('FAIL') else 0)
main()
