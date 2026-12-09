"""Merge cpm_bundle_*.json.gz (and cpm_export_admin__*.json) into raw.sqlite: pages(url, status, html), admin(model, pk, f), cl(key, data)."""
import sqlite3, gzip, json, glob, sys, os, base64
FS = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'assets_fs')
db = sqlite3.connect(sys.argv[1])
db.executescript('''create table if not exists pages(url text primary key, status int, html text);
create table if not exists admin(model text, pk text, f text, primary key(model, pk));
create table if not exists cl(key text primary key, data text);
create table if not exists meta(key text primary key, data text);
create table if not exists loaded(fn text primary key);
create table if not exists assets(url text primary key, status int, ct text, b64 text);''')
for fn in sorted(sys.argv[2:]):
    base = os.path.basename(fn)
    if db.execute('select 1 from loaded where fn=?', (base,)).fetchone():
        continue
    d = json.load(gzip.open(fn, 'rt') if fn.endswith('.gz') else open(fn))
    if 'model' in d:
        d = {'admin': {d['model']: d}}
    for m, blk in d.get('admin', {}).items():
        db.executemany('insert or replace into admin values(?,?,?)', [(m, r['pk'], json.dumps(r['f'])) for r in blk['rows'] if 'pk' in r])
    db.executemany('insert or replace into pages values(?,?,?)', [(u, p['status'], p['html']) for u, p in d.get('pages', {}).items()])
    db.executemany('insert or replace into cl values(?,?)', [(k, json.dumps(v)) for k, v in d.get('cl', {}).items()])
    for u, a in d.get('assets', {}).items():
        # write bytes to assets_fs/<url path>; keep only metadata in sqlite
        rel = u.split('?')[0].lstrip('/') or 'index'
        if rel.endswith('/'):
            rel += 'index.html'
        p = os.path.join(FS, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if a.get('b64') is not None:
            with open(p, 'wb') as fh:
                fh.write(base64.b64decode(a['b64']))
        db.execute('insert or replace into assets values(?,?,?,?)', (u, a['status'], a.get('ct'), 'fs:' + rel))
    for k, v in d.get('meta', {}).items():
        db.execute('insert or replace into meta values(?,?)', (k, json.dumps(v)))
    db.execute('insert into loaded values(?)', (base,))
    db.commit()
    print(base, {k: len(v) for k, v in d.items()}, flush=True)
    del d
print('pages', db.execute('select count(*) from pages').fetchone(), 'admin', db.execute('select model,count(*) from admin group by model').fetchall())
