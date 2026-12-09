from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .views_contacts import _my


@login_required
def staff(request):
    from cpm.staff.models import Employee, Position
    pos = dict(Position.objects.values_list('id', 'positionTitle'))
    es = list(Employee.objects.order_by('id'))
    for e in es:
        e.pos = pos.get(e.positionHeld_id, '') if e.positionHeld_id is not None else 'None'
    return render(request, 'web/mgmt/staff.html', {'es': es, 'extra_nav': [('/management/new-staff-record/', 'Add New Employee')]})


@login_required
def labour(request):
    from cpm.labour.models import Labour_Costs
    ls = Labour_Costs.objects.order_by('id')
    return render(request, 'web/mgmt/labour.html', {'ls': ls, 'extra_nav': [('/management/labour/details/N/', 'Add Labour Record')]})


@login_required
def positions(request):
    from cpm.staff.models import Position
    ps = sorted(Position.objects.all(), key=lambda p: (_my(p.positionTitle), p.id))
    return render(request, 'web/mgmt/positions.html', {'ps': ps, 'extra_nav': [('/management/position-details/new/', 'Add New Position')]})


@login_required
def vehicles(request):
    from cpm.schedule.models import Vehicle
    vs = Vehicle.objects.order_by('id')
    return render(request, 'web/mgmt/vehicles.html', {'vs': vs, 'extra_nav': [('/management/new-vehicle-record/', 'Add New Vehicle')]})


@login_required
def inventory(request):
    from cpm.products.models import Product
    ps = sorted(Product.objects.all(), key=lambda p: _my(p.CID))
    return render(request, 'web/mgmt/inventory.html', {'ps': ps})


@login_required
def paragraphs(request):
    from cpm.misc.models import Paragraph
    return render(request, 'web/mgmt/paragraphs.html', {'ps': Paragraph.objects.exclude(paraText='Carriage Return').order_by('id')})


@login_required
def notices(request):
    from cpm.misc.models import Notice
    from cpm.work_orders.models import SUBD_Location
    ns = sorted(Notice.objects.select_related('location'), key=lambda n: (_my(n.noticeName), n.id))
    locs = SUBD_Location.objects.filter(id__in=[3, 4, 5, 6]).order_by('id')
    return render(request, 'web/mgmt/notices.html', {'notices': ns, 'locs': locs})


@login_required
def action_logger(request):
    from cpm.misc.models import Action_Logger
    return render(request, 'web/mgmt/action_logger.html', {'rows': Action_Logger.objects.order_by('id')})


@login_required
def maps(request):
    from cpm.misc.models import Map
    return render(request, 'web/mgmt/maps.html', {'maps': Map.objects.order_by('id')})


_EHC = {}


def _EH():
    if not _EHC:
        import json, os
        _EHC.update(json.load(open(os.path.join(os.path.dirname(__file__), 'data', 'est_heap.json'))))
    return _EHC


@login_required
def other(request):
    from cpm.estimates.models import Estimate_Construction
    ests = sorted(Estimate_Construction.objects.filter(adjustInvoice=True), key=lambda e: (_my(e.siteAddress), _EH().get(e.proposalID, 10**9)))
    return render(request, 'web/mgmt/other.html', {'ests': ests})


@login_required
def settings_page(request):
    from cpm.misc.models import CPM_Settings
    return render(request, 'web/mgmt/settings.html', {'cs': CPM_Settings.objects.first()})
