import sqlite3, json, re, html, sys
_SEC = re.compile(r'<font class="div-heading">(Products|Labour|Other Costs)</font><br>\s*<br>\s*<table class="field_container">(.*?)</table>', re.S)
_ROW = re.compile(r'<tr><td>(.*?)</td><td align=right>(.*?)</td></tr>')
db = sqlite3.connect(sys.argv[1]); out = {}
for url, h in db.execute("select url, html from pages where url like '/estimates/view-details/%'"):
    pid = url.split('/')[3]; d = {}
    for sec, body in _SEC.findall(h):
        if sec in ('Products', 'Labour'):
            d[sec[0]] = [html.unescape(n) for n, v in _ROW.findall(body)]
    if d: out[pid] = d
json.dump(out, open(sys.argv[2], 'w'), separators=(',', ':'))
print(len(out))
