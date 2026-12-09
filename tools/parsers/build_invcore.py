"""Invoice core rows from invoice detail pages + changelist partitions + history.
Missing (needs admin sample/partitions): terms, monthlyInterest, dateDue, poNumber."""
import re, json, html as H, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pages as P
from acct import fe_date
from build_sched import partitions

BOOLS = {'addGST', 'isPaid', 'isSent', 'isOverdue', 'isOnHold', 'isArchived', 'isParent', 'isChild', 'actOneTaken', 'actTwoTaken', 'actThreeTaken', 'arrearsLetterSent'}
GST = re.compile(r'<p id="gst"[^>]*>\s*([\d.]+)\s*</p>')
OS = re.compile(r'Amount OS:\s*\$?\s*(-?[\d,]+\.\d+)')


def num(x):
    try:
        return float(str(x).replace(',', '').replace('$', ''))
    except Exception:
        return 0.0


def norm(s):
    return re.sub(r'\s+', ' ', (s or '')).strip().lower()


def build(db, contacts, hist_rows):
    part = partitions(db, 'invoices/invoice')
    first_hist = {}
    for r in hist_rows:
        f = r['f']
        if f.get('actionDate'):
            k = f['invNum']
            first_hist[k] = min(first_hist.get(k, '9999'), f['actionDate'])
    cidx = collections.defaultdict(list)
    for pk, f in contacts.items():
        cidx[(norm('%s %s' % (f.get('firstName', ''), f.get('lastName', ''))), norm(f.get('billingAddress')))].append(pk)
        if f.get('companyToInvoice'):
            cidx[(norm(f['companyToInvoice']), norm(f.get('billingAddress')))].append(pk)
    rows, st = [], collections.Counter()
    base = [pk for pk, _ in json.loads(db.execute("select data from cl where key='cl|invoices/invoice|'").fetchone()[0])]
    pages = {u.rstrip('/').split('/')[-1]: h for u, h in db.execute("select url, html from pages where url like '/invoices/view-details/%'")}
    for inv in base:
        f = {'invoiceNum': inv}
        h = pages.get(inv)
        if h:
            r = P.parse_invoice(h)
            b = r['basics']
            m = re.search(r'/work-orders/view-details/([^/]+)/', b.get('Related WO', '') or '')
            f['woID'] = m.group(1) if m else None
            f['SentBy'] = b.get('Sent By', '')
            f['dateSent'] = fe_date(b.get('Sent On', '') or '')
            g = GST.search(h)
            if g:
                f['GSTPercentage'] = g.group(1)
            o = OS.search(h)
            if o:
                f['amtOS'] = o.group(1).replace(',', '')
            rec = [p for p in r['payments'] if 'as receivable' in (p.get('desc') or '')]
            key = (norm(b.get('Bill To')), norm(b.get('Billing Address')))
            c = cidx.get(key, [])
            if len(c) >= 1:
                f['contact'] = c[0]
                st['contact_ok' if len(c) == 1 else 'contact_ambiguous'] += 1
            else:
                st['contact_missing'] += 1
            st['page'] += 1
        else:
            st['no_page'] += 1
        m = re.match(r'^(\d{2})(\d{2})(\d{2})-', inv)
        f['dateCreated'] = first_hist.get(inv) or ('20%s-%s-%s' % m.groups() if m else None)
        for k, v in part.get(inv, {}).items():
            if k in BOOLS:
                f[k] = v in ('1', 'True')
            elif k == 'terms':
                f[k] = v.replace('%20', ' ')
            elif k in ('invoiceTotal', 'woID', 'contact') and v is None:
                f[k] = None
            else:
                f[k] = v
        rows.append({'pk': inv, 'f': f})
    st['rows'] = len(rows)
    return rows, st
