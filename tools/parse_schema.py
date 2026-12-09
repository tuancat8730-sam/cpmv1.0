import json, re, sys
d = json.load(open(sys.argv[1]))
out = {}
ent = re.compile(r"\{'data_type': u?(?P<dt>'[^']*'|\"[^\"]*\"),\s*'help_text': (?P<ht>.*?),\s*'name': u?'(?P<name>[^']*)',\s*'verbose': (?P<vb>u?'(?:[^'\\]|\\.)*'|u?\"(?:[^\"\\]|\\.)*\"|<[^>]*>|None)\}", re.S)
for key, v in d['schema'].items():
    txt = v['fields'] or ''
    cls = v['cls'].replace("<class '", '').replace("'>", '')
    fields = []
    for m in ent.finditer(txt):
        name = m.group('name'); dt = m.group('dt')[1:-1]; vb = m.group('vb')
        if '.' in name or dt in ('', 'List'): continue
        if name.endswith('_set') : continue
        rel = re.search(r'href="/admin/doc/models/([\w.]+)/"', vb)
        f = {'name': name, 'type': dt}
        if rel and 'the related' in vb: f['fk'] = rel.group(1)
        fields.append(f)
    out[key] = {'cls': cls, 'fields': fields}
json.dump(out, open(sys.argv[2], 'w'), indent=1)
for k, v in out.items(): print(k, len(v['fields']), [f['name'] for f in v['fields']][:6])
