from django.contrib.auth.decorators import login_required
from django.shortcuts import render


def _my(v):
    """MySQL default collation: case-insensitive, trailing spaces ignored."""
    return (v or '').rstrip().lower()


def _contacts(archived):
    from cpm.contacts.models import Contact, Contact_Trade
    trades = dict(Contact_Trade.objects.values_list('id', 'tradeDescription'))
    cs = list(Contact.objects.filter(isArchived=archived))
    # old MySQL: ORDER BY firstName, lastName (NULL sorts first)
    cs.sort(key=lambda c: (c.firstName is not None, _my(c.firstName), c.lastName is not None, _my(c.lastName), c.id))
    for c in cs:
        c.trade = trades.get(c.tradeType_id, '') if c.tradeType_id is not None else ''
    return cs


@login_required
def all_contacts(request):
    return render(request, 'web/contacts/list.html', {'title': 'All Contacts', 'cs': _contacts(False)})


@login_required
def archived_contacts(request):
    return render(request, 'web/contacts/list.html', {'title': 'Archived Contacts', 'cs': _contacts(True), 'archived': True})


@login_required
def trades(request):
    from cpm.contacts.models import Contact_Trade
    ts = sorted(Contact_Trade.objects.all(), key=lambda t: (_my(t.tradeDescription), t.id))
    return render(request, 'web/contacts/trades.html', {'ts': ts})


@login_required
def show_duplicates(request):
    cs = _contacts(False)
    out = []
    for a, b in zip(cs, cs[1:]):
            if a.isCompany == b.isCompany and a.firstName == b.firstName and a.lastName == b.lastName and (a.firstName or a.lastName):
                out += [a, b]
    return render(request, 'web/contacts/duplicates.html', {'cs': out})
