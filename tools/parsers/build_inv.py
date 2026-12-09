"""Invoice_History and Invoice_Line_Item from invoice detail pages + changelist pks.
cl invoice_history: (pk, '<invNum>'); page lists newest first -> assign ascending pks to reversed page rows.
cl invoice_line_item: (pk, '<invNum> - <text> <price>'); page order = pk order; match by price."""
import json, re, collections
import pages as P


def build(db):
    hist_cl = json.loads(db.execute("select data from cl where key='cl|invoices/invoice_history|'").fetchone()[0])
    line_cl = json.loads(db.execute("select data from cl where key='cl|invoices/invoice_line_item|'").fetchone()[0])
    hist_by = collections.defaultdict(list)
    for pk, inv in sorted(hist_cl, key=lambda x: int(x[0])):
        hist_by[inv.strip()].append(pk)
    line_by = collections.defaultdict(list)
    for pk, txt in sorted(line_cl, key=lambda x: int(x[0])):
        m = re.match(r'^(\S+) - (.*) (-?[\d.]+)$', txt, re.S)
        if m:
            line_by[m.group(1)].append((pk, m.group(3)))
    hist, lines, pays, basics = [], [], {}, {}
    st = collections.Counter()
    for url, html in db.execute("select url, html from pages where url like '/invoices/view-details/%'"):
        inv = url.rstrip('/').split('/')[-1]
        r = P.parse_invoice(html)
        basics[inv] = r['basics']
        pays[inv] = r['payments']
        cands = list(hist_by.get(inv, []))
        acts = [a for a in reversed(r['actions']) if a['date'] or a['action'] or a['user']]
        if len(cands) != len(acts):
            st['hist_count_mismatch'] += 1
        for pk, a in zip(cands, acts):
            hist.append({'pk': pk, 'f': {'invNum': inv, 'user': a['user'], 'actionDate': a['date'], 'action': a['action']}})
        cands = list(line_by.get(inv, []))
        for row in r['lines']:
            if not cands:
                st['line_extra'] += 1
                continue
            j = next((k for k, c in enumerate(cands) if float(c[1]) == float(row['lineItemPrice'] or 0)), 0)
            pk, _ = cands.pop(j)
            lines.append({'pk': pk, 'f': {'invoiceNumber': inv, 'lineItem': row['lineItem'], 'lineItemPrice': row['lineItemPrice']}})
        st['line_left'] += len(cands)
        st['inv'] += 1
    st['hist'] = len(hist); st['lines'] = len(lines)
    return hist, lines, pays, basics, st
