from django.contrib.auth.decorators import login_required
from django.db.models.functions import Lower
from django.shortcuts import render

from cpm.systems.models import System
from .helpers import split_route


@login_required
def all_systems(request):
    systems = list(System.objects.select_related('billingContact').order_by(Lower('billingContact__lastName'), Lower('billingContact__firstName'), 'systemID'))
    for s in systems:
        s.route_base, s.route_index = split_route(s.routeNum)
    ressy = [s for s in systems if s.isRessy]
    comm = sorted([s for s in systems if not s.isRessy], key=lambda s: (s.landDescription or ''))
    return render(request, 'web/systems/all_systems.html', {'ressy': ressy, 'comm': comm, 'total': len(systems)})


WO_TYPES = {'F': 'Follow Up', 'M': 'Mechanical', 'I': 'Install', 'S': 'Show', 'R': 'Service', 'B': 'Blow down',
            'U': 'Start up', 'W': 'Snow', '4': 'Four'}


def get_system(sid):
    from django.shortcuts import get_object_or_404
    return get_object_or_404(System.objects.select_related(
        'billingContact', 'installContact', 'primaryContact', 'secondaryContact', 'asbuiltFile'), pk=sid)


@login_required
def overview(request, sid):
    from cpm.work_orders.models import Work_Order
    from cpm.invoices.models import Invoice
    from cpm.systems.models import OS_Service, Sticky, Action_Tracker
    import os
    s = get_system(sid)
    s.asbuilt_name = os.path.basename(str(s.asbuiltFile.docfile)) if s.asbuiltFile_id and s.asbuiltFile else ''
    open_wos = list(Work_Order.objects.filter(systemID=s, isComplete=False).order_by('dateWOCreated', 'woID'))
    for w in open_wos:
        w.type_label = WO_TYPES.get(w.woType, w.woType)
    unpaid = Invoice.objects.filter(woID__systemID=s, isPaid=False).order_by('invoiceNum')
    ctx = {
        's': s,
        'os_issues': OS_Service.objects.filter(sys=s, isArchived=False).order_by('dateAdded', 'id'),
        'open_wos': open_wos,
        'unpaid': unpaid,
        'stickies': Sticky.objects.filter(sys=s).select_related('createdBy').order_by('-dateCreated', '-id'),
        'actions': Action_Tracker.objects.filter(sys=s).order_by('-dateOfAction', 'id')[:10],
    }
    return render(request, 'web/systems/overview.html', ctx)


def _tab(request, sid, template, title, **extra):
    s = get_system(sid)
    ctx = {'s': s, 'tab_title': title}
    ctx.update(extra)
    return render(request, template, ctx)


@login_required
def details(request, sid):
    return _tab(request, sid, 'web/systems/details.html', 'Details')


@login_required
def contacts(request, sid):
    return _tab(request, sid, 'web/systems/contacts.html', 'Contacts')


@login_required
def wo_history(request, sid):
    from cpm.work_orders.models import Work_Order
    wos = list(Work_Order.objects.filter(systemID_id=sid).order_by('woID'))
    for w in wos:
        w.type_label = WO_TYPES.get(w.woType, w.woType)
    return _tab(request, sid, 'web/systems/wo_history.html', 'WO History', wos=wos)


@login_required
def inv_history(request, sid):
    from cpm.invoices.models import Invoice
    invs = Invoice.objects.filter(woID__systemID_id=sid).select_related('woID').order_by('invoiceNum')
    return _tab(request, sid, 'web/systems/inv_history.html', 'Invoice History', invs=invs)


@login_required
def at_history(request, sid):
    from cpm.systems.models import Action_Tracker
    actions = Action_Tracker.objects.filter(sys_id=sid).order_by('dateOfAction', 'id')
    return _tab(request, sid, 'web/systems/at_history.html', 'Action Tracker History', actions=actions)


WHO_CHOICES = [('O', 'Owner/Billing Contact'), ('I', 'Install Contact'),
               ('P', 'Service Contact'), ('S', 'Secondary Service Contact')]
NOTE_TYPES = {'I': 'Invoicing Note', 'S': 'Scheduling Note'}


@login_required
def subd(request, sid):
    from cpm.systems.models import su_note, bd_note
    from cpm.work_orders.models import SUBD_History, SUBD_Tracker

    def notes(model):
        rows = list(model.objects.filter(systemID_id=sid).order_by('noteID'))
        for n in rows:
            n.type_label = NOTE_TYPES.get(n.noteType, n.noteType)
            if not n.noteYear and n.noteID:
                n.noteYear = n.noteID[len(sid):len(sid) + 4]
        return rows
    subd_of = dict(SUBD_Tracker.objects.filter(sys_id=sid).values_list('id', 'subd'))
    actions = list(SUBD_History.objects.filter(subdNum_id__in=list(subd_of)).order_by('subdNum_id', 'id'))
    for a in actions:
        a.subd = subd_of.get(a.subdNum_id)
    return _tab(request, sid, 'web/systems/subd.html', 'SUBD', WHO=WHO_CHOICES,
                su_notes=notes(su_note), bd_notes=notes(bd_note), actions=actions)
