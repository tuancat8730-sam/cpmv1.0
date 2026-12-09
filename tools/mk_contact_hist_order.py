"""Page order of 'Contact's Invoice Action Tracker History' rows -> cpm/web/data/contact_hist_order.json {contact_id: [Invoice_History ids]}.
Run inside: python3 manage.py shell < mk_contact_hist_order.py"""
import re, html, json, sqlite3, datetime, collections
from django.apps import apps
H = apps.get_model('invoices', 'Invoice_History')
MON = {m: i + 1 for i, m in enumerate(['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'])}
idx = collections.defaultdict(list)
for h in H.objects.all().only('id', 'invNum_id', 'action', 'user', 'actionDate'):
    idx[(h.invNum_id, (h.action or '').strip(), h.user or '', h.actionDate)].append(h.id)
db = sqlite3.connect('/home/user/cpm_data/raw.sqlite')
out = {}; miss = 0
for u, s in db.execute("select url, html from pages where url like '/contacts/contact-details/%'"):
    cid = u.split('/')[4]
    if not cid.isdigit():
        continue
    i = s.find("Contact's Invoice Action Tracker History")
    ids = []; used = set()
    for d, inv, n, usr in re.findall(r'<tr>\s*<td>([A-Z][a-z]+\.? \d+, \d{4})</td>\s*<td><a href="/accounting/view-details/([^/]+)/">[^<]*</a></td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>', s[i:], re.S):
        m = re.match(r'(\S+) (\d+), (\d{4})', d)
        k = (inv, html.unescape(n).strip(), html.unescape(usr), datetime.date(int(m.group(3)), MON[m.group(1)], int(m.group(2))))
        c = [x for x in idx.get(k, []) if x not in used]
        if not c:
            miss += 1; continue
        used.add(c[0]); ids.append(c[0])
    if len(ids) > 1:
        out[cid] = ids
json.dump(out, open('/home/user/cpm10/cpm/web/data/contact_hist_order.json', 'w'))
print('contacts', len(out), 'unmatched rows', miss)
