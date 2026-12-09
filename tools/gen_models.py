"""Generate Django models.py per app from schema.json (parsed from CPM 1.0 admindocs)."""
import json, re, sys, os, collections
schema = json.load(open(sys.argv[1]))
outdir = sys.argv[2]
pkmap = json.load(open(sys.argv[3])) if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else {}
SKIP_APPS = {'auth', 'sites'}
apps = collections.defaultdict(list)
for key, m in schema.items():
    app, model = key.split('.')
    apps[app].append((m['cls'].split('.')[-1], key, m))
# FK target class names
clsname = {k: v['cls'].split('.')[-1] for k, v in schema.items()}
def ftype(f, key, is_pk):
    t = f['type']; name = f['name']
    if 'fk' in f:
        tgt = f['fk']
        tapp, tmodel = tgt.split('.')
        if tgt == 'auth.user': ref = "'auth.User'"
        elif tgt in clsname: ref = "'%s.%s'" % (tapp, clsname[tgt])
        else: ref = "'%s.%s'" % (tapp, tmodel.capitalize())
        rn = "'+'"
        return "models.ForeignKey(%s, null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name=%s)" % (ref, rn)
    pk = ', primary_key=True' if is_pk else ''
    opt = '' if is_pk else ', null=True, blank=True'
    m = re.match(r'String \(up to (\d+)\)', t)
    if m: return "models.CharField(max_length=%s%s%s)" % (m.group(1), pk, opt)
    if t == 'Integer':
        if is_pk and name == 'id': return "models.AutoField(primary_key=True)"
        return "models.IntegerField(primary_key=True)" if is_pk else "models.IntegerField(null=True, blank=True)"
    if t == 'Text': return "models.TextField(null=True, blank=True)"
    if t.startswith('Boolean'): return "models.BooleanField(default=False)"
    if t.startswith('Decimal'): return "models.DecimalField(max_digits=20, decimal_places=%d%s%s)" % (pkmap.get('_dec', {}).get(key + '.' + name, 2), pk, opt)
    if t == 'Date (without time)': return "models.DateField(null=True, blank=True)"
    if t == 'Date (with time)': return "models.DateTimeField(null=True, blank=True)"
    if t == 'E-mail address': return "models.EmailField(max_length=75, null=True, blank=True)"
    if t in ('File', 'Image'): return "models.FileField(max_length=255, null=True, blank=True)"
    if t.startswith('Positive small'): return "models.PositiveSmallIntegerField(null=True, blank=True)"
    if t.startswith('Positive'): return "models.PositiveIntegerField(null=True, blank=True)"
    if t.startswith('Floating'): return "models.FloatField(null=True, blank=True)"
    if t.startswith('Time'): return "models.TimeField(null=True, blank=True)"
    if t.startswith('Big'): return "models.BigIntegerField(null=True, blank=True)"
    if t.startswith('URL'): return "models.URLField(max_length=200, null=True, blank=True)"
    return "models.TextField(null=True, blank=True)  # TODO type: %s" % t
for app, models_ in apps.items():
    if app in SKIP_APPS: continue
    lines = ['# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.', 'from django.db import models', '', '']
    for cls, key, m in models_:
        names = [f['name'] for f in m['fields']]
        pkname = pkmap.get(key) or ('id' if 'id' in names else names[0])
        lines.append('class %s(models.Model):' % cls)
        for f in m['fields']:
            col = ''
            line = '    %s = %s' % (f['name'], ftype(f, key, f['name'] == pkname))
            lines.append(line)
        lines += ['', '    class Meta:', "        db_table = '%s_%s'" % (app, key.split('.')[1]), '', '']
    os.makedirs(os.path.join(outdir, app), exist_ok=True)
    open(os.path.join(outdir, app, 'models.py'), 'w').write('\n'.join(lines))
    for fn in ('__init__.py',):
        p = os.path.join(outdir, app, fn)
        if not os.path.exists(p): open(p, 'w').write('')
print('apps:', sorted(a for a in apps if a not in SKIP_APPS))
