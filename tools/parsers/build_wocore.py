"""Work_Order core from /work-orders/view-details/<woID>/ pages + changelist partitions.
Admin change-form rows (when crawled) are authoritative; this only fills gaps."""
import re, json, html as H, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acct import fe_date
from build_sched import partitions

PAIR = re.compile(r'<tr>\s*<td>\s*([^<]+?)\s*</td>\s*<td>(.*?)</td>', re.S)
BOOLS = None


def txt(s):
    return H.unescape(re.sub(r'<[^>]+>', ' ', s)).strip()


def build(db, emp_by_name, schema_fields):
    bool_fields = {f['name'] for f in schema_fields if f['type'].startswith('Boolean')}
    part = partitions(db, 'work_orders/work_order')
    base = [pk for pk, _ in json.loads(db.execute("select data from cl where key='cl|work_orders/work_order|'").fetchone()[0])]
    pages = {u.rstrip('/').split('/')[-1]: h for u, h in db.execute("select url, html from pages where url like '/work-orders/view-details/%'")}
    rows, st = [], collections.Counter()
    hist = {}
    HROW = re.compile(r"<tr onclick=\"window.location.href='/work-orders/view-details/([^/]+)/'\">\s*<td>\s*\S+\s*(<font[^>]*> \(Archived\)</font>)?\s*</td>\s*<td align=center>(.*?)</td>\s*<td align=center>(.*?)</td>\s*<td>(.*?)</td>\s*<td align=center>(.*?)</td>", re.S)
    for u, h in db.execute("select url, html from pages where url like '/systems/system-detail/wo-history/%'"):
        for m in HROW.finditer(h):
            hist[m.group(1)] = {'archived': bool(m.group(2)), 'dateCompleted': fe_date(txt(m.group(3))) if txt(m.group(3)) != 'None' else None,
                                'problemDescription': None if txt(m.group(5)) == 'None' else H.unescape(m.group(5)).strip(),
                                'completedBy': None if txt(m.group(6)) == 'None' else txt(m.group(6))}
    st['hist_rows'] = len(hist)
    for wo in base:
        f = {'woID': wo}
        h = pages.get(wo)
        if h:
            st['page'] += 1
            d = {}
            for k, v in PAIR.findall(h):
                d.setdefault(k.strip().rstrip(':').strip(), v)
            m = re.search(r'/systems/system-detail/overview/([^/]+)/', d.get('System', ''))
            f['systemID'] = m.group(1) if m else None
            f['dateWOCreated'] = fe_date(txt(d.get('Created On', '')))
            cb = txt(d.get('Created By', ''))
            f['createdBy'] = '' if cb == 'None' else cb
            f['schedulingConsiderations'] = txt(d.get('Scheduling Considerations', ''))
            f['hasAppointment'] = txt(d.get('Apt w/ Customer?', '')) == 'True'
            raw_po = d.get('PO Number', '')
            # 'Not Required' / 'Missing PO! | Add PO' are labels, not data; a real PO shows as '<po> | Edit PO'.
            f['poNumber'] = txt(raw_po.split('|')[0]) if 'Edit PO' in raw_po else ''
            lead = txt(d.get('Finishing Lead', ''))
            f['finishLead'] = emp_by_name.get(lead)
            m = re.search(r'The lead left the following note: (.*?)</div>', h, re.S)
            if m:
                f['notesToOffice'] = H.unescape(m.group(1)).strip()
            m = re.search(r'Original Problem</font><br>\s*<br>(.*?)<br>\s*<br>', h, re.S)
            if m:
                f['problemDescription'] = txt(m.group(1))
            for lbl, fld in (('BD Post Sept 20?', 'postSeptBD'), ('BD Post Oct 1?', 'postOctBD')):
                m = re.search(re.escape(lbl) + r'</td>\s*<td>\s*(True|False)', h)
                if m:
                    f[fld] = m.group(1) == 'True'
        else:
            st['no_page'] += 1
        if wo in hist:
            hh = hist[wo]
            f['archived'] = hh['archived']; f['dateCompleted'] = hh['dateCompleted']; f['completedBy'] = hh['completedBy']
            if hh['problemDescription'] is None:
                f['problemDescription'] = None
        for k, v in part.get(wo, {}).items():
            f[k] = (v in ('1', 'True')) if k in bool_fields else v
        rows.append({'pk': wo, 'f': f})
    st['rows'] = len(rows)
    return rows, st
