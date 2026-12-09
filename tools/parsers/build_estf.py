"""Estimate_Product_Details / Labour / Other from estimate edit-form formsets (cl keys 'estf|<proposalID>')."""
import json

_MAP = {'product_form': ('estimates/estimate_product_details', ('proposalID', 'CID', 'price', 'qty')),
        'labour_form': ('estimates/estimate_labour_details', ('proposalID', 'labourType', 'price', 'qty')),
        'other_form': ('estimates/estimate_other_details', ('proposalID', 'otherItem', 'price'))}


def build(db):
    out = {m: [] for m, _ in _MAP.values()}
    n = 0
    for key, data in db.execute("select key, data from cl where key like 'estf|%'"):
        o = json.loads(data); n += 1
        for pre, (model, fields) in _MAP.items():
            k = 0
            while ('%s-%d-id' % (pre, k)) in o:
                pk = o['%s-%d-id' % (pre, k)]
                if pk:
                    f = {fn: o.get('%s-%d-%s' % (pre, k, fn), '') for fn in fields}
                    out[model].append({'pk': str(pk), 'f': f})
                k += 1
    return out, {'pages': n, **{m: len(v) for m, v in out.items()}}


import re, html as _html

_SEC = re.compile(r'<font class="div-heading">(Products|Labour|Other Costs)</font><br>\s*<br>\s*<table class="field_container">(.*?)</table>', re.S)
_ROW = re.compile(r'<tr><td>(.*?)</td><td align=right>(.*?)</td></tr>')


def fallback(db, tables, have):
    """Rows from the view-details pages for estimates whose edit form was not captured (price unknown, synthetic pks)."""
    prod = {}
    for pk, f in tables['products/product'].items():
        prod.setdefault(f.get('commonName'), pk)
    lab = {f['labourType']: pk for pk, f in tables['labour/labour_costs'].items()}
    oth = {f['otherItem']: pk for pk, f in tables['estimates/other_costs'].items()}
    out = {m: [] for m, _ in _MAP.values()}
    seq = 10000000; miss = 0
    for url, h in db.execute("select url, html from pages where url like '/estimates/view-details/%'"):
        pid = url.split('/')[3]
        if pid in have:
            continue
        for sec, body in _SEC.findall(h):
            for name, val in _ROW.findall(body):
                name = _html.unescape(name); val = val.replace(',', '')
                seq += 1
                if sec == 'Products':
                    if name not in prod: miss += 1
                    out['estimates/estimate_product_details'].append({'pk': str(seq), 'f': {'proposalID': pid, 'CID': prod.get(name), 'price': None, 'qty': val}})
                elif sec == 'Labour':
                    out['estimates/estimate_labour_details'].append({'pk': str(seq), 'f': {'proposalID': pid, 'labourType': lab.get(name), 'price': None, 'qty': val}})
                else:
                    out['estimates/estimate_other_details'].append({'pk': str(seq), 'f': {'proposalID': pid, 'otherItem': oth.get(name), 'price': val}})
    return out, {'miss_prod': miss, **{m: len(v) for m, v in out.items()}}
