"""Build per-model load files (out/<app.model>.json = {'model','rows'}) from raw.sqlite.
Usage: python3 -I build_all.py raw.sqlite outdir"""
import sys, os, json, sqlite3, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parsers'))
import build_wo, build_at, build_inv, build_sched, build_subd, build_invcore, build_route, build_wocore, build_subdt

db = sqlite3.connect(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
tables = collections.defaultdict(dict)  # model -> pk -> f
for m, pk, f in db.execute('select model, pk, f from admin'):
    if m.split('/')[0] in ('auth', 'sites'):
        continue
    tables[m][pk] = json.loads(f)

EXACT_EMPTY = '\x00EMPTY\x00'  # load_cpm stores this as '' even on nullable fields


def put(model, rows):
    for r in rows:
        tables[model].setdefault(r['pk'], {}).update(r['f'])

acct = os.path.join(os.path.dirname(sys.argv[1]), 'acct_rows.json')
if os.path.exists(acct):
    put('accounting/account_transaction', json.load(open(acct)))
emp = {('%s %s' % (f['firstName'], f['lastName'])).strip(): pk for pk, f in tables['staff/employee'].items()}
lt = {f['labourType']: pk for pk, f in tables['labour/labour_costs'].items()}
lab, prods, wo_actions, st = build_wo.build(db, emp, lt); print('wo', st)
put('work_orders/wo_labour', lab); put('work_orders/wo_product_used', prods)
at, st = build_at.build(db, wo_actions); print('at', st)
import re as _re
_k = db.execute("select data from cl where key='cl|systems/action_tracker|inv__isnull=False'").fetchone()
_inv_set = {str(p) for p, _ in json.loads(_k[0])} if _k else None
_n = 0
for r in at:
    if _inv_set is not None and r['pk'] not in _inv_set:
        continue
    m = _re.search(r'invoice:? #?(\d{6}-\d+)', r['f'].get('notes') or '', _re.I)
    if m:
        r['f']['inv'] = m.group(1); _n += 1
print('at inv from notes', _n, 'constrained' if _inv_set is not None else 'unconstrained')
put('systems/action_tracker', at)
hist, lines, pays, basics, st = build_inv.build(db); print('inv', st)
put('invoices/invoice_history', hist); put('invoices/invoice_line_item', lines)
ic, st = build_invcore.build(db, tables['contacts/contact'], hist); print('invcore', st); put('invoices/invoice', ic)
sch, st = build_sched.build(db); print('sched', st)
ri, notes, st = build_route.build(db); print('route', st); put('schedule/route_items', ri)
for r in sch:
    if r['pk'] in notes and not r['f'].get('notes'):
        r['f']['notes'] = notes[r['pk']] if notes[r['pk']] != '' else EXACT_EMPTY
put('schedule/schedule_item', sch)
_route_fsc = build_route.build.fsc  # WO.fieldSchedulingConsiderations seen in route JSON
sh, st = build_subd.build(db); print('subd', st); put('work_orders/subd_history', sh)
schema = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schema.json')))
def _nl_strip(x):
    return x.replace('\r', '').replace('\n', '')
wc, st = build_wocore.build(db, emp, schema['work_orders.work_order']['fields']); print('wocore', st)
for r in wc:  # admin rows win
    cur = tables['work_orders/work_order'].setdefault(r['pk'], {})
    for k, v in r['f'].items():
        cv = cur.get(k)
        # admin form parser dropped textarea line breaks; the page keeps them
        if isinstance(v, str) and isinstance(cv, str) and cv != v and ('\n' in v or '\r' in v) \
                and _nl_strip(v) == _nl_strip(cv):
            cur[k] = v
        cur.setdefault(k, v)
import re as _re
# WO resolution: shown as the non-generated <li> under "Work Completed" on invoice pages.
import html as _html
_GEN = ('Serviced irrigation system at ', 'Installation of irrigation at ')
nres = 0
for u, h in db.execute("select url, html from pages where url like '/invoices/view-details/%'"):
    i = h.find('<font class="div-heading">Work Completed')
    m = _re.search(r'Related WO</td><td><a href="/work-orders/view-details/([^/]+)/"', h)
    if i < 0 or not m:
        continue
    lis = [_html.unescape(x).strip() for x in _re.findall(r'<li>(.*?)</li>', h[i:h.find('</ul>', i)], _re.S)]
    res = [x for x in lis if not x.startswith(_GEN)]
    wo = tables['work_orders/work_order'].get(m.group(1))
    if wo is not None and len(res) == 1 and not wo.get('resolution'):
        wo['resolution'] = res[0]; nres += 1
print('wo resolution from invoices', nres)
# account_transaction.pmtType: invoice pages show the label of each A/R row (codes per PMT_CODE, unverified).
PMT_CODE = {'VISA': 'V', 'Mastercard': 'M', 'Cheque': 'C', 'Cash': 'CA', 'Other': 'O'}
_by_inv = collections.defaultdict(list)
for pk, f in tables['accounting/account_transaction'].items():
    if f.get('inv') and str(f.get('account')) == '11':
        _by_inv[f['inv']].append((pk, f))
_TR = _re.compile(r'<tr class="hh">\s*<td width=100>([^<]*)</td>\s*<td width=350>(.*?)</td>\s*<td width=100 align=center>([^<]*)</td>\s*<td width=100 align=right class="trans">([^<]*)</td>', _re.S)
npmt = 0
for u, h in db.execute("select url, html from pages where url like '/invoices/view-details/%'"):
    inv = u.rstrip('/').split('/')[-1]
    cand = list(_by_inv.get(inv, []))
    for m in _TR.finditer(h):
        lab = m.group(3).strip()
        if lab not in PMT_CODE:
            continue
        try:
            amt = abs(float(m.group(4)))
        except ValueError:
            continue
        note = _html.unescape(m.group(2)).strip()
        for c in cand:
            f = c[1]
            if abs(abs(float(f.get('amt') or 0)) - amt) < 0.005 and (f.get('transNotes') or '').strip() == note:
                f['pmtType'] = PMT_CODE[lab]; npmt += 1; cand.remove(c); break
print('pmtType from invoice pages', npmt)
# invoice.poNumber: shown on invoice pages when the system needs a PO ('Missing PO!' = NULL).
npo = 0
for u, h in db.execute("select url, html from pages where url like '/invoices/view-details/%' and html like '%PO Number:%'"):
    m = _re.search(r'<tr><td>PO Number:</td>\s*<td>(.*?)</td>', h, _re.S)
    inv = tables['invoices/invoice'].get(u.rstrip('/').split('/')[-1])
    if m and inv is not None:
        v = m.group(1)
        inv['poNumber'] = None if 'Missing PO!' in v else _html.unescape(v).strip()
        npo += 1
print('invoice poNumber from pages', npo)
# invoice dateDue/dateSent: some rows lack them in admin data but the captured invoice list pages show them.
_INVL = {'accounting/overdue-invoices': {4: 'dateDue', 5: 'dateSent'}, 'accounting/unsent-invoices': {4: 'dateDue', 5: 'dateSent'},
         'accounting/paid-invoices': {4: 'dateSent'}, 'accounting/actioned-invoices': {3: 'dateSent'}}
_FS0 = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'assets_fs')
_nd = 0
for lp, cols in _INVL.items():
    fn = os.path.join(_FS0, lp, 'index.html')
    if not os.path.exists(fn):
        continue
    for row in _re.findall(r"<tr[^>]*onclick=\"window.location.href='/accounting/view-details/[^']*'\".*?</tr>", open(fn, errors='replace').read(), _re.S):
        num = _re.search(r"view-details/([^/]+)/'", row).group(1)
        inv = tables['invoices/invoice'].get(num)
        if inv is None:
            continue
        cells = _re.findall(r'<td[^>]*>(.*?)</td>', row, _re.S)
        for ci, fld in cols.items():
            m = _re.search(r'display:none">(\d{4}) (\d\d) (\d\d)', cells[ci]) if ci < len(cells) else None
            if m and not inv.get(fld):
                inv[fld] = '%s-%s-%s' % m.groups(); _nd += 1
print('invoice dates from list pages', _nd)
# System perm SU/BD notes: the all-notes page tells NULL ('None') from empty string.
_fn = os.path.join(_FS0, 'systems/all-notes/index.html')
_np = 0
if os.path.exists(_fn):
    _h = open(_fn, errors='replace').read()
    for _blk in _re.split(r'<tr>\s*<td>\s*<a href="/systems/system-detail/overview/', _h)[1:]:
        _s = tables['systems/system'].get(_blk[:5])
        if _s is None:
            continue
        for _lab, _f in (('SU Perm Off', 'SUInstrPermOffice'), ('SU Perm Client', 'SUInstrPermClient'), ('BD Perm Off', 'BDInstrPermOffice'), ('BD Perm Client', 'BDInstrPermClient')):
            _m = _re.search(_re.escape(_lab) + r"</td>\s*<td align='left'>(.*?)</td>", _blk, _re.S)
            if _m:
                _v = _html.unescape(_m.group(1))
                if _v == '' and _s.get(_f) in (None, ''):
                    _s[_f] = EXACT_EMPTY; _np += 1
                elif _v == 'None' and _s.get(_f) == '':
                    _s[_f] = None; _np += 1
print('system perm notes null/empty fixed', _np)
# systems.System: the all-systems-all-fields page dumps every field; use it to settle NULL vs '' and missing FKs.
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sys_allfields import parse as _saf
_fn = os.path.join(_FS0, 'systems/all-systems-all-fields/index.html')
_STR = {'landDescription', 'SUInstrField', 'BDInstrPermOffice', 'BDInstrPermClient', 'SUInstrPermOffice', 'SUInstrPermClient', 'proposalNumber',
        'customTierExplaination', 'moreBDInstrField', 'moreSUInstrField', 'controllerLocation', 'shutoffLocation', 'routeNum', 'drivingInstr',
        'BDInstrField', 'systemPostalCode', 'lowFlowNotes', 'systemAddress', 'systemCity', 'systemProvince', 'whoGetsNotice', 'whoGetsInvoice'}
_FK = {'billingContact', 'installContact', 'primaryContact', 'secondaryContact', 'noticesContact', 'controllerType', 'asbuiltFile', 'mapFile', 'sketch', 'firstCall'}
_ns = 0
if os.path.exists(_fn):
    for _sid, _d in _saf(open(_fn, errors='replace').read()).items():
        _s = tables['systems/system'].get(_sid)
        if _s is None:
            continue
        for _f, _v in _d.items():
            if _v == 'None':
                continue
            if _f in _STR and _v == '':
                _s[_f] = EXACT_EMPTY; _ns += 1
            elif _f in _STR and _s.get(_f) != _v:
                _s[_f] = _v; _ns += 1
            elif _f in _FK and _s.get(_f) is None and _v.isdigit():
                _s[_f] = int(_v); _ns += 1
print('system fields from all-fields page', _ns)
# dateWORequired of open WOs: shown on the captured WO list pages (service/installs/follow-ups).
import datetime as _dt
_MON = {'Jan.': 1, 'Feb.': 2, 'March': 3, 'April': 4, 'May': 5, 'June': 6, 'July': 7, 'Aug.': 8, 'Sept.': 9, 'Oct.': 10, 'Nov.': 11, 'Dec.': 12}
def _d14(s):
    m = _re.match(r'(\S+) (\d+), (\d{4})$', s.strip())
    return _dt.date(int(m.group(3)), _MON[m.group(1)], int(m.group(2))).isoformat() if m and m.group(1) in _MON else None
ndr = 0
_FS = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'assets_fs')
for lp in ('work-orders/service', 'work-orders/installs', 'work-orders/follow-ups'):
    fn = os.path.join(_FS, lp, 'index.html')
    if not os.path.exists(fn):
        continue
    h = open(fn, errors='replace').read()
    for row in _re.findall(r'<tr[^>]*view-details/([^/]+)/.*?</tr>', h, _re.S):
        pass
    for m in _re.finditer(r"view-details/([^/]+)/[^\n]*\n(.*?)</tr>", h, _re.S):
        cells = _re.findall(r'<td align=center> ([^<]*?) ?</td>', m.group(2))
        wo = tables['work_orders/work_order'].get(m.group(1))
        if wo is not None and cells and not wo.get('dateWORequired'):
            d = _d14(cells[0])
            if d:
                wo['dateWORequired'] = d; ndr += 1
print('dateWORequired from list pages', ndr)
# WO pictures: link rows are only visible on WO detail pages (WOPictures pk unknown -> use the pic pk).
import re as _re
wop = {}
for u, h in db.execute("select url, html from pages where url like '/work-orders/view-details/%' and html like '%remove-wo-pic%'"):
    for m in _re.finditer(r"href='/static_media/([^']*)'>[^<]*</a></td>\s*<td align='center'><a href=\"/work-orders/remove-wo-pic/(\d+)/([^/]+)/\"", h):
        wop[m.group(2)] = {'pk': m.group(2), 'f': {'id': int(m.group(2)), 'wo': m.group(3), 'pic': int(m.group(2))}}
        tables.setdefault('work_orders/wopic', {}).setdefault(m.group(2), {'id': int(m.group(2)), 'docfile': m.group(1)})
print('wopictures', len(wop))
put('work_orders/wopictures', list(wop.values()))
stt, st = build_subdt.build(db, tables['systems/system'], tables['work_orders/work_order'], schema['work_orders.subd_tracker']['fields']); print('subdt', st)
put('work_orders/subd_tracker', stt)
for nm in ('systems/su_note', 'systems/bd_note'):  # noteID = <systemID><year><type>
    for pk, f in tables.get(nm, {}).items():
        sid = f.get('systemID') or ''
        if not f.get('noteYear') and sid and str(pk).startswith(sid):
            f['noteYear'] = str(pk)[len(sid):len(sid) + 4]
# Invoice.SentBy exact values (' ' / trailing spaces) from the AR overview page
_fn = os.path.join(_FS, 'accounting/financials/account-overview/ar/index.html')
if os.path.exists(_fn):
    import html as _h2
    for _inv, _sb in _re.findall(r'/accounting/view-details/([^/]+)/">[^<]*</a></td>\s*<td align=center>.*?</td>\s*<td align=center>.*?</td>\s*<td align=center>(.*?)</td>', open(_fn).read(), _re.S):
        if _inv in tables['invoices/invoice']:
            tables['invoices/invoice'][_inv]['SentBy'] = _h2.unescape(_sb)
for _wo, _v in _route_fsc.items():
    if _wo in tables['work_orders/work_order']:  # route JSON shows the exact DB value
        tables['work_orders/work_order'][_wo]['fieldSchedulingConsiderations'] = _v if _v != '' else EXACT_EMPTY
import build_po
_po, _po_names, _st = build_po.build(db, tables); print('po', _st)
_ET = {}
for _m, _fld in (('accounting/expense_type', 'expenseType'), ('accounting/expense_sub_category', 'subCategory'), ('accounting/expense_sub_sub_category', 'subSubCategory')):
    _d = {}
    for _pk, _f in tables.get(_m, {}).items():
        _d.setdefault(_f.get(_fld), []).append(_pk)
    _ET[_m] = _d
_dup = {}  # duplicate names resolved via cl partitions eSubType__exact=<lowest id>
for _key in [k for k, in db.execute("select key from cl where key like 'cl|accounting/po_budget_item|eSub%Type__exact=%'")]:
    _fld, _id = _key.split('|')[2].split('__exact=')
    for _p, _t in json.loads(db.execute('select data from cl where key=?', (_key,)).fetchone()[0]):
        _dup[(str(_p), _fld)] = _id
_emp_by_name = emp
for _pk, _f in _po.items():
    _n = _po_names.get(_pk)
    if _n:
        for _fld, _m, _v in (('eType', 'accounting/expense_type', _n[0]), ('eSubType', 'accounting/expense_sub_category', _n[1]), ('eSubSubType', 'accounting/expense_sub_sub_category', _n[2])):
            _ids = _ET[_m].get(_v, [])
            if _v == 'None' and not _ids:
                _f[_fld] = None
            elif len(_ids) == 1:
                _f[_fld] = _ids[0]
            elif len(_ids) > 1:
                _lo = min(_ids, key=int)
                _f[_fld] = _lo if (_pk, _fld) in _dup else max(_ids, key=int)
    _pb = _f.pop('_purchasedBy', None)
    if _pb:
        _f['purchasedBy'] = _emp_by_name.get(_pb)
tables['accounting/po_budget_item'] = {}
put('accounting/po_budget_item', [{'pk': k, 'f': v} for k, v in _po.items()])
import build_misc_extra
for _m, _rows in build_misc_extra.build(_FS).items():
    tables[_m] = {}
    put(_m, _rows)
import re as _re3
_si = []
for _u, _h in db.execute("select url, html from pages where url like '/snow/job-overview/%' order by url"):
    for _inv in _re3.findall(r'<td width=130>([^<]+)</td>', _h):
        _si.append((int(_u.split('/')[3]), _inv))
_si.sort(key=lambda x: x[0])
put('snow/snow_invoices', [{'pk': str(n + 1), 'f': {'job': str(jb), 'invoice': iv}} for n, (jb, iv) in enumerate(_si)]); print('snow_invoices', len(_si))
for _app in ('snow', 'lawn'):
    _T = tables['%s/%s_job' % (_app, _app)]
    for _u, _h in db.execute("select url, html from pages where url like ?", ('/%s/job-overview/%%' % _app,)):
        _pk = _u.split('/')[3]
        if _pk not in _T:
            continue
        for _fld, _lab in (('fieldInstructions', 'Field Instructions'), ('officeInstructions', 'Office Instructions')):
            _m = _re3.search(r"<font class='div-heading'>%s</font><br><br>\n(.*?)\n        </td>" % _lab, _h, _re3.S)
            if _m and _m.group(1).strip() == '' and not _T[_pk].get(_fld):
                _T[_pk][_fld] = EXACT_EMPTY
_MONW = {m: i + 1 for i, m in enumerate(['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'])}
# WO isComplete / archived / dateCompleted from the completed-wos and archived list pages
_W = tables['work_orders/work_order']
_r = db.execute("select html from pages where url='/work-orders/completed-wos/'").fetchone()
_nc = 0
if _r:
    for _wid, _iss, _dc in _re3.findall(r"view-details/([^/]+)/'\">\s*<td width=75>[^<]*</td>\s*<td width=100>[^<]*</td>\s*<td width=300>[^<]*</td>\s*<td>(.*?)</td>\s*<td width=100 align=center>[^<]*</td>\s*<td width=100 align=center>\s*([^<]*?)\s*</td>", _r[0], _re3.S):
        if _wid in _W:
            if not _W[_wid].get('isComplete'):
                _W[_wid]['isComplete'] = True; _nc += 1
            if _iss.strip() == '' and not _W[_wid].get('problemDescription'):
                _W[_wid]['problemDescription'] = EXACT_EMPTY
            if _dc and _dc != 'None' and not _W[_wid].get('dateCompleted'):
                _mm = _re3.match(r'(\S+) (\d+), (\d{4})', _dc)
                _W[_wid]['dateCompleted'] = '%s-%02d-%02d' % (_mm.group(3), _MONW[_mm.group(1)], int(_mm.group(2)))
_r = db.execute("select html from pages where url='/work-orders/archived/'").fetchone()
if _r:
    for _wid in _re3.findall(r"view-details/([^/]+)/'", _r[0]):
        if _wid in _W:
            _W[_wid]['archived'] = True
print('wo complete from list page', _nc)
import build_estf
_ec = tables['estimates/estimate_construction']; _maps = {}
for _u, _h in db.execute("select url, html from pages where url like '/estimates/view-details/%'"):
    _m = _re3.search(r'<tr><td>Map</td><td><a href="/static_media/([^"]+)">', _h)
    _pid = _u.split('/')[3]
    if _m and _pid in _ec and _ec[_pid].get('estMap'):
        _maps[str(_ec[_pid]['estMap'])] = {'docfile': _m.group(1)}
put('systems/map', [{'pk': k, 'f': v} for k, v in _maps.items()]); print('systems/map', len(_maps))
_ef, _st = build_estf.build(db); print('estf', _st)
for _m, _rows in _ef.items():
    put(_m, _rows)
_have = {k.split('|', 1)[1] for k, in db.execute("select key from cl where key like 'estf|%'")}
_fb, _st = build_estf.fallback(db, tables, _have); print('estf fallback', _st)
_ex_other = {f['proposalID'] for f in tables['estimates/estimate_other_details'].values()}
for _m, _rows in _fb.items():
    if _m == 'estimates/estimate_other_details':
        _rows = [r for r in _rows if r['f']['proposalID'] not in _ex_other]
    put(_m, _rows)
for m, rows in tables.items():
    json.dump({'model': m, 'rows': [{'pk': pk, 'f': f} for pk, f in rows.items()]},
              open(os.path.join(out, m.replace('/', '.') + '.json'), 'w'))
    print(m, len(rows))
