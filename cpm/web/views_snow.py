from django.apps import apps
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .views_contacts import _my
from .views_syslists import _heapfile


def _rows(model, year):
    out = []
    rk = _heapfile('snowlawn_order.json')
    pre = model._meta.app_label
    for j in model.objects.filter(year=year).select_related('billingContact'):
        c = j.billingContact
        ln = c.lastName if c else ''
        if j.addyIsBilling:
            addr = ' -- %s, %s' % ((c.billingAddress or '') if c else '', (c.billingCity or '') if c else '')
        else:
            addr = '-- %s, %s' % (j.address or '', j.city or '')
        out.append({'id': j.id, 'label': '%s (%s)%s' % (ln, j.year, addr), 'active': j.isActive, 'k': (_my(ln or ''), rk.get(pre + str(j.id), 10**6), j.id)})
    out.sort(key=lambda r: r['k'])
    return out


@login_required
def snow_all(request, year=0):
    return render(request, 'web/snow/all.html', {'jobs': _rows(apps.get_model('snow', 'Snow_Job'), year), 'year': year})


@login_required
def lawn_all(request, year=0):
    return render(request, 'web/snow/lawn_all.html', {'jobs': _rows(apps.get_model('lawn', 'Lawn_Job'), year), 'year': year})


def _overview(request, app, model, kind, title, pk):
    from django.http import Http404
    from .views_reports import clabel
    M = apps.get_model(app, model)
    j = M.objects.filter(pk=pk).select_related('billingContact').first()
    if j is None:
        raise Http404
    c = j.billingContact
    addr, city = (j.address, j.city)
    if j.addyIsBilling and c is not None:
        addr, city = c.billingAddress, c.billingCity
    ctx = {'j': j, 'c': c, 'kind': kind, 'title': title, 'cname': clabel(c),
           'ckind': 'C' if (c is not None and c.isCompany) else 'P',
           'addr': addr or '', 'city': city or '', 'btype': {'M': 'Monthly', 'A': 'Annually'}.get(getattr(j, 'billingType', None), getattr(j, 'billingType', '') or ''), 'invs': _invs(app, j)}
    return render(request, 'web/snow/job_overview.html', ctx)


@login_required
def lawn_overview(request, pk):
    return _overview(request, 'lawn', 'Lawn_Job', 'lawn', 'Lawn', pk)


@login_required
def snow_overview(request, pk):
    return _overview(request, 'snow', 'Snow_Job', 'snow', 'Snow', pk)


def _invs(app, j):
    if app != 'snow':
        return []
    SI = apps.get_model('snow', 'Snow_Invoices')
    out = []
    for si in SI.objects.filter(job=j).select_related('invoice').order_by('id'):
        i = si.invoice
        out.append({'invoiceNum': si.invoice_id, 'desc': '', 'amt': i.amtOS if i is not None else ''})
    return out
