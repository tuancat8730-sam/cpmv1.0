"""Parse /systems/all-systems-all-fields/ (full dump of systems.System as rendered by Django 1.4) -> {systemID: {field: value}}."""
import re, html, sys, json
def parse(h):
    ths = re.findall(r'<th>([^<]*)</th>', h)
    b = h[h.find('<tbody>'):]
    out = {}
    for row in re.findall(r'(?s)<tr[^>]*>(.*?)</tr>', b):
        cells = [html.unescape(c) for c in re.findall(r'(?s)<td[^>]*>(.*?)</td>', row)]
        if len(cells) != len(ths):
            continue
        d = dict(zip(ths, cells))
        out[d['systemID']] = d
    return out
if __name__ == '__main__':
    print(len(parse(open(sys.argv[1], errors='replace').read())))
