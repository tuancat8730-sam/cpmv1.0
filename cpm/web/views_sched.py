import calendar
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .views_syslists import _heapfile


@login_required
def recurring_events(request):
    from cpm.schedule.models import Recurring_Event
    H = _heapfile('re_heap.json')
    res = sorted(Recurring_Event.objects.all(), key=lambda r: (0, H[str(r.id)]) if str(r.id) in H else (1, r.id))
    for r in res:
        r.month_label = calendar.month_name[int(r.whichMonth)] if (r.whichMonth or '').isdigit() else 'N/A'
    return render(request, 'web/sched/recurring_events.html', {'res': res})


_ABBR = {'U': 'SU', 'B': 'BD', 'R': 'SR', 'M': 'MEC', 'S': 'SH', 'F': 'F'}


def _sysname(s, C):
    if s is None:
        return ''
    if s.isRessy:
        c = C.get(s.billingContact_id)
        return (c.lastName if c else '') or ''
    return '%s (%s)' % (s.landDescription or '', s.systemAddress or '')


def cal_events_data(kind, start, end):
    """JSON rows of /schedule/get-cal-events/<kind>/ (fullcalendar feed)."""
    import datetime
    from cpm.schedule.models import Schedule_Item
    from cpm.systems.models import System
    from cpm.contacts.models import Contact
    from cpm.work_orders.models import Work_Order
    from zoneinfo import ZoneInfo
    tz = ZoneInfo('America/Edmonton')  # old server compared naive local dates
    d0 = datetime.datetime.fromtimestamp(int(start), tz).date()
    d1 = datetime.datetime.fromtimestamp(int(end), tz).date()
    items = list(Schedule_Item.objects.filter(start__gte=d0, end__lte=d1))
    W = {w.woID: w for w in Work_Order.objects.filter(woID__in={i.woID_id for i in items if i.woID_id})}
    S = {s.pk: s for s in System.objects.filter(pk__in={w.systemID_id for w in W.values()})}
    C = {c.id: c for c in Contact.objects.filter(id__in={s.billingContact_id for s in S.values()})}
    out = []
    f = lambda t: t.strftime('%Y-%m-%d %H:%M:%S') if t else None
    for i in items:
        if i.isMisc or not i.woID_id:
            if not i.isMisc:
                continue
            n = i.notes or ''
            d = {'borderColor': 'black', 'allDay': i.allDay, 'end': f(i.end), 'isMisc': True,
                 'title': n[:15] + '...' if len(n) > 15 else n, 'notePK': i.id, 'sch_class': 'reg-wo',
                 'start': f(i.start), 'order': 1, 'notes': n, 'backgroundColor': i.colorCode,
                 'textColor': '#3D3D45', 'id': i.id}
            if i.recurringDetails_id:
                d['re'] = True
            out.append(d)
            continue
        w = W.get(i.woID_id)
        if w is None:
            continue
        if (kind == 'production') != (w.woType == 'I'):
            continue
        s = S.get(w.systemID_id)
        name = _sysname(s, C)
        if kind == 'production':
            title = 'Install | %s' % name
        else:
            title = '%s | %s | %s' % ((s.routeNum if s else '') or '', _ABBR.get(w.woType, w.woType), name)
        d = {'borderColor': 'black', 'sysName': name, 'inARoute': i.inARoute, 'allDay': i.allDay,
             'end': f(i.end), 'woID': w.woID, 'title': title, 'woComplete': w.isComplete,
             'start': f(i.start), 'isMisc': False, 'id': i.id}
        if w.isComplete:
            d['sch_class'] = 'wo-event-complete'; d['textColor'] = '#B8B8B8'
        elif i.inARoute:
            d['sch_class'] = 'in-route'; d['textColor'] = '#FFFFFF'
        elif w.woType == 'F':
            d['sch_class'] = 'follow_up'
        elif w.hasAppointment or w.fieldSchedulingConsiderations:
            d['sch_class'] = 'sch-cons'
        else:
            d['sch_class'] = 'reg-wo'
        out.append(d)
    return out


@login_required
def get_cal_events(request, kind):
    import json
    from django.http import HttpResponse
    return HttpResponse(json.dumps(cal_events_data(kind, request.GET.get('start', 0), request.GET.get('end', 0))),
                        content_type='application/json')


_RT_LABEL = {'M': 'Mech', 'S': 'Sh', 'F': 'F', 'R': 'Sr'}


def route_items_data(date):
    from cpm.schedule.models import Route, Route_Items, Schedule_Item
    from cpm.systems.models import System
    from cpm.contacts.models import Contact
    from cpm.work_orders.models import Work_Order
    rids = list(Route.objects.filter(routeDate=date).values_list('id', flat=True))
    ris = list(Route_Items.objects.filter(routeID_id__in=rids))
    # ORDER BY position; MySQL filesort tie order captured from the old JSON
    RO = _heapfile('rt_order.json')
    ris.sort(key=lambda r: (r.position if r.position is not None else -1, RO.get(str(r.id), 10**9), r.id))
    SI = {s.id: s for s in Schedule_Item.objects.filter(id__in={r.scheduledWO_id for r in ris})}
    W = {w.woID: w for w in Work_Order.objects.filter(woID__in={s.woID_id for s in SI.values()})}
    S = {s.pk: s for s in System.objects.filter(pk__in={w.systemID_id for w in W.values()})}
    C = {c.id: c for c in Contact.objects.filter(id__in={s.billingContact_id for s in S.values()})}
    out = []
    for r in ris:
        si = SI.get(r.scheduledWO_id)
        w = W.get(si.woID_id) if si else None
        if w is None:
            continue
        s = S.get(w.systemID_id)
        name = _sysname(s, C) if (s is None or s.isRessy) else (s.landDescription or '')
        pos = '%d' % r.position if r.position is not None else 'None'
        lab = _RT_LABEL.get(w.woType)
        title = '[%s] %s | %s%s' % (pos, (s.routeNum if s else '') or '', (lab + ' | ') if lab else '', name)
        wt = w.woType
        if wt == 'B':
            wt = 'BO' if w.postOctBD else ('BS20' if w.postSeptBD else 'BS6')
        notes = si.notes
        d = {'bin': r.routeID_id, 'sysName': name, 'woID': w.woID, 'title': title, 'woType': wt, 'pos': pos,
             'isComplete': w.isComplete, 'rt_item': r.id, 'fieldSchCons': w.fieldSchedulingConsiderations,
             'sch_item': si.id, 'id': r.id, 'schNotes': notes}
        cons = bool(notes)
        if w.woType == 'S':
            d['show'] = 'show'
        if w.woType == 'F':
            cls = 'follow_up'
        elif cons:
            cls = 'sch-cons' + ('-and-ms8' if w.ms8 else '') + ('-and-oct1' if w.woType == 'B' and w.postOctBD else '')
        elif w.woType == 'S':
            cls = 'show'
        elif w.woType == 'M':
            cls = 'mech'
        elif w.woType == 'B':
            cls = 'postOct1' if w.postOctBD else ('postSept20' if w.postSeptBD else 'postSept6')
        elif w.ms8:
            cls = 'ms8'
        else:
            cls = 'reg-wo'
        if cons:
            d['schCons'] = True
        d['sch_class'] = cls
        out.append(d)
    return out


@login_required
def get_route_items(request):
    import json
    from django.http import HttpResponse
    return HttpResponse(json.dumps(route_items_data(request.GET.get('date'))), content_type='application/json')


def _json(data):
    import json
    from django.http import HttpResponse
    return HttpResponse(json.dumps(data), content_type='application/json')


def _ename(e):
    return ('%s %s' % (e.firstName or '', e.lastName or '')) if e else ''


def routes_data(date):
    from cpm.schedule.models import Route
    out = []
    for r in Route.objects.filter(routeDate=date).select_related('lead', 'vehicle').order_by('id'):
        d = {'bin': r.id, 'lead': _ename(r.lead), 'vehicle': r.vehicle.name if r.vehicle_id and r.vehicle else ''}
        d['copilot'] = ('with: %s' % r.copilot) if r.take_copilot else ''
        out.append(d)
    return out


def subd_revenue_data(date):
    """Mirrors CPM 1.0 subd_scheduled_revenue: the same dict is appended once per route item."""
    from cpm.schedule.models import Route, Route_Items, Schedule_Item
    from cpm.work_orders.models import Work_Order
    from cpm.systems.models import System, SUBD_Tier
    out = []
    T = {t.tierNumber: t for t in SUBD_Tier.objects.all()}
    for r in Route.objects.filter(routeDate=date).select_related('lead').order_by('id'):
        d = {'route': str(r.id), 'lead': _ename(r.lead)}
        rev = 0
        for ri in Route_Items.objects.filter(routeID=r).order_by('id'):
            si = Schedule_Item.objects.filter(id=ri.scheduledWO_id).first()
            w = Work_Order.objects.filter(woID=si.woID_id).first() if si else None
            s = System.objects.filter(pk=w.systemID_id).first() if w else None
            t = T.get(s.subdTier_id) if s else None
            if w is not None and t is not None:
                custom = s.subdTier_id == '0'  # tier 0 = custom price on the system
                if w.woType == 'U':
                    rev += (s.customSUPrice if custom else t.suPrice) or 0
                elif w.woType == 'B':
                    rev += (s.customBDPrice if custom else t.bdPrice) or 0
            d['rev'] = str(int(rev))
            out.append(d)
    return out


def available_wos_data(date):
    """Unrouted schedule items on the date (left-hand list of the routes page)."""
    from cpm.schedule.models import Schedule_Item
    out = []
    for si in Schedule_Item.objects.filter(start__date=date, inARoute=False, isMisc=False).exclude(woID__isnull=True).order_by('id'):
        out.append({'sch_item': si.id, 'woID': si.woID_id})
    return out


@login_required
def get_routes(request):
    return _json(routes_data(request.GET.get('date')))


@login_required
def route_subd_revenue(request):
    return _json(subd_revenue_data(request.GET.get('date')))


@login_required
def get_leads(request):
    from cpm.staff.models import Employee
    return _json([{'pk': e.id, 'first_name': e.firstName, 'last_name': e.lastName}
                  for e in Employee.objects.filter(canBeLead=True).order_by('id')])


@login_required
def routes(request, y, m, d):
    import datetime
    from cpm.schedule.models import Route
    day = datetime.date(int(y), int(m), int(d))
    return render(request, 'web/sched/routes.html', {
        'day': day, 'routes': Route.objects.filter(routeDate=day).order_by('id'),
        'prev': day - datetime.timedelta(days=1), 'next': day + datetime.timedelta(days=1)})


_WOTD = {'U': 'Startup', 'B': 'Blowdown', 'R': 'Service', 'M': 'Mechanical', 'S': 'Show', 'F': 'Follow Up', 'I': 'Install'}


def _rt_name(s, C=None):
    from cpm.contacts.models import Contact
    if s is None:
        return ''
    if s.isRessy:
        c = (C or {}).get(s.billingContact_id) if C else Contact.objects.filter(id=s.billingContact_id).first()
        return (c.lastName if c else '') or ''
    return s.landDescription or ''


@login_required
def get_available_wos(request):
    from cpm.schedule.models import Schedule_Item
    from cpm.work_orders.models import Work_Order
    from cpm.systems.models import System
    out = []
    for si in Schedule_Item.objects.filter(start__date=request.GET.get('date'), inARoute=False, isMisc=False).exclude(woID__isnull=True).order_by('id'):
        w = Work_Order.objects.filter(woID=si.woID_id).first()
        if w is None or w.woType == 'I':
            continue
        s = System.objects.filter(pk=w.systemID_id).first()
        name = _rt_name(s)
        lab = _RT_LABEL.get(w.woType)
        out.append({'id': si.id, 'schItem': si.id, 'woID': w.woID, 'woType': w.woType, 'sysName': name,
                    'title': '%s | %s%s' % ((s.routeNum if s else '') or '', (lab + ' | ') if lab else '', name)})
    return _json(out)


@login_required
def get_wo_details(request):
    from cpm.work_orders.models import Work_Order
    from cpm.systems.models import System, SUBD_Tier
    from cpm.contacts.models import Contact
    w = Work_Order.objects.filter(woID=request.GET.get('woID')).first()
    if w is None:
        return _json({})
    s = System.objects.filter(pk=w.systemID_id).first()
    t = SUBD_Tier.objects.filter(pk=s.subdTier_id).first() if s else None
    if w.woType in ('U', 'B') and t is not None:
        custom = s.subdTier_id == '0'
        mins = (s.customSUTime if custom else t.estSUTime) if w.woType == 'U' else (s.customBDTime if custom else t.estBDTime)
        hours = '%s (mins)' % mins if mins is not None else 'none'
    else:
        hours = str(w.numHours) if w.numHours is not None else 'none'
    c = Contact.objects.filter(id=s.primaryContact_id).first() if s else None
    return _json({
        'sysName': _rt_name(s), 'routeNum': s.routeNum if s else None, 'woID': w.woID,
        'contact_type': 'Service Contact', 'contact_name': ('%s %s' % (c.firstName or '', c.lastName or '')).strip() if c else '',
        'contact_main': c.mainPhone if c else '', 'contact_cell': c.cellPhone if c else '',
        'permSUNote': (s.SUInstrPermOffice if s else None) or 'No note on record',
        'permBDNote': (s.BDInstrPermOffice if s else None) or '',
        'schCons': w.schedulingConsiderations or 'No scheduling considerations',
        'fieldSchCons': w.fieldSchedulingConsiderations,
        'numWorkers': str(w.numWorkers) if w.numWorkers is not None else '1',
        'woType': w.woType, 'numHours': hours, 'apt': w.hasAppointment,
        'sysCity': s.systemCity if s else '', 'sysAddy': s.systemAddress if s else '',
        'woTypeDescription': _WOTD.get(w.woType, w.woType), 'problem': w.problemDescription,
    })
