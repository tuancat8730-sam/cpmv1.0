from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .views_contacts import _my


@login_required
def controllers(request):
    from cpm.systems.models import Controller_Type
    cs = sorted(Controller_Type.objects.all(), key=lambda c: (_my(c.controllerType), c.id))
    return render(request, 'web/syslists/controllers.html', {'cs': cs, 'sys_cur': 'controllers'})


@login_required
def tiers(request):
    from cpm.systems.models import SUBD_Tier
    ts = sorted(SUBD_Tier.objects.all(), key=lambda t: _my(t.tierNumber))
    return render(request, 'web/syslists/tiers.html', {'ts': ts, 'sys_cur': 'tiers'})


@login_required
def trades(request):
    from cpm.contacts.models import Contact_Trade
    ts = sorted(Contact_Trade.objects.all(), key=lambda t: (_my(t.tradeDescription), t.id))
    return render(request, 'web/syslists/trades.html', {'ts': ts})


_SH = None
_HF = {}


def _heapfile(name):
    import json, os
    if name not in _HF:
        p = os.path.join(os.path.dirname(__file__), 'data', name)
        _HF[name] = json.load(open(p)) if os.path.exists(p) else {}
    return _HF[name]


def _sh(s):
    """Old MySQL row order of systems (captured from the all-notes page); new systems go last."""
    global _SH
    if _SH is None:
        import json, os
        p = os.path.join(os.path.dirname(__file__), 'data', 'sys_heap.json')
        _SH = json.load(open(p)) if os.path.exists(p) else {}
    k = s.systemID
    return (0, _SH[k], '') if k in _SH else (1, 0, k)


@login_required
def needs_po(request):
    from cpm.systems.models import System
    ss = sorted(System.objects.filter(needsPO=True).select_related('primaryContact', 'subdTier'), key=_sh)
    return render(request, 'web/syslists/needs_po.html', {'ss': ss, 'sys_cur': 'needs-po'})


@login_required
def missing_info(request):
    from cpm.systems.models import System
    ss = sorted(System.objects.filter(noWorkRequired=False, SUAuthorized=False).select_related('billingContact'), key=_sh)
    return render(request, 'web/syslists/missing_info.html', {'ss': ss})


@login_required
def os_service_issues(request):
    from cpm.systems.models import OS_Service, System
    S = {s.systemID: s for s in System.objects.select_related('billingContact')}
    os_ = list(OS_Service.objects.all())
    for o in os_:
        o.s = S.get(o.sys_id)
    H = _heapfile('os_heap.json')
    os_.sort(key=lambda o: (0, H[str(o.id)]) if str(o.id) in H else (1, o.id))
    return render(request, 'web/syslists/os_service.html', {'os': os_, 'sys_cur': 'os'})


def _season():
    from cpm.misc.models import CPM_Settings
    st = CPM_Settings.objects.first()
    return str(getattr(st, 'season', '') or '').split('.')[0]


@login_required
def all_notes(request):
    from collections import defaultdict
    from cpm.systems.models import System, su_note, bd_note
    season = _season()
    ss = sorted(System.objects.select_related('billingContact'), key=_sh)
    su, bd = defaultdict(list), defaultdict(list)
    for d, M in ((su, su_note), (bd, bd_note)):
        for n in M.objects.filter(noteYear=season).order_by('noteID'):
            d[n.systemID_id].append(n)
    for s in ss:
        s.su_once, s.bd_once = su.get(s.systemID, []), bd.get(s.systemID, [])
    return render(request, 'web/syslists/all_notes.html', {'ss': ss, 'season': season})


@login_required
def all_systems_all_fields(request):
    from cpm.systems.models import System
    import datetime
    fields = [f for f in System._meta.fields]
    names = [f.name for f in fields]

    def r(v):
        if v is None:
            return 'None'
        if isinstance(v, (datetime.date, datetime.datetime)):
            return v.isoformat()
        return str(v)
    ss = sorted(System.objects.all(), key=_sh)
    rows = [[r(getattr(s, f.attname)) for f in fields] for s in ss]
    return render(request, 'web/syslists/all_fields.html', {'names': names, 'rows': rows})


@login_required
def all_perm_notes(request):
    from cpm.systems.models import System
    ss = sorted(System.objects.select_related('billingContact'), key=_sh)
    return render(request, 'web/syslists/all_perm_notes.html', {'ss': ss, 'total': len(ss)})


@login_required
def static_page(request, tpl):
    """Pages with no database content: kept verbatim from the captured CPM 1.0 page."""
    return render(request, 'web/static_pages/%s.html' % tpl)


@login_required
def descriptions(request, kind):
    from cpm.systems.models import System
    ss = sorted(System.objects.select_related('billingContact'), key=_sh)
    f = 'controllerLocation' if kind == 'C' else 'shutoffLocation'
    for s in ss:
        s.desc = getattr(s, f)
    return render(request, 'web/syslists/descriptions.html', {'ss': ss, 'title': 'Controller Location Descriptions' if kind == 'C' else 'Shutoff Location Descriptions'})
