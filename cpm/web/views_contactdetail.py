from django.apps import apps
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render
from .views_contacts import _my

_CO = {}


def _companies():
    C = apps.get_model('contacts', 'Contact')
    return [(c.id, c.lastName or '') for c in sorted(C.objects.filter(isCompany=True).only('id', 'lastName'), key=lambda c: (_my(c.lastName or ''), c.id))]


def _syslabel(s, C):
    if s.isRessy:
        c = C.get(s.billingContact_id)
        return '%s -- %s' % ((c.lastName or '') if c else '', s.systemAddress or '')
    return '%s -- %s' % (s.landDescription or '', s.systemAddress or '')


def _jobs(model, c):
    out = []
    for j in model.objects.filter(billingContact=c).order_by('id'):
        a, city = (c.billingAddress, c.billingCity) if j.addyIsBilling else (j.address, j.city)
        j.addr = '%s -- %s' % (a or '', city or '')
        out.append(j)
    return out


@login_required
def contact_details(request, ct, pk):
    C = apps.get_model('contacts', 'Contact')
    c = C.objects.filter(pk=pk).first()
    if c is None:
        raise Http404
    S = apps.get_model('systems', 'System')
    A = apps.get_model('systems', 'Action_Tracker')
    T = apps.get_model('contacts', 'Contact_Trade')
    syss = list(S.objects.filter(**{}).filter(
        __import__('django.db.models', fromlist=['Q']).Q(billingContact=c) | __import__('django.db.models', fromlist=['Q']).Q(installContact=c)
        | __import__('django.db.models', fromlist=['Q']).Q(primaryContact=c) | __import__('django.db.models', fromlist=['Q']).Q(secondaryContact=c)))
    CC = {x.id: x for x in C.objects.filter(id__in={s.billingContact_id for s in syss})}
    for s in syss:
        s.label = _syslabel(s, CC)
    key = lambda s: (_my(s.label), s.pk)
    ctx = {'c': c, 'ct': ct, 'heading': (c.lastName or '') if ct == 'C' else '%s, %s' % (c.firstName or '', c.lastName or ''),
           'companies': _companies(), 'trades': [(t.pk, t.tradeDescription) for t in T.objects.order_by('tradeDescription', 'pk')],
           'snow': _jobs(apps.get_model('snow', 'Snow_Job'), c), 'lawn': _jobs(apps.get_model('lawn', 'Lawn_Job'), c),
           'ats': list(apps.get_model('invoices', 'Invoice_History').objects.filter(invNum__contact=c).order_by('actionDate', '-id')),
           'as_owner': sorted([s for s in syss if s.billingContact_id == c.id], key=key),
           'as_install': sorted([s for s in syss if s.installContact_id == c.id], key=key),
           'as_primary': sorted([s for s in syss if s.primaryContact_id == c.id], key=key),
           'as_secondary': sorted([s for s in syss if s.secondaryContact_id == c.id], key=key)}
    from .views_syslists import _heapfile
    ho = _heapfile('contact_hist_order.json').get(str(c.id))
    if ho:
        rk = {h: n for n, h in enumerate(ho)}
        ctx['ats'].sort(key=lambda h: (rk.get(h.id, 10 ** 6), h.actionDate))
    return render(request, 'web/contacts/details.html', ctx)
