"""misc.Map from /management/maps/ and misc.Action_Logger from /management/action-logger/ (captured pages).
pks are synthetic (page order); logger times have minute precision only."""
import os, re, html, datetime

_MON = {m: i + 1 for i, m in enumerate(['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'])}


def _dt14(s):
    m = re.match(r'(\S+) (\d+), (\d{4}), (\d+)(?::(\d+))? ([ap])\.m\.$', s.strip())
    if not m:
        m2 = re.match(r'(\S+) (\d+), (\d{4}), (noon|midnight)$', s.strip())
        if not m2:
            return None
        h = 12 if m2.group(4) == 'noon' else 0
        return datetime.datetime(int(m2.group(3)), _MON[m2.group(1)], int(m2.group(2)), h).isoformat(' ')
    h = int(m.group(4)) % 12 + (12 if m.group(6) == 'p' else 0)
    return datetime.datetime(int(m.group(3)), _MON[m.group(1)], int(m.group(2)), h, int(m.group(5) or 0)).isoformat(' ')


def build(fs):
    out = {}
    fn = os.path.join(fs, 'management/maps/index.html')
    if os.path.exists(fn):
        h = open(fn, errors='replace').read()
        rows = re.findall(r'<li><a href="/static_media/([^"]*)">([^<]*)</a></li>', h)
        out['misc/map'] = [{'pk': str(i + 1), 'f': {'name': html.unescape(n), 'docfile': d}} for i, (d, n) in enumerate(rows)]
    fn = os.path.join(fs, 'management/action-logger/index.html')
    if os.path.exists(fn):
        h = open(fn, errors='replace').read()
        rows = re.findall(r'<tr>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>', h, re.S)
        bad = 0
        lst = []
        for i, (u, p, g, po, w) in enumerate(rows):
            t = _dt14(html.unescape(w))
            bad += t is None
            lst.append({'pk': str(i + 1), 'f': {'usr': html.unescape(u), 'path': html.unescape(p), 'getParams': html.unescape(g),
                                               'postParams': html.unescape(po), 'when': t}})
        out['misc/action_logger'] = lst
        print('action_logger rows', len(lst), 'unparsed times', bad)
    return out
