"""Render a URL with the Django test client and compare visible text with the captured CPM 1.0 page.
Usage: python3 manage.py shell < compare_page.py   (env URL=/systems/ ORIG=<file>)"""
import os, re, html, difflib
from django.test import Client
from django.contrib.auth.models import User
c = Client(); c.force_login(User.objects.get(username='tester'))
url = os.environ['URL']; orig = open(os.environ['ORIG'], errors='replace').read()
new = c.get(url).content.decode('utf-8', 'replace')
def text(h):
    h = re.sub(r'<(script|style|head)[^>]*>.*?</\1>', '', h, flags=re.S)
    h = re.sub(r'<[^>]+>', ' ', h)
    return [l for l in (re.sub(r'\s+', ' ', html.unescape(x)).strip() for x in h.split('\n')) if l]
a, b = text(orig), text(new)
a = [x for x in a if 'NO LONGER IN USE' not in x and 'READ ONLY' not in x and 'edits will be lost' not in x]
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
print('ratio', round(sm.ratio(), 4), 'orig lines', len(a), 'new lines', len(b))
n = 0
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op != 'equal' and n < 15:
        n += 1
        print(op, a[i1:i2][:3], '->', b[j1:j2][:3])
