from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render


@login_required
def view_details(request, wo):
    from cpm.work_orders.models import Work_Order, WO_Labour, WO_Product_Used, WOPictures
    from cpm.invoices.models import Invoice
    from cpm.systems.models import Action_Tracker, OS_Service
    w = Work_Order.objects.select_related('systemID', 'systemID__billingContact', 'finishLead').filter(woID=wo).first()
    if w is None:
        raise Http404
    ctx = {
        'w': w, 's': w.systemID,
        'pics': WOPictures.objects.filter(wo_id=wo).select_related('pic').order_by('id'),
        'invs': Invoice.objects.filter(woID_id=wo).order_by('invoiceNum'),
        'labour': WO_Labour.objects.filter(woID_id=wo).select_related('leadWorker').order_by('id'),
        'products': WO_Product_Used.objects.filter(woID_id=wo).select_related('cid').order_by('id'),
        'os_issues': OS_Service.objects.filter(sys_id=w.systemID_id, isArchived=False).order_by('dateAdded', 'id') if w.woType == 'U' else [],
        'actions': Action_Tracker.objects.filter(wo_id=wo).order_by('dateOfAction', 'id'),
    }
    return render(request, 'web/wos/view_details.html', ctx)


WHO = {'O': 'billingContact', 'I': 'installContact', 'P': 'primaryContact', 'S': 'secondaryContact'}


@login_required
def subd_tracker_details(request, tid):
    from cpm.work_orders.models import SUBD_Tracker, SUBD_History
    t = SUBD_Tracker.objects.select_related('sys').filter(id=tid).first()
    if t is None:
        raise Http404
    s = t.sys
    from cpm.misc.models import CPM_Settings
    st = CPM_Settings.objects.first()
    c = s.billingContact if s is not None and s.billingContact_id is not None else None
    return render(request, 'web/wos/subd_tracker_details.html', {
        't': t, 's': s, 'c': c, 'season': str(getattr(st, 'season', '') or '').split('.')[0],
        'actions': SUBD_History.objects.filter(subdNum_id=t.id).order_by('id'),
    })


def _open_wos(types):
    from cpm.work_orders.models import Work_Order
    from cpm.web.views_systems import WO_TYPES
    wos = list(Work_Order.objects.filter(woType__in=types, isComplete=False, archived=False)
               .select_related('systemID', 'systemID__billingContact'))
    wos.sort(key=lambda w: (w.dateWORequired is None, w.dateWORequired or w.dateWOCreated, w.dateWOCreated, w.woID))
    for w in wos:
        w.type_label = WO_TYPES.get(w.woType, w.woType)
    return wos


@login_required
def service(request):
    return render(request, 'web/wos/service.html', {'wos': _open_wos(['R', 'M', 'S']), 'extra_nav': [('/work-orders/create-wo/R/None/?next=/work-orders/service/', 'Create Service Call')]})


@login_required
def installs(request):
    return render(request, 'web/wos/wo_list_simple.html', {'wos': _open_wos(['I']), 'title': 'Installs'})


@login_required
def follow_ups(request):
    return render(request, 'web/wos/wo_list_simple.html', {'wos': _open_wos(['F']), 'title': 'Follow Ups', 'extra_nav': [('/work-orders/create-wo/F/None/?next=/work-orders/follow-ups/', 'Create Follow Up')]})


def _eff_price(s, kind):
    if s is None:
        return 0
    if s.subdTier_id == '0':
        v = s.customSUPrice if kind == 'SU' else s.customBDPrice
    else:
        t = s.subdTier if s.subdTier_id is not None else None
        v = (t.suPrice if kind == 'SU' else t.bdPrice) if t is not None else None
    return v or 0


def _rev_list(request, types, title, rev_label, kind, show_left=False, show_reason=False, extra=None, sub=None, timeline_label=None):
    wos = _open_wos(types)
    rev = sum(_eff_price(w.systemID, kind) for w in wos)
    rev_s = '{:.2f}'.format(rev) if wos else '0'
    return render(request, 'web/wos/wo_list_rev.html', {
        'wos': wos, 'title': title, 'rev_label': rev_label, 'rev': rev_s, 'show_left': show_left,
        'show_reason': show_reason, 'extra_nav': extra, 'sub': sub, 'timeline_label': timeline_label})


@login_required
def other_wos(request):
    return _rev_list(request, ['F'], 'Other Work Orders', 'Rev in Other WOs', 'SU',
                     extra=[('/work-orders/startups/staging-area/', 'Create WO')])


@login_required
def startup_wos(request):
    return _rev_list(request, ['U'], 'Startups', 'Rev in SU WOs', 'SU', show_left=True, show_reason=True, sub='startups')


@login_required
def blowdown_wos(request):
    return _rev_list(request, ['B'], 'Blowdowns', 'Rev in BD WOs', 'BD', show_left=True, show_reason=True, sub='blowdowns', timeline_label='Time Frame')


@login_required
def ready_for_invoice(request):
    from cpm.work_orders.models import Work_Order
    from cpm.web.views_systems import WO_TYPES
    wos = list(Work_Order.objects.filter(isComplete=True, invoiceCreated='N', archived=False)
               .select_related('systemID', 'systemID__billingContact').order_by('dateCompleted', 'woID'))
    for w in wos:
        w.type_label = WO_TYPES.get(w.woType, w.woType)
    return render(request, 'web/wos/ready_for_invoice.html', {'wos': wos})


@login_required
def need_pos(request):
    from cpm.work_orders.models import Work_Order
    from cpm.web.views_systems import WO_TYPES
    wos = list(Work_Order.objects.filter(isComplete=False, archived=False, systemID__needsPO=True)
               .exclude(poNumber__gt='')
               .select_related('systemID', 'systemID__billingContact', 'systemID__primaryContact', 'systemID__subdTier')
               .order_by('woID'))
    for w in wos:
        w.type_label = WO_TYPES.get(w.woType, w.woType)
    return render(request, 'web/wos/need_pos.html', {'wos': wos, 'extra_nav': [('/work-orders/create-wo/R/None/?next=/work-orders/need-pos/', 'Create Service Call')]})


@login_required
def staging_all(request, subd):
    from cpm.work_orders.models import SUBD_Tracker
    from cpm.misc.models import CPM_Settings
    from cpm.contacts.models import Contact
    st = CPM_Settings.objects.first()
    ts = list(SUBD_Tracker.objects.filter(ssn=st.season if st else None, subd=subd).select_related('sys', 'curr_loc').order_by('id'))
    C = {c.id: c for c in Contact.objects.filter(id__in={t.sys.billingContact_id for t in ts if t.sys_id})}
    from .views_syslists import _heapfile
    ov = _heapfile('staging_loc_override.json')
    rows = []
    for t in ts:
        s = t.sys
        if s is None:
            name = ''
        elif s.isRessy:
            c = C.get(s.billingContact_id)
            name = '%s -- %s' % ((c.lastName or '') if c else '', s.systemAddress or '')
        else:
            name = '%s -- %s' % (s.landDescription or '', s.systemAddress or '')
        loc = 'Cancelled/Declined' if t.cancelled else (t.curr_loc.location if t.curr_loc_id else '')
        rows.append({'id': t.id, 'name': name, 'loc': ov.get(str(t.id), loc)})
    return render(request, 'web/wos/staging_all%s.html' % ('' if subd == 'U' else '_bd'), {'rows': rows, 'title': 'Startups' if subd == 'U' else 'Blowdowns'})


@login_required
def staging_location_systems(request):
    """JSON feed of the staging-area page (frozen CPM 1.0 responses; conflicts logic not re-implemented)."""
    from django.http import HttpResponse
    from .views_syslists import _heapfile
    d = _heapfile('staging_json.json')
    key = '%s|%s' % (request.GET.get('sb', ''), request.GET.get('locID', ''))
    return HttpResponse(d.get(key, '[]'), content_type='application/json')


def _wo_list(**flt):
    from cpm.work_orders.models import Work_Order
    from cpm.web.views_systems import WO_TYPES
    wos = list(Work_Order.objects.filter(**flt).select_related('systemID', 'systemID__billingContact').order_by('woID'))
    for w in wos:
        w.type_label = WO_TYPES.get(w.woType, w.woType)
    return wos


@login_required
def completed_wos(request):
    return render(request, 'web/wos/completed.html', {'wos': _wo_list(isComplete=True), 'full': True, 'title': 'Completed Work Orders'})


@login_required
def archived_wos(request):
    return render(request, 'web/wos/completed.html', {'wos': _wo_list(archived=True), 'full': False, 'title': 'Archived Work Orders'})
