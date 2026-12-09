"""Parsers for CPM 1.0 front-end pages (raw html stored in raw.sqlite)."""
import re, html as H
from bs4 import BeautifulSoup
from acct import fe_date


def section_table(soup, heading):
    """Return the first <table> after a <font class=section-heading> containing heading."""
    for f in soup.find_all('font', class_='section-heading'):
        if heading.lower() in f.get_text().lower():
            return f.find_next('table')
    return None


def rows_of(table):
    out = []
    if table is None:
        return out
    for tr in table.find_all('tr'):
        tds = tr.find_all('td', recursive=False)
        if tds:
            out.append(tds)
    return out


def yn(s):
    s = s.strip().lower()
    return {'yes': 'Y', 'no': 'N', 'true': 'Y', 'false': 'N'}.get(s, s)


def parse_wo(html):
    s = BeautifulSoup(html, 'lxml')
    res = {'labour': [], 'products': [], 'pics': [], 'actions': []}
    for tds in rows_of(section_table(s, 'Work Completed')):
        if len(tds) < 6:
            continue
        res['labour'].append({'dateOfWork': fe_date(tds[0].get_text()), 'lead': tds[1].get_text(strip=True),
                              'numWorkers': tds[2].get_text(strip=True), 'numHours': tds[3].get_text(strip=True),
                              'taskCompleted': tds[4].get_text(), 'isWarranty': tds[5].get_text(strip=True)})
    for tds in rows_of(section_table(s, 'Product Used')):
        if len(tds) < 4:
            continue
        res['products'].append({'cid': tds[0].get_text(strip=True), 'qty': tds[2].get_text(strip=True),
                                'isWarranty': tds[3].get_text(strip=True)})
    for a in s.find_all('a', href=re.compile(r'(wopics|static_media/wo)', re.I)):
        res['pics'].append(a['href'])
    t = section_table(s, 'Action Tracker')
    for tds in rows_of(t):
        if len(tds) >= 3:
            res['actions'].append({'date': fe_date(tds[0].get_text()), 'user': tds[1].get_text(strip=True),
                                   'notes': (tds[2].get('title') or tds[2].get_text())})
    return res


AT_ROW = re.compile(r'<tr>\s*<td>([^<]*)</td>\s*<td title=(.*?)>[^<]*</td>\s*<td align=center>([^<]*)</td>\s*</tr>', re.S)


def parse_at_history(html):
    """systems/system-detail/at-history/<sys>/ -> list of (date, notes, user); title attr is unquoted in source."""
    out = []
    for m in AT_ROW.finditer(html):
        out.append({'date': fe_date(m.group(1)), 'notes': H.unescape(m.group(2)), 'user': m.group(3).strip()})
    return out


def parse_invoice(html):
    s = BeautifulSoup(html, 'lxml')
    res = {'lines': [], 'payments': [], 'actions': [], 'basics': {}}
    for tr in s.find_all('tr', class_='hh'):
        tds = tr.find_all('td', recursive=False)
        if len(tds) == 2 and 'itemPrice' in (tds[1].get('class') or []):
            res['lines'].append({'lineItem': tds[0].get_text().rstrip('\n ').rstrip(), 'lineItemPrice': tds[1].get_text(strip=True)})
        elif len(tds) == 4 and 'trans' in (tds[3].get('class') or []):
            res['payments'].append({'date': fe_date(tds[0].get_text()), 'desc': tds[1].get_text(strip=True),
                                    'pmtType': tds[2].get_text(strip=True), 'amt': tds[3].get_text(strip=True)})
    for f in s.find_all('font', class_='div-heading'):
        if 'Action Tracker' in f.get_text():
            t = f.find_next('table')
            for tr in t.find_all('tr'):
                tds = tr.find_all('td', recursive=False)
                if len(tds) == 3:
                    res['actions'].append({'date': fe_date(tds[0].get_text()), 'user': tds[1].get_text(strip=True), 'action': tds[2].get_text()})
    for tr in s.find_all('tr'):
        tds = tr.find_all('td', recursive=False)
        if len(tds) >= 2:
            k = tds[0].get_text(strip=True)
            if k in ('For System', 'Related WO', 'Sent By', 'Sent On', 'Bill To', 'Billing Address', 'Billing City', 'Billing Province', 'Billing Postal Code', 'Email Address', 'Snail Mail Only?') and k not in res['basics']:
                a = tds[1].find('a')
                res['basics'][k] = a['href'] if a and a.get('href') else tds[1].get_text(strip=True)
    return res
