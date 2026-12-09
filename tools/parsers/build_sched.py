"""Schedule_Item from cal-events JSON (service+production) + changelist partitions.
cl schedule_item base: (pk, woID label). Partitions: cl|schedule/schedule_item|<field>__exact=<v> -> [[pk,'']]."""
import json, re, collections


def partitions(db, model):
    out = collections.defaultdict(dict)  # pk -> {field: value}
    for key, data in db.execute("select key, data from cl where key like ?", ('cl|%s|%%=%%' % model,)):
        q = key.split('|', 2)[2]
        f, v = q.split('=', 1)
        field = f.split('__')[0]
        op = f.split('__')[-1] if '__' in f else 'exact'
        if op not in ('exact', 'isnull') or '__id__' in f and op != 'exact':
            continue
        if f.endswith('__isnull'):
            if v != 'True':
                continue
            v = None
        for pk, _ in json.loads(data):
            out[str(pk)][field] = v
    return out


def build(db):
    base = dict((str(pk), lbl) for pk, lbl in json.loads(
        db.execute("select data from cl where key='cl|schedule/schedule_item|'").fetchone()[0]))
    ev = {}
    for url, h in db.execute("select url, html from pages where url like '/schedule/get-cal-events/%'"):
        try:
            for e in json.loads(h):
                ev.setdefault(str(e['id']), e)
        except Exception:
            pass
    part = partitions(db, 'schedule/schedule_item')
    rows, st = [], collections.Counter()
    for pk, lbl in base.items():
        e = ev.get(pk)
        p = part.get(pk, {})
        f = {'woID': (lbl.strip() or None) if not (e and e.get('isMisc')) else (e.get('woID') or None)}
        if e:
            st['from_cal'] += 1
            f.update(start=e['start'], end=e['end'], allDay=bool(e.get('allDay')),
                     isMisc=bool(e.get('isMisc')), inARoute=bool(e.get('inARoute')))
            if e.get('isMisc'):
                f['notes'] = e.get('notes') or ''
                f['colorCode'] = e.get('backgroundColor') or ''
                f['woID'] = None
        else:
            st['no_cal'] += 1
        for k in ('leadWorker', 'numWorkers', 'recurringDetails', 'isComplete', 'isRainDay', 'isMisc', 'inARoute', 'allDay'):
            if k in p:
                v = p[k]
                if k in ('isRainDay', 'isMisc', 'inARoute', 'allDay'):
                    v = v in ('1', 'True', True)
                f[k] = v
        rows.append({'pk': pk, 'f': f})
    st['rows'] = len(rows)
    return rows, st


if __name__ == '__main__':
    import sqlite3, sys
    db = sqlite3.connect(sys.argv[1])
    r, st = build(db)
    print(st)
    print(r[:2])
