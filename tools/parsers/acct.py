"""Rebuild accounting.Account_Transaction rows from:
 - cl|accounting/account_transaction|            (pk + 'Acct -- Type - YYYY-MM-DD: amt', optional 'Inv: X | ' / 'PO: N | ' prefix)
 - cl|...|clearedBank__exact=1 / statement_locked__exact=1 / fiscalYear__exact=Y / statement_group__id__exact=S
 - fe_acct_<name> (front-end account pages: date, createdBy, jeNum, drcr, ref, amt, cleared, notes; pk for bank accts)
Output rows in admin format: {'pk':..., 'f':{field: value}}
"""
import re, datetime, collections

MONTHS = {'jan': 1, 'feb': 2, 'march': 3, 'mar': 3, 'april': 4, 'apr': 4, 'may': 5, 'june': 6, 'jun': 6, 'july': 7, 'jul': 7,
          'aug': 8, 'sept': 9, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12}


def fe_date(s):
    """Django 'N j, Y' format: 'Aug. 24, 2021', 'March 18, 2202', 'May 5, 2019'."""
    m = re.match(r'([A-Za-z]+)\.?\s+(\d+),\s+(\d{4})', s.strip())
    if not m:
        return None
    return '%04d-%02d-%02d' % (int(m.group(3)), MONTHS[m.group(1).lower()], int(m.group(2)))


BASE_RE = re.compile(r'^(?:(Inv|PO): (\S+) \| )?(.+?) -- (.+?) - (\d{4}-\d{2}-\d{2}): (-?[\d.]+)$')


def build(cl, accounts, choices=None):
    """cl: dict of cl/fe keys; accounts: {name: id}."""
    dc_map = {'Debit': 'DR', 'Credit': 'CR'}
    if choices:
        for v, label, _ in choices.get('debitCredit', []):
            if label:
                dc_map[label] = v
    base = cl['cl|accounting/account_transaction|']
    rows = {}
    groups = collections.defaultdict(list)
    for pk, txt in base:
        m = BASE_RE.match(txt)
        if not m:
            rows[pk] = {'pk': pk, 'f': {}, '_unparsed': txt}
            continue
        kind, ref, acct, atype, date, amt = m.groups()
        f = {'account': str(accounts.get(acct, '')), 'transDate': date, 'amt': amt}
        if kind == 'Inv':
            f['inv'] = ref
        elif kind == 'PO':
            f['PO'] = ref
        rows[pk] = {'pk': pk, 'f': f}
        groups[(acct, date, amt)].append(pk)
    # partitions
    for pk in (p for p, _ in cl.get('cl|accounting/account_transaction|clearedBank__exact=1', [])):
        rows[pk]['f']['clearedBank'] = True
    for pk in (p for p, _ in cl.get('cl|accounting/account_transaction|statement_locked__exact=1', [])):
        rows[pk]['f']['statement_locked'] = True
    for k, lst in cl.items():
        m = re.match(r'cl\|accounting/account_transaction\|fiscalYear__exact=(\d+)$', k)
        if m:
            for pk, _ in lst:
                rows[pk]['f']['fiscalYear'] = m.group(1)
        m = re.match(r'cl\|accounting/account_transaction\|statement_group__id__exact=(\d+)$', k)
        if m:
            for pk, _ in lst:
                rows[pk]['f']['statement_group'] = m.group(1)
    # front-end details
    matched = unmatched = 0
    for k, blk in cl.items():
        if not k.startswith('fe_acct_'):
            continue
        acct = blk['account']
        # fe is ordered -transDate; reverse to approximate ascending pk inside ties
        for r in reversed(blk['rows']):
            date = fe_date(r['date'])
            amt = r['amt'].replace(',', '').strip()
            pk = str(r['pk']) if r.get('pk') else None
            if pk is None or pk not in rows:
                g = groups.get((acct, date, amt))
                pk = g.pop(0) if g else None
            elif (acct, date, amt) in groups and pk in groups[(acct, date, amt)]:
                groups[(acct, date, amt)].remove(pk)
            if not pk:
                unmatched += 1
                continue
            matched += 1
            f = rows[pk]['f']
            f['createdBy'] = r['createdBy']
            f['jeNum'] = r['jeNum']
            f['debitCredit'] = dc_map.get(r['drcr'].strip(), r['drcr'].strip())
            f['transNotes'] = r['notes']
            ref = r['ref']
            mm = re.match(r'PO:\s*(\S+)', ref)
            if mm:
                f['PO'] = mm.group(1)
            mm = re.match(r'Invoice:\s*(\S+)', ref)
            if mm:
                f['inv'] = mm.group(1)
    return list(rows.values()), {'matched': matched, 'unmatched_fe': unmatched, 'total': len(rows)}


def parse_account_page(html, acct):
    """Parse /accounting/financials/view-account-trans/<acct>/ raw html into fe rows."""
    from bs4 import BeautifulSoup
    s = BeautifulSoup(html, 'lxml')
    out = []
    for tr in s.find_all('tr', class_='hh'):
        tds = tr.find_all('td', recursive=False)
        if len(tds) < 9:
            continue
        txt = [td.get_text(' ', strip=True) for td in tds]
        m = re.search(r'cleared-bank/(\d+)/', str(tr))
        out.append({'pk': int(m.group(1)) if m else None, 'date': txt[0], 'createdBy': txt[1], 'jeNum': txt[2],
                    'drcr': txt[3], 'ref': txt[4], 'amt': txt[5], 'cleared': txt[6], 'notes': tds[8].get_text()})
    return {'account': acct, 'rows': out}
