import json, os, sqlite3
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render

_CH = {}


def _choices():
    if not _CH:
        p = os.path.join(os.path.dirname(__file__), 'data', 'est_choices.json')
        _CH.update(json.load(open(p)))
    return _CH


def _disp(field, v):
    for k, lab, _ in _choices().get(field, []):
        if k == (v if v is not None else ''):
            return lab
    return v


def _s(v):
    return '' if v is None else v


def _money0(v):
    if v is None:
        return 'None'
    return '{:,}'.format(int(v))


def _contact(c):
    if c is None:
        return None
    return {'name': '%s %s' % (_s(c.firstName), _s(c.lastName)), 'main': _s(c.mainPhone), 'cell': _s(c.cellPhone),
            'office': _s(getattr(c, 'officePhone', '')), 'email': _s(c.emailAddress)}


def _qty(v):
    if v is None:
        return ''
    return '{:,.0f}'.format(v)


@login_required
def view_details(request, pid):
    from cpm.estimates.models import (Estimate_Construction, Estimate_Product_Details, Estimate_Labour_Details,
                                      Estimate_Other_Details)
    try:
        e = Estimate_Construction.objects.get(pk=pid)
    except Estimate_Construction.DoesNotExist:
        raise Http404
    inl = lambda p: {'name': '%s %s' % (_s(getattr(e, p + 'firstName')), _s(getattr(e, p + 'lastName'))),
                     'main': _s(getattr(e, p + 'mainPhone')), 'cell': _s(getattr(e, p + 'cellPhone')),
                     'office': _s(getattr(e, p + 'officePhone')), 'email': _s(getattr(e, p + ('emailAddress' if p == '' else 'email')))}
    owner = _contact(e.owner) or inl('')
    if e.owner_is_ic:
        ic = inl('')
    else:
        ic = _contact(e.install_contact) or inl('ic_')
    mc = inl('') if e.owner_is_mc else (_contact(e.main_contact) or inl('mc_'))
    sc = _contact(e.secondary_contact) or inl('sc_')
    prods = [{'name': d.CID.commonName if d.CID_id else '', 'qty': _qty(d.qty)}
             for d in Estimate_Product_Details.objects.filter(proposalID=e).select_related('CID').order_by('id')]
    labs = [{'name': _disp_lab(d.labourType_id), 'qty': d.qty} for d in Estimate_Labour_Details.objects.filter(proposalID=e).order_by('id')]
    others = [{'name': d.otherItem.otherItem if d.otherItem_id else '', 'price': d.price} for d in Estimate_Other_Details.objects.filter(proposalID=e).select_related('otherItem').order_by('otherItem_id', 'id')]
    ctx = {'e': e, 'pid': pid, 'quote': _money0(e.quoteAmount), 'source': _disp('estimateSource', e.estimateSource),
           'landscaper': (e.landscaperSource.lastName if e.landscaperSource_id else ''),
           'owner': owner, 'ic': ic, 'mc': mc, 'sc': sc, 'prods': prods, 'labs': labs, 'others': others,
           'mechSide': _disp('mechanicalSide', e.mechanicalSide), 'mechWork': _disp('mechanicalWork', e.mechanicalWork),
           'fullAuto': _disp('fullAutomation', e.fullAutomation), 'wireless': _disp('wirelessRainsensor', e.wirelessRainsensor),
           'misc': [(_s(getattr(e, 'miscOption%dSelection' % i)), _disp('miscOption%dSelection' % i, getattr(e, 'miscOption%dSelection' % i)), _s(getattr(e, 'miscOption%d' % i))) for i in (1, 2, 3)],
           'opts': [(_s(getattr(e, 'option%d' % i)), getattr(e, 'option%dPrice' % i)) for i in (1, 2, 3)],
           'tier': _disp('estTierSelection', e.estTierSelection_id) if e.estTierSelection_id is not None else 'None',
           'kind': 'commercial' if e.sysType == 'C' else 'residential',
           'map_name': _mapname(e),
           'sketch_name': os.path.basename(str(e.estSketch.docfile)) if e.estSketch_id else ''}
    oo = _other_order().get(pid)
    if oo:
        ctx['others'].sort(key=lambda o: oo.index('%s|%s' % (o['name'], o['price'])) if '%s|%s' % (o['name'], o['price']) in oo else 99)
    lo = _line_order().get(pid, {})
    for key, k in (('prods', 'P'), ('labs', 'L')):
        names = lo.get(k)
        if names:
            ctx[key] = _page_sort(ctx[key], names)
    return render(request, 'web/est/view_details.html', ctx)


def _page_sort(rows, names):
    pos = {}
    for i, n in enumerate(names):
        pos.setdefault(n, []).append(i)
    def k(r):
        lst = pos.get(r['name'])
        return lst.pop(0) if lst else 10 ** 6
    keyed = [(k(r), j, r) for j, r in enumerate(rows)]
    return [r for _, _, r in sorted(keyed, key=lambda t: (t[0], t[1]))]


_LO = {}


def _line_order():
    if not _LO:
        _LO.update(json.load(open(os.path.join(os.path.dirname(__file__), 'data', 'est_line_order.json'))))
    return _LO


def _disp_lab(v):
    return _disp('labourType', str(v) if v is not None else None)


def _mapname(e):
    from cpm.systems.models import Map
    m = Map.objects.filter(pk=e.estMap_id).first() if e.estMap_id else None
    e.map_file = str(m.docfile) if m else ''
    return os.path.basename(e.map_file)


_OO = {}


def _other_order():
    if not _OO:
        _OO.update(json.load(open(os.path.join(os.path.dirname(__file__), 'data', 'est_other_order.json'))))
    return _OO
