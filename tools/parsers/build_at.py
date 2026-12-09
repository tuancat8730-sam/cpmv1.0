"""Assemble systems.Action_Tracker from changelist (pk, 'YYYY-MM-DD -- <owner last name> -- <system address>'),
per-system at-history pages (date, notes, user, in date order) and WO pages (actions with WO)."""
import re, json, collections
import pages as P


def norm(s):
    return re.sub(r'\s+', ' ', (s or '')).strip().lower()


def build(db, wo_actions):
    cl = json.loads(db.execute("select data from cl where key='cl|systems/action_tracker|'").fetchone()[0])
    systems = {pk: json.loads(f) for pk, f in db.execute("select pk, f from admin where model='systems/system'")}
    by_addr = collections.defaultdict(list)
    for pk, f in systems.items():
        by_addr[norm(f.get('systemAddress'))].append(pk)
    # cl rows grouped by (address, date) in pk order
    groups = collections.defaultdict(list)
    rows = {}
    unparsed = 0
    for pk, txt in sorted(cl, key=lambda x: int(x[0])):
        m = re.match(r'^(\d{4}-\d{2}-\d{2}) -- (.*?) --(?: (.*))?$', txt, re.S)
        if not m:
            unparsed += 1
            rows[pk] = {'pk': pk, 'f': {}}
            continue
        date, last, addr = m.group(1), m.group(2), m.group(3) or ''
        rows[pk] = {'pk': pk, 'f': {'dateOfAction': date}}
        groups[(norm(addr), date)].append(pk)
    stats = collections.Counter(unparsed=unparsed)
    for url, html in db.execute("select url, html from pages where url like '/systems/system-detail/at-history/%'"):
        sysid = url.rstrip('/').split('/')[-1]
        addr = norm(systems.get(sysid, {}).get('systemAddress'))
        for a in P.parse_at_history(html):
            g = groups.get((addr, a['date']))
            if not g:
                stats['page_unmatched'] += 1
                continue
            pk = g.pop(0)
            rows[pk]['f'].update({'sys': sysid, 'user': a['user'], 'notes': a['notes']})
            stats['matched'] += 1
    # WO links: match (date, user, notes) of WO-page actions to rows
    idx = collections.defaultdict(list)
    for pk, r in rows.items():
        f = r['f']
        if 'notes' in f:
            idx[(f['dateOfAction'], f.get('user'), norm(f['notes']))].append(pk)
    for wo, acts in wo_actions.items():
        for a in acts:
            g = idx.get((a['date'], a['user'], norm(a['notes'])))
            if g:
                rows[g.pop(0)]['f']['wo'] = wo
                stats['wo_linked'] += 1
            else:
                stats['wo_unlinked'] += 1
    stats['no_detail'] = sum(1 for r in rows.values() if 'notes' not in r['f'])
    return list(rows.values()), stats
