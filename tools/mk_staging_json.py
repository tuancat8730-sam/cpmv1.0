"""Captured /work-orders/startups/staging-area/get-location-systems/ responses -> cpm/web/data/staging_json.json"""
import sqlite3, json
db = sqlite3.connect('/home/user/cpm_data/raw.sqlite')
out = {}
for u, h in db.execute("select url, html from pages where url like '/work-orders/startups/staging-area/get-location-systems/?%'"):
    q = dict(x.split('=') for x in u.split('?')[1].split('&'))
    out['%s|%s' % (q['sb'], q['locID'])] = h
json.dump(out, open('/home/user/cpm10/cpm/web/data/staging_json.json', 'w'))
print(sorted(out))
