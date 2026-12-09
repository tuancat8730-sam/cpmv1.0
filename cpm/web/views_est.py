from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .views_syslists import _heapfile


def _ests(heap):
    from cpm.estimates.models import Estimate_Construction
    from cpm.contacts.models import Contact
    es = list(Estimate_Construction.objects.all())
    C = {c.id: c for c in Contact.objects.filter(id__in={e.owner_id for e in es if e.owner_id is not None})}
    for e in es:
        c = C.get(e.owner_id)
        if e.sysType == 'C':
            e.cust = (c.lastName or '') if c is not None else ''
        elif e.lastName is not None:
            e.cust = '%s, %s' % (e.lastName, e.firstName or '')
        else:
            e.cust = '%s, %s' % ((c.lastName or '', c.firstName or '') if c is not None else ('', ''))
    if heap:
        H = _heapfile('est_heap.json')
        es.sort(key=lambda e: (0, H[e.proposalID], '') if e.proposalID in H else (1, 0, e.proposalID))
    else:
        es.sort(key=lambda e: e.proposalID)
    return es


def _render(request, which, heap):
    es = _ests(heap)
    ctx = {'unsold': [e for e in es if not e.isSold and not e.archived] if which != 'sold' else [],
           'sold': [e for e in es if e.isSold] if which != 'unsold' else [],
           'archived': [e for e in es if e.archived and not e.isSold] if which != 'sold' else []}
    return render(request, 'web/est/list.html', ctx)


@login_required
def all_estimates(request):
    return _render(request, 'all', False)


@login_required
def all_unsold(request):
    return _render(request, 'unsold', True)


@login_required
def all_sold(request):
    return _render(request, 'sold', True)
