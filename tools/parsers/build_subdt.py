"""SUBD_Tracker core from changelist label '<landDesc> -- <address>: Startup|Blowdown - <ssn>' + partitions.
sys: matched on (landDescription, systemAddress). wo: WO of same system, type U/B, created in season year."""
import re, json, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_sched import partitions

LBL = re.compile(r'^(.*) -- (.*): (Startup|Blowdown) - (\S+)$', re.S)


def n(s):
    return re.sub(r'\s+', ' ', (s or '')).strip().lower()


def build(db, systems, work_orders, schema_fields):
    bool_fields = {f['name'] for f in schema_fields if f['type'].startswith('Boolean')}
    sidx = collections.defaultdict(list)
    for pk, f in systems.items():
        sidx[(n(f.get('landDescription')), n(f.get('systemAddress')))].append(pk)
    aidx = collections.defaultdict(list)
    for pk, f in systems.items():
        aidx[n(f.get('systemAddress'))].append(pk)
    widx = collections.defaultdict(list)
    for pk, f in work_orders.items():
        if f.get('woType') in ('U', 'B') and f.get('systemID'):
            widx[(f['systemID'], f['woType'], (f.get('dateWOCreated') or '')[:4])].append(pk)
    part = partitions(db, 'work_orders/subd_tracker')
    base = json.loads(db.execute("select data from cl where key='cl|work_orders/subd_tracker|'").fetchone()[0])
    rows, st = [], collections.Counter()
    for pk, lbl in base:
        pk = str(pk)
        f = {}
        m = LBL.match(lbl.strip())
        p = part.get(pk, {})
        if m:
            land, addr, kind, ssn = m.groups()
            f['ssn'] = ssn
            f['subd'] = 'U' if kind == 'Startup' else 'B'
            c = sidx.get((n(land), n(addr)), []) or aidx.get(n(addr), [])
            if c:
                f['sys'] = c[0]; st['sys_ok' if len(c) == 1 else 'sys_amb'] += 1
            else:
                st['sys_missing'] += 1
            if 'wo' not in p and c:
                w = widx.get((c[0], f['subd'], ssn), [])
                if w:
                    f['wo'] = sorted(w)[-1]; st['wo_ok' if len(w) == 1 else 'wo_amb'] += 1
                else:
                    st['wo_missing'] += 1
        else:
            st['unparsed'] += 1
        for k in bool_fields:
            f.setdefault(k, False)
        for k, v in p.items():
            f[k] = (v in ('1', 'True')) if k in bool_fields else v
        rows.append({'pk': pk, 'f': f})
    st['rows'] = len(rows)
    return rows, st
