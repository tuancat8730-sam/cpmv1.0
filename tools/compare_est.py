"""Compare rendered pages against crawled CPM 1.0 pages in raw.sqlite.
Env: LIKE='/systems/system-detail/overview/%' N=50 (sample size) SHOW=3 (diffs to print)."""
import os, re, html, difflib, sqlite3, random
from django.test import Client
from django.contrib.auth.models import User
c = Client(); c.force_login(User.objects.get(username='tester'))
db = sqlite3.connect('/home/user/cpm_data/raw.sqlite')
urls = [u for u, in db.execute('select url from pages where url like ?', (os.environ['LIKE'],))]
random.seed(1); random.shuffle(urls)
N = int(os.environ.get('N', 50)); SHOW = int(os.environ.get('SHOW', 3))
def text(h):
    h = re.sub(r'<(script|style|head)[^>]*>.*?</\1>', '', h, flags=re.S)
    h = re.sub(r'<!--.*?-->', '', h, flags=re.S)
    h = re.sub(r'<[^>]+>', '\n', h)
    return [l for l in (re.sub(r'\s+', ' ', html.unescape(x)).strip() for x in h.split('\n')) if l and 'NO LONGER IN USE' not in l and 'READ ONLY' not in l and 'edits will be lost' not in l]
PL={"Small Radius Heads (E only)","Mechanical","Residential Crew","Commercial Crew","Service","System Show","Overtime or Other Labour"}
tot = 0; perfect = 0; shown = 0
for u in urls[:N]:
    orig = db.execute('select html from pages where url=?', (u,)).fetchone()[0]
    a = text(orig)
    a = [x for x in a if x not in ('Trevor James',)]
    r = c.get(u)
    b = [x for x in text(r.content.decode('utf-8', 'replace')) if x != 'tester']
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    ratio = sm.ratio(); tot += ratio; perfect += ratio == 1.0
    ops=[(op,a[i1:i2],b[j1:j2]) for op,i1,i2,j1,j2 in sm.get_opcodes() if op!="equal" and not (op=="delete" and (a[i1] in PL))]
    if ops and shown < SHOW:
        print(u, ops[:4]); shown+=1
    if 0:
        shown += 1
        print('---', u, r.status_code, round(ratio, 4))
        k = 0
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op != 'equal' and k < 8:
                k += 1; print('  ', op, a[i1:i2][:4], '->', b[j1:j2][:4])
print('pages', min(N, len(urls)), 'avg ratio', round(tot / max(1, min(N, len(urls))), 4), 'perfect', perfect)
