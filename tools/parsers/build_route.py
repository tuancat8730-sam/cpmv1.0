"""Route_Items from /schedule/routes/get-route-items/?date=... JSON.
Item: {bin: routeID, rt_item: route_item pk, sch_item: schedule_item pk, pos, schNotes, woID}."""
import json, collections


def build(db):
    base = {str(pk) for pk, _ in json.loads(db.execute("select data from cl where key='cl|schedule/route_items|'").fetchone()[0])}
    rows, notes, st = {}, {}, collections.Counter()
    fsc = {}
    build.fsc = fsc
    for url, h in db.execute("select url, html from pages where url like '/schedule/routes/get-route-items/%'"):
        try:
            items = json.loads(h)
        except Exception:
            st['bad_json'] += 1
            continue
        for it in items:
            pk = str(it.get('rt_item') or it.get('id'))
            rows[pk] = {'pk': pk, 'f': {'routeID': str(it['bin']), 'scheduledWO': str(it['sch_item']), 'position': it.get('pos')}}
            if it.get('schNotes') is not None:
                notes[str(it['sch_item'])] = it['schNotes']
            if it.get('fieldSchCons') is not None:
                fsc[it['woID']] = it['fieldSchCons']
    st['rows'] = len(rows); st['in_cl'] = len(base & set(rows)); st['cl_missing'] = len(base - set(rows)); st['extra'] = len(set(rows) - base)
    return list(rows.values()), notes, st


if __name__ == '__main__':
    import sqlite3, sys
    r, n, st = build(sqlite3.connect(sys.argv[1]))
    print(st, len(n), r[:2])
