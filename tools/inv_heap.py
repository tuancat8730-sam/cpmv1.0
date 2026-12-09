"""Derive the old MySQL physical (unordered) row order of invoices from captured list pages.
Writes cpm/web/data/inv_heap.json {invoiceNum: rank}."""
import re, json, sys
A='/home/user/cpm_data/assets_fs/accounting/'
def page(f,k=0):
    h=open(A+f+'/index.html',errors='replace').read()
    secs=re.split(r'section-heading">',h)[1:] or [h]
    return re.findall(r"view-details/([^/]+)/'",secs[k])
rank={n:float(i) for i,n in enumerate(page('paid-invoices'))}
# lists in heap order: actioned, unsent, unpaid-unsent; insert unknowns after their nearest known predecessor
for L in [page('actioned-invoices'), page('unsent-invoices'), page('unpaid-invoices',2)]:
    prev=-1.0; eps=1e-4
    for n in L:
        if n in rank: prev=rank[n]
        else: prev=prev+eps; rank[n]=prev
# remaining (only in date-sorted lists): place by tie neighbours in overdue lists
for L in [page('overdue-invoices'), page('unpaid-invoices',0)]:
    prev=None
    for n in L:
        if n in rank: prev=rank[n]
        elif prev is not None: prev+=1e-5; rank[n]=prev
order=sorted(rank,key=lambda n:rank[n])
json.dump({n:i for i,n in enumerate(order)},open(sys.argv[1],'w'))
print(len(order))
