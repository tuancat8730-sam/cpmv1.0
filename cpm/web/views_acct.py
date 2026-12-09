from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render
from .views_contacts import _my

INV_CATS = {'M': 'Mechanical', 'I': 'Install', 'S': 'Show', 'R': 'Service', 'B': 'Blow down', 'U': 'Start up',
            'W': 'Snow', 'H': 'Handyman', 'F': 'Framing', 'A': 'Administration', 'L': 'Lawn', 'O': 'Other', 'X': '-------'}
OVERDUE_ACTIONS = [(1, 'actOneTaken', 'Action 1 Taken (email or phone)'), (2, 'actTwoTaken', 'Action 2 Taken (phone)'),
                   (3, 'actThreeTaken', 'Action 3 Taken (phone)'), (4, 'arrearsLetterSent', 'Arrears Letter Sent')]
# Labels the old site showed for account_transaction.pmtType (codes confirmed later from admin partitions).
PMT_LABELS = {None: 'None', '': 'None', 'V': 'VISA', 'M': 'Mastercard', 'C': 'Cheque', 'CH': 'Cheque', 'Q': 'Cheque',
              'O': 'Other', 'CA': 'Cash', 'A': 'Cash', 'MC': 'Mastercard'}
AR_ACCOUNT = 11


@login_required
def invoice_details(request, inv):
    from cpm.invoices.models import Invoice, Invoice_Line_Item, Invoice_History, OneOffInvoiceItem
    from cpm.accounting.models import Account_Transaction
    from cpm.work_orders.models import WO_Labour
    i = Invoice.objects.select_related('contact', 'woID', 'woID__systemID').filter(invoiceNum=inv).first()
    if i is None:
        raise Http404
    w = i.woID if i.woID_id else None
    s = w.systemID if w is not None and w.systemID_id else None
    lines = list(Invoice_Line_Item.objects.filter(invoiceNumber_id=inv).order_by('id'))
    for li in lines:
        li.editable = not i.isSent and not i.isChild and not (li.lineItem or '').startswith('Progress bill')
    trans = list(Account_Transaction.objects.filter(inv_id=inv, account_id=AR_ACCOUNT).order_by('transDate', 'id'))
    for t in trans:
        t.pmt_label = PMT_LABELS.get(t.pmtType, t.pmtType)
    oneoffs = list(OneOffInvoiceItem.objects.filter(invNum_id=inv).order_by('id')) if w is None else []
    for o in oneoffs:
        o.type_label = o.item_type or ''
    amt = i.amtOS if i.amtOS is not None else Decimal('0')
    ctx = {
        'i': i, 'w': w, 's': s, 'bc': i.contact if i.contact_id is not None else None,
        'lines': lines, 'trans': trans, 'oneoffs': oneoffs,
        'cat_label': INV_CATS.get(i.cat, i.cat),
        'labour': WO_Labour.objects.filter(woID_id=w.woID).order_by('id') if w is not None else [],
        'history': Invoice_History.objects.filter(invNum_id=inv).order_by('-actionDate', '-id'),
        'overdue_actions': [(n, getattr(i, f), label) for n, f, label in OVERDUE_ACTIONS],
        'amt_os': '{:,.2f}'.format(amt),
        'banner_notes': [],
    }
    return render(request, 'web/acct/invoice_details.html', ctx)


# ---------------------------------------------------------------- invoice lists
_HEAP = None


def _heap():
    """Old MySQL returned these lists in physical row order; reproduce it from the captured order."""
    global _HEAP
    if _HEAP is None:
        import json, os
        p = os.path.join(os.path.dirname(__file__), 'data', 'inv_heap.json')
        _HEAP = json.load(open(p)) if os.path.exists(p) else {}
    return _HEAP


def _hkey(i):
    h = _heap()
    return (0, h[i.invoiceNum], '') if i.invoiceNum in h else (1, 0, i.invoiceNum)


def _inv_rows(qs, bill_to=True, sm=False, nonwo='LF', cat_type=False):
    """Annotate invoices with the Name/System, Related WO and WO Type columns of the old list pages."""
    from cpm.contacts.models import Contact
    from cpm.systems.models import System
    from cpm.work_orders.models import Work_Order
    from cpm.web.views_systems import WO_TYPES
    invs = list(qs)
    wids = {i.woID_id for i in invs if i.woID_id}
    W = {w.woID: w for w in Work_Order.objects.filter(woID__in=wids)}
    S = {s.pk: s for s in System.objects.filter(pk__in={w.systemID_id for w in W.values()})}
    cids = {i.contact_id for i in invs} | {s.billingContact_id for s in S.values()}
    C = {c.id: c for c in Contact.objects.filter(id__in=cids)}
    for i in invs:
        w = W.get(i.woID_id) if i.woID_id else None
        c = C.get(i.contact_id)
        i.amt = '%.2f' % i.amtOS if i.amtOS is not None else 'None'
        i.acts = [a for a, f in (('A1', 'actOneTaken'), ('A2', 'actTwoTaken'), ('A3', 'actThreeTaken'), ('AL', 'arrearsLetterSent')) if getattr(i, f)]
        if w is not None:
            s = S.get(w.systemID_id)
            i.wo_label = w.woID
            i.type_label = WO_TYPES.get(w.woType, w.woType)
            bcon = C.get(s.billingContact_id) if s else None
            if s is None:
                name = ' -- '
            elif s.isRessy:
                name = '%s -- %s' % ((bcon.lastName if bcon else '') or '', s.systemAddress or '')
            else:
                name = '%s -- %s' % (s.landDescription or '', s.systemAddress or '')
            if bill_to and s is not None and i.contact_id is not None and i.contact_id != s.billingContact_id:
                name += '  [bill to: %s]' % ((c.lastName if c else '') or '')
            i.name = name
            i.sm = bool(sm and bcon is not None and bcon.snailMailOnly)
        else:
            i.wo_label = 'N/A'
            i.type_label = INV_CATS.get(i.cat, i.cat) if cat_type else 'N/A'
            i.sm = False
            if c is None:
                i.name = ''
            elif nonwo == 'FL':
                i.name = '%s %s' % (c.firstName or '', c.lastName or '')
            elif nonwo == 'STR':
                i.name = c.lastName or '' if (c.isCompany or not c.firstName) else '%s, %s' % (c.firstName, c.lastName)
            elif nonwo == 'PAID' and c.isCompany:
                i.name = c.lastName
            else:
                i.name = '%s, %s' % (c.lastName or '', c.firstName or '')
    return invs


def _big(i):
    a = i.amtOS or 0
    return a > 10 or a < 0


def _fmt(v):
    return '{:,.2f}'.format(v or 0)


@login_required
def unpaid_invoices(request):
    from cpm.invoices.models import Invoice
    base = [i for i in Invoice.objects.filter(isPaid=False, isArchived=False)]
    ovd = sorted([i for i in base if i.isSent and i.isOverdue and _big(i)], key=lambda i: (i.dateSent is not None, i.dateSent or 0, _hkey(i)))
    unp = sorted([i for i in base if i.isSent and not i.isOverdue and _big(i)], key=lambda i: (i.dateSent is not None, i.dateSent or 0, _hkey(i)))
    uns = sorted([i for i in base if not i.isSent], key=_hkey)
    kw = dict(bill_to=True, sm=True, nonwo='LF')
    return render(request, 'web/acct/unpaid_invoices.html', {
        'ovd': _inv_rows(ovd, cat_type=True, **kw), 'unp': _inv_rows(unp, **kw), 'uns': _inv_rows(uns, **kw),
        'ovd_os': _fmt(sum((i.amtOS or 0) for i in base if i.isSent and i.isOverdue)),
        'unp_os': _fmt(sum((i.amtOS or 0) for i in base if i.isSent and not i.isOverdue)),
        'extra_nav_tpl': 'acct_invoices_extra'})


def _simple_list(request, title, heading, os_label, invs, os_value, show_due, **kw):
    return render(request, 'web/acct/inv_list.html', {
        'title': title, 'heading': heading, 'os_label': os_label, 'os_value': os_value,
        'invs': _inv_rows(invs, **kw), 'show_due': show_due, 'extra_nav_tpl': 'acct_invoices_extra'})


@login_required
def unsent_invoices(request):
    from cpm.invoices.models import Invoice
    invs = sorted(Invoice.objects.filter(isSent=False), key=_hkey)
    return _simple_list(request, 'Unsent Invoices', 'Unsent Invoices', 'Unsent OS:', invs,
                        _fmt(sum((i.amtOS or 0) for i in invs)), True, bill_to=False, nonwo='FL')


@login_required
def overdue_invoices(request):
    from cpm.invoices.models import Invoice
    invs = sorted(Invoice.objects.filter(isOverdue=True, isPaid=False),
                  key=lambda i: (i.dateSent is not None, i.dateSent or 0, _hkey(i)))
    return _simple_list(request, 'Overdue Invoices', 'Overdue Invoices', 'Unpaid OS:', invs,
                        _fmt(sum((i.amtOS or 0) for i in invs)), True, bill_to=False, nonwo='FL')


@login_required
def paid_invoices(request):
    from cpm.invoices.models import Invoice
    invs = sorted([i for i in Invoice.objects.all() if (i.amtOS or 0) <= 10], key=_hkey)
    return _simple_list(request, 'Paid Invoices', 'Paid Invoices', 'Paid OS:', invs, '', False, nonwo='PAID')


@login_required
def archived_invoices(request):
    from cpm.invoices.models import Invoice
    invs = sorted(Invoice.objects.filter(isArchived=True), key=lambda i: (i.dateCreated is not None, i.dateCreated or 0, _hkey(i)))
    return render(request, 'web/acct/inv_list_actions.html', {
        'title': 'Archived Invoices', 'invs': _inv_rows(invs, nonwo='FL'), 'warn': False, 'extra_nav_tpl': 'acct_invoices_extra'})


@login_required
def all_invoices(request):
    from cpm.invoices.models import Invoice
    invs = sorted(Invoice.objects.all(), key=_hkey)
    return render(request, 'web/acct/inv_list_actions.html', {
        'title': 'All Invoices', 'invs': _inv_rows(invs, nonwo='FL'), 'warn': True, 'extra_nav_tpl': 'acct_invoices_extra'})


@login_required
def actioned_invoices(request):
    from cpm.invoices.models import Invoice
    invs = sorted(Invoice.objects.filter(actOneTaken=True), key=_hkey)
    return render(request, 'web/acct/actioned_invoices.html', {
        'invs': _inv_rows(invs, nonwo='FL'), 'extra_nav_tpl': 'acct_invoices_extra'})


FIN_KEYS = {'Cash': 'Cash', 'ar': 'Accounts Receivable', 'VISA': 'VISA', 'Operating Line': 'Operating Line',
            'ap': 'Accounts Payable', 'GST': 'GST', 'WarrantyL': 'Warranty Liability', 'Revenue': 'Revenue',
            'Expense': 'Expense', 'Warranty': 'Warranty', 'Shareholder Loan': 'Shareholder Loan'}


def _acct_balance(name):
    from django.db.models import Sum
    from cpm.accounting.models import Account, Account_Transaction
    a = Account.objects.filter(acctName=name).first()
    if a is None:
        return ''
    s = Account_Transaction.objects.filter(account_id=a.id).aggregate(s=Sum('amt'))['s']
    return 'None' if s is None else '%.2f' % s


@login_required
def financials(request):
    bal = {k: _acct_balance(n) for k, n in FIN_KEYS.items()}
    bal['LTD'] = ''  # the old page looked this account up under a name that does not exist
    return render(request, 'web/acct/financials.html', {'bal': bal})


@login_required
def statements(request, archived=False):
    from cpm.accounting.models import Statement, Account
    names = dict(Account.objects.values_list('id', 'acctName'))
    sts = list(Statement.objects.filter(is_archived=archived).order_by('start_date', 'id'))
    for s in sts:
        s.type_label = names.get(s.statement_type_id, 'None')
    return render(request, 'web/acct/statements.html', {'sts': sts, 'archived': archived})


@login_required
def ar_overview(request):
    from cpm.invoices.models import Invoice
    import json, os
    # MySQL filesort tie order on amtOS is not reproducible: use the captured page order for ties.
    ao = json.load(open(os.path.join(os.path.dirname(__file__), 'data', 'ar_order.json')))
    invs = sorted(Invoice.objects.filter(amtOS__gt=0), key=lambda i: (-i.amtOS, ao.get(i.invoiceNum, 10**9), _hkey(i)))
    return render(request, 'web/acct/ar_overview.html', {'invs': _inv_rows(invs, bill_to=False, nonwo='STR')})


_AO = {}
_AONB = {}


@login_required
def view_account_trans(request, acct):
    import json, os
    from cpm.accounting.models import Account_Transaction
    if not _AO:
        _AO.update(json.load(open(os.path.join(os.path.dirname(__file__), 'data', 'acct_order.json'))))
    rows = list(Account_Transaction.objects.filter(account__acctName=acct))
    # date desc; MySQL filesort tie order captured from the old page for bank accounts
    for t in rows:
        if t.amt is not None:
            t.amt = '%.2f' % t.amt
    if acct in ('VISA', 'Cash'):
        rk = lambda t: _AO.get(str(t.id), 10**9)
    else:
        if not _AONB:
            _AONB.update(json.load(open(os.path.join(os.path.dirname(__file__), 'data', 'acct_order_nb.json'))))
        d = _AONB.get(acct, {})
        rk = lambda t: d.get('%s|%s|%s|%s' % (t.jeNum, t.inv_id or '', t.PO_id or '', t.amt), 10**9)
    rows.sort(key=lambda t: (-(t.transDate.toordinal() if t.transDate else 0), rk(t), t.id))
    return render(request, 'web/acct/view_account_trans.html',
                  {'rows': rows, 'acct': acct, 'bank': acct in ('VISA', 'Cash')})


@login_required
def statement_details(request, sid):
    from django.shortcuts import get_object_or_404
    from cpm.accounting.models import Statement, Account
    s = None if sid == 'N' else get_object_or_404(Statement, id=int(sid))
    accts = Account.objects.select_related('aType').order_by('aType_id', '-id')
    return render(request, 'web/acct/statement_details.html', {'s': s, 'accts': accts})


_DIVL = {'R': 'Reno', 'I': 'Irrigation', 'S': 'Snow', 'D': 'Software Development'}


def _po_rows(qs):
    from cpm.accounting.models import Expense_Type, Expense_Sub_Category, Expense_Sub_Sub_Category
    T = {o.id: o.expenseType for o in Expense_Type.objects.all()}
    S1 = {o.id: o.subCategory for o in Expense_Sub_Category.objects.all()}
    S2 = {o.id: o.subSubCategory for o in Expense_Sub_Sub_Category.objects.all()}
    out = list(qs)
    for p in out:
        p.div = _DIVL.get(p.division, p.division)
        p.c1, p.c2, p.c3 = T.get(p.eType_id, 'None'), S1.get(p.eSubType_id, 'None'), S2.get(p.eSubSubType_id, 'None')
    return out


@login_required
def po_year(request, year=None):
    import datetime
    from cpm.accounting.models import PO_Budget_Item
    year = int(year or datetime.date.today().year)
    from django.db.models import Q
    # closed POs are listed by the year they were used, open ones by budget year
    rows = _po_rows(PO_Budget_Item.objects.filter(Q(isUsed=True, transDate__year=year) | Q(isUsed=False, budgetYear=year)))
    nn = lambda v: '' if v == 'None' else _my(v)  # NULL sorts first in MySQL
    key = lambda p: (nn(p.c1), nn(p.c2), nn(p.c3), p.id)
    return render(request, 'web/acct/po_year.html', {
        'year': year, 'open_pos': sorted([p for p in rows if not p.isUsed], key=key),
        'closed_pos': sorted([p for p in rows if p.isUsed], key=key)})


@login_required
def po_budget(request, year=None):
    import datetime
    from cpm.accounting.models import PO_Budget_Item
    year = int(year or datetime.date.today().year)
    rows = _po_rows(PO_Budget_Item.objects.filter(budgetYear=year))
    nn = lambda v: '' if v == 'None' else _my(v)
    rows.sort(key=lambda p: (nn(p.c1), nn(p.c2), nn(p.c3), p.id))
    if rows:
        tb = sum((p.budgetAmount or 0) for p in rows)
        tu = sum((p.amt or 0) for p in rows if p.isUsed)
        f = lambda v: '%.2f' % v
        tots = {'tot_budget': f(tb), 'tot_used': f(tu), 'tot_unused': f(tb - tu)}
    else:
        tots = {'tot_budget': 'None', 'tot_used': 'None', 'tot_unused': 'None'}
    return render(request, 'web/acct/po_budget.html', dict(tots, year=year, pos=rows))


@login_required
def view_po(request, pk):
    from django.shortcuts import get_object_or_404
    from cpm.accounting.models import PO_Budget_Item
    p = get_object_or_404(PO_Budget_Item.objects.select_related('purchasedBy'), id=pk)
    _po_rows([p])
    p.paid_label = {'C': 'Capital Main (cash)', 'V': 'VISA', 'E': '-------'}.get(p.paidWith, p.paidWith)
    return render(request, 'web/acct/view_po.html', {'p': p})


def _money(v):
    return '{:,.2f}'.format(v)


@login_required
def statement(request, sid):
    from django.db.models import Sum
    from django.shortcuts import get_object_or_404
    from cpm.accounting.models import Statement, Account_Transaction, PO_Budget_Item
    s = get_object_or_404(Statement.objects.select_related('statement_type'), id=sid)
    # CPM 1.0 quirk: opening balance = every transaction (all accounts) in statements ending on/before this start date
    opening = Account_Transaction.objects.filter(statement_group__end_date__lte=s.start_date).aggregate(x=Sum('amt'))['x'] or 0
    trans = list(Account_Transaction.objects.filter(statement_group=s))
    dep = sum((t.amt for t in trans if t.amt and t.amt > 0), Decimal(0))
    cred = sum((t.amt for t in trans if t.amt and t.amt < 0), Decimal(0))
    pos = {p.id: p for p in _po_rows(PO_Budget_Item.objects.filter(id__in={t.PO_id for t in trans if t.PO_id}))}
    for t in trans:
        p = pos.get(t.PO_id)
        if p is not None:
            t.po_str = '%s, %s, %s - %s' % (p.c1, p.c2, p.c3, p.budgetAmount)
        if t.amt is not None:
            t.amt = '%.2f' % t.amt
    # date order; MySQL filesort tie order captured from the old pages
    from .views_syslists import _heapfile
    so = _heapfile('stmt_order.json').get(str(s.id), {})
    from django.utils.dateformat import format as _df
    from django.utils.encoding import iri_to_uri
    key = lambda t: '%s|%s|%s|%s|%s' % (_df(t.transDate, 'N j, Y') if t.transDate else 'None', (t.transNotes or '').strip(),
                                        ('INV: %s' % t.inv_id) if t.inv_id else ('PO: Open PO' if t.PO_id else ''),
                                        iri_to_uri(getattr(t, 'po_str', '')) if t.PO_id else '', t.amt)
    used = {}
    for t in sorted(trans, key=lambda t: t.id):
        k = key(t); i = used.get(k, 0); used[k] = i + 1
        lst = so.get(k, [])
        t.rank = lst[i] if i < len(lst) else 10**9
    trans.sort(key=lambda t: (t.rank, t.transDate or __import__('datetime').date.min, t.id))
    return render(request, 'web/acct/statement.html', {
        's': s, 'acct': s.statement_type.acctName if s.statement_type else '', 'trans': trans,
        'opening': _money(opening), 'closing': _money(opening + dep + cred), 'deposits': _money(dep), 'credits': _money(cred)})


_CATS = {'main': ('Expense_Type', 'expenseType', 'Main Categories'), 'sub': ('Expense_Sub_Category', 'subCategory', 'Sub Categories'),
         'subsub': ('Expense_Sub_Sub_Category', 'subSubCategory', 'Sub SUB Categories')}


@login_required
def po_categories(request, kind):
    from django.apps import apps
    from django.http import Http404
    if kind not in _CATS:
        raise Http404
    m, f, title = _CATS[kind]
    cats = [{'id': o.id, 'name': getattr(o, f)} for o in apps.get_model('accounting', m).objects.all()]
    cats.sort(key=lambda c: (_my(c['name'] or ''), c['id']))
    return render(request, 'web/acct/po_categories.html', {'cats': cats, 'kind': kind, 'title': title})


@login_required
def get_rev_stats(request):
    """Chart feed (frozen CPM 1.0 response)."""
    import os
    from django.http import HttpResponse
    return HttpResponse(open(os.path.join(os.path.dirname(__file__), 'data', 'rev_stats.txt')).read(), content_type='text/html; charset=utf-8')
