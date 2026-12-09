"""SUBD_History from /work-orders/subd-tracker/details/<tpk>/ pages.
Rows: <tr onclick="...action/<hpk>/<tpk>/"> <td>Date</td><td>usr</td><td>action</td>."""
import re, html as H, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acct import fe_date

ROW = re.compile(r"<tr onclick=\"window.location.href='/work-orders/subd-tracker/action/(\d+)/(\d+)/'\">\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>", re.S)


def txt(s):
    return H.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def build(db):
    rows, st = {}, collections.Counter()
    for url, h in db.execute("select url, html from pages where url like '/work-orders/subd-tracker/details/%'"):
        st['pages'] += 1
        for hpk, tpk, d, u, a in ROW.findall(h):
            rows[hpk] = {'pk': hpk, 'f': {'subdNum': tpk, 'actionDate': fe_date(txt(d)), 'usr': txt(u), 'action': txt(a)}}
    st['hist'] = len(rows)
    st['no_date'] = sum(1 for r in rows.values() if not r['f']['actionDate'])
    return list(rows.values()), st


if __name__ == '__main__':
    import sqlite3, sys
    r, st = build(sqlite3.connect(sys.argv[1]))
    print(st, r[:2])
