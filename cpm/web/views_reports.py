from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .views_syslists import _sh
from .helpers import split_route

WHO_LABEL = {'P': 'Service Contact', 'O': 'Owner/Billing Contact', 'S': 'Secondary Service Contact', 'I': 'Install Contact'}
WHO_FIELD = {'P': 'primaryContact', 'O': 'billingContact', 'S': 'secondaryContact', 'I': 'installContact', 'N': 'noticesContact'}


def clabel(c):
    """str() of a Contact in CPM 1.0: company -> lastName, person -> 'firstName, lastName'; missing -> None."""
    if c is None:
        return 'None'
    if c.isCompany or not c.firstName:
        return c.lastName if c.lastName is not None else ''
    return '%s, %s' % (c.firstName, c.lastName or '')


def _systems():
    from cpm.systems.models import System, Controller_Type, SUBD_Tier
    from cpm.contacts.models import Contact
    ss = sorted(System.objects.all(), key=_sh)
    C = {c.id: c for c in Contact.objects.all()}
    CT = dict(Controller_Type.objects.values_list('id', 'controllerType'))
    T = {t.tierNumber: t for t in SUBD_Tier.objects.all()}
    for s in ss:
        for k, f in WHO_FIELD.items():
            setattr(s, 'c_' + f, C.get(getattr(s, f + '_id')))
        b = s.c_billingContact
        s.label = '%s -- %s' % ((b.lastName if b else '') if s.isRessy else (s.landDescription or ''), s.systemAddress or '')
        s.ct_label = CT.get(s.controllerType_id, 'None') if s.controllerType_id is not None else 'None'
        s.tier = T.get(s.subdTier_id)
    return ss


def _r(request, tpl, **ctx):
    return render(request, 'web/reports/%s.html' % tpl, ctx)


@login_required
def all_contacts(request):
    ss = _systems()
    for s in ss:
        s.cells = [clabel(s.c_billingContact), clabel(s.c_installContact), clabel(s.c_primaryContact), clabel(s.c_secondaryContact)]
    return _r(request, 'all_contacts', ss=ss)


@login_required
def system_contacts(request):
    ss = _systems()
    for s in ss:
        s.cells = [clabel(s.c_billingContact), clabel(s.c_installContact), clabel(s.c_primaryContact), clabel(s.c_secondaryContact), clabel(s.c_noticesContact)]
    return _r(request, 'system_contacts', ss=ss)


@login_required
def client_instructions(request):
    return _r(request, 'client_instructions', ss=_systems())


@login_required
def notices_contact(request):
    ss = _systems()
    for s in ss:
        s.who = WHO_LABEL.get(s.whoGetsNotice, s.whoGetsNotice or '')
        f = WHO_FIELD.get(s.whoGetsNotice)
        s.chosen = clabel(getattr(s, 'c_' + f)) if f else 'None'
        s.notice = clabel(s.c_noticesContact)
    return _r(request, 'notices_contact', ss=ss)


@login_required
def ps20_status(request):
    return _r(request, 'ps20_status', ss=_systems())


@login_required
def show_routes(request):
    ss = _systems()
    for s in ss:
        s.route_base, s.route_index = split_route(s.routeNum)
        s.owner = clabel(s.c_billingContact)
    return _r(request, 'show_routes', ss=ss, nav='systems')


@login_required
def subd_auth(request):
    return _r(request, 'subd_auth', ss=_systems())


@login_required
def subd_prices(request):
    ss = _systems()
    for s in ss:
        if s.subdTier_id == '0':
            s.su, s.bd = s.customSUPrice, s.customBDPrice
        else:
            s.su, s.bd = (s.tier.suPrice, s.tier.bdPrice) if s.tier else ('None', 'None')
    return _r(request, 'subd_prices', ss=ss)


@login_required
def system_controllers(request):
    return _r(request, 'system_controllers', ss=_systems())


@login_required
def notice_contact_emails(request):
    from cpm.systems.models import System
    from .views_syslists import _sh
    rows = []
    for s in sorted(System.objects.select_related('noticesContact'), key=_sh):
        c = s.noticesContact
        if not (s.SUAuthorized or s.BDAuthorized):
            continue
        if c is None:
            rows.append({'name': 'None', 'bd': s.BDAuthorized, 'su': s.SUAuthorized, 'email': ''})
            continue
        name = '%s, %s' % (c.firstName, c.lastName or '') if c.firstName else '%s ' % (c.lastName or '')
        rows.append({'name': name, 'bd': s.BDAuthorized, 'su': s.SUAuthorized, 'email': c.emailAddress or ''})
    return render(request, 'web/reports/notice_contact_emails.html', {'rows': rows})
