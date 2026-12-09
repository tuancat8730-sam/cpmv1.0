"""Assemble wo_labour, wo_product_used rows from WO detail pages + changelist pks.
cl wo_labour label:  '<woID> - <labourType> - <numHours>'
cl wo_product_used:  '<woID> - <CID> - <name>: <qty>'
Rows on the page are in pk order (verified on samples); match per WO by sequence, checking hours/qty.
"""
import re, json, collections
import pages as P


def build(db, emp_by_name, labtype_by_name, yn_map=None):
    yn_map = yn_map or {'Yes': 'Y', 'No': 'N'}
    cl_lab = json.loads(db.execute("select data from cl where key='cl|work_orders/wo_labour|'").fetchone()[0])
    cl_prod = json.loads(db.execute("select data from cl where key='cl|work_orders/wo_product_used|'").fetchone()[0])
    lab_by_wo = collections.defaultdict(list)
    for pk, txt in sorted(cl_lab, key=lambda x: int(x[0])):
        m = re.match(r'^(\S+) - (.*) - ([\d.]+)$', txt)
        if m:
            lab_by_wo[m.group(1)].append((pk, m.group(2), m.group(3)))
    prod_by_wo = collections.defaultdict(list)
    for pk, txt in sorted(cl_prod, key=lambda x: int(x[0])):
        m = re.match(r'^(\S+) - (\S+) - .*: ([\d.]+)$', txt, re.S)
        if m:
            prod_by_wo[m.group(1)].append((pk, m.group(2), m.group(3)))
    labour, prods, wo_actions = [], [], {}
    stats = collections.Counter()
    for url, html in db.execute("select url, html from pages where url like '/work-orders/view-details/%'"):
        wo = url.rstrip('/').split('/')[-1]
        r = P.parse_wo(html)
        wo_actions[wo] = r['actions']
        cands = list(lab_by_wo.get(wo, []))
        n_l = len(cands)
        for i, row in enumerate(r['labour']):
            if not cands:
                stats['lab_extra_on_page'] += 1
                continue
            j = next((k for k, c in enumerate(cands) if float(c[2]) == float(row['numHours'] or 0)), 0)
            pk, ltype, hrs = cands.pop(j)
            if hrs.rstrip('0').rstrip('.') != row['numHours'].rstrip('0').rstrip('.'):
                stats['lab_hours_mismatch'] += 1
            labour.append({'pk': pk, 'f': {'woID': wo, 'dateOfWork': row['dateOfWork'], 'numWorkers': row['numWorkers'],
                                           'numHours': row['numHours'], 'leadWorker': str(emp_by_name.get(row['lead'], '')),
                                           'labType': str(labtype_by_name.get(ltype, '')), 'isWarranty': yn_map.get(row['isWarranty'], row['isWarranty']),
                                           'taskCompleted': row['taskCompleted']}})
            stats['lab'] += 1
        stats['lab_missing_on_page'] += max(0, n_l - len(r['labour']))
        cands = list(prod_by_wo.get(wo, []))
        n_c = len(cands)
        for i, row in enumerate(r['products']):
            if not cands:
                stats['prod_extra_on_page'] += 1
                continue
            j = next((k for k, c in enumerate(cands) if c[1] == row['cid'] and float(c[2]) == float(row['qty'] or 0)), None)
            if j is None:
                j = next((k for k, c in enumerate(cands) if c[1] == row['cid']), 0)
            pk, cid, qty = cands.pop(j)
            if cid != row['cid']:
                stats['prod_cid_mismatch'] += 1
            prods.append({'pk': pk, 'f': {'woID': wo, 'cid': cid, 'qty': row['qty'], 'isWarranty': yn_map.get(row['isWarranty'], row['isWarranty'])}})
            stats['prod'] += 1
        stats['prod_missing_on_page'] += max(0, n_c - len(r['products']))
    return labour, prods, wo_actions, stats
