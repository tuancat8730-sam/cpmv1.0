"""accounting.PO_Budget_Item from /accounting/po/<year>/ (pk, division, cats, budget, actual, notes, usage notes,
date used, open/closed), /accounting/po/budget/<year>/ (gst for open rows), /accounting/po/view-po/<pk>/ detail
pages, and admin changelist partitions (cl|accounting/po_budget_item|<q>)."""
import re, html, json, datetime, collections

_MON = {m: i + 1 for i, m in enumerate(['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'])}
DIV = {'Reno': 'R', 'Irrigation': 'I', 'Snow': 'S', 'Software Development': 'D'}


def d14(s):
    m = re.match(r'(\S+) (\d+), (\d{4})$', (s or '').strip())
    return datetime.date(int(m.group(3)), _MON[m.group(1)], int(m.group(2))).isoformat() if m and m.group(1) in _MON else None


def U(s):
    return html.unescape(s)


def build(db, tables):
    st = collections.Counter()
    ET = {f.get('expenseType') or f.get('eType') or '': pk for pk, f in tables.get('accounting/expense_type', {}).items()}
    rows = {}
    base = json.loads(db.execute("select data from cl where key='cl|accounting/po_budget_item|'").fetchone()[0])
    for pk, txt in base:
        m = re.match(r'(.*) - (-?[\d.]+)$', txt)
        rows[str(pk)] = {'budgetAmount': m.group(2)} if m else {}
    yr_re = re.compile(r'<tr class="hh[^"]*"[^>]*>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*'
                       r'<td align=right>(.*?)</td>\s*<td align=right>(.*?)</td>\s*<td align=center title="(.*?)">.*?</td>\s*'
                       r'(?:<td align=center title="(.*?)">.*?</td>\s*<td align=center>(.*?)</td>\s*)?'
                       r'<td align=center>\s*<a href="/accounting/po/view-po/(\d+)/">', re.S)
    names = {}
    for url, h in db.execute("select url, html from pages where url glob '/accounting/po/[0-9][0-9][0-9][0-9]/'"):
        year = url.split('/')[3]
        for m in yr_re.finditer(h):
            pk = m.group(10)
            f = rows.setdefault(pk, {})
            closed = m.group(9) is not None
            f.update({'division': DIV.get(U(m.group(1)), U(m.group(1))), 'budgetAmount': m.group(5), 'amt': m.group(6),
                      'notes': U(m.group(7)), 'isUsed': closed})
            f.setdefault('budgetYear', year)  # provisional: the year page is not filtered on budgetYear (see partitions)
            if closed:
                f['usageNotes'] = U(m.group(8))
                f['transDate'] = d14(U(m.group(9)))
            names[pk] = (U(m.group(2)), U(m.group(3)), U(m.group(4)))
            st['year_rows'] += 1
    # detail pages
    lab = lambda h, k: (re.search(r'<td class="td_left_label"[^>]*>' + re.escape(k) + r'</td><td[^>]*>(.*?)</td>', h, re.S) or [None, None])[1]
    for url, h in db.execute("select url, html from pages where url like '/accounting/po/view-po/%'"):
        pk = url.split('/')[4]
        if pk not in rows or 'Details:</h2>' not in h:
            continue
        f = rows[pk]
        g = lambda k: (U(lab(h, k)).strip() if lab(h, k) is not None else None)
        f['creationDate'] = d14(g('Budget Date'))
        f['transDate'] = d14(g('Useage Date'))
        f['businessName'] = U(lab(h, 'Business Name') or '')
        f['poNumber'] = U(lab(h, 'PO Number (if used)') or '')
        f['chqNum'] = U(lab(h, 'Chq# (if applicable)') or '')
        pw = g('Paid With')
        f['paidWith'] = {'Capital Main (cash)': 'C', 'VISA': 'V', '-------': 'E'}.get(pw, pw)
        ga = g('GST Portion (if any)')
        f['gstAmount'] = None if ga in (None, 'None', '') else ga
        a = re.sub(r'</?b>', '', g('Amount (with any GST)') or '')
        f['amt'] = None if a in ('', 'None') else a
        f['usageNotes'] = U(lab(h, 'Usage Notes') or '')
        f['notes'] = U(lab(h, 'Budget Notes') or '')
        pb = (g('Purchased By') or '').strip()
        f['_purchasedBy'] = pb
        st['detail'] += 1
    # partitions
    part = {'gst__exact=O': ('gst', 'O', 'I'), 'paidWith__exact=V': ('paidWith', 'V', None), 'commitTrans__exact=N': ('commitTrans', 'N', 'Y'),
            'isSplitEntry__exact=1': ('isSplitEntry', True, False)}
    for q, (fld, yes, no) in part.items():
        r = db.execute("select data from cl where key=?", ('cl|accounting/po_budget_item|' + q,)).fetchone()
        if not r:
            continue
        pks = {str(p) for p, _ in json.loads(r[0])}
        for pk, f in rows.items():
            if pk in pks:
                f[fld] = yes
            elif no is not None:
                f.setdefault(fld, no)
        st['part:' + q] = len(pks)
    for key, in db.execute("select key from cl where key like 'cl|accounting/po_budget_item|budgetYear__exact=%'").fetchall():
        y = key.rsplit('=', 1)[1]
        for p, _ in json.loads(db.execute('select data from cl where key=?', (key,)).fetchone()[0]):
            if str(p) in rows:
                rows[str(p)]['budgetYear'] = y
        st['budgetYear_part'] += 1
    E = '\x00EMPTY\x00'  # exact '' (page shows blank, NULL would print 'None')
    for f in rows.values():
        for k in ('notes', 'usageNotes', 'businessName', 'poNumber', 'chqNum'):
            if f.get(k) == '':
                f[k] = E
    st['rows'] = len(rows)
    return rows, names, st


if __name__ == '__main__':
    import sqlite3, sys
    db = sqlite3.connect(sys.argv[1])
    r, n, st = build(db, {})
    print(st)
    print(list(r.items())[:3])
