"""__str__ for generated models, reproducing CPM 1.0 __unicode__ output (seen in admin lists and FK selects)."""
from django.apps import apps

LABELS = {
    'systems.Controller_Type': lambda o: o.controllerType or '',
    'contacts.Contact': lambda o: ('%s, %s' % (o.lastName or '', o.firstName or '')),
    'staff.Employee': lambda o: ('%s %s' % (o.firstName or '', o.lastName or '')),
    'staff.Position': lambda o: o.positionTitle or '',
    'contacts.Contact_Trade': lambda o: o.tradeDescription or '',
    'systems.SUBD_Tier': lambda o: ('%s - $%s - %s' % (o.pk, o.suPrice, o.description or '')) if o.suPrice else ('%s - %s' % (o.pk, o.description or '')),
}


# Default ordering of FK <select> options (MySQL case-insensitive collation on the old server).
ORDER = {
    'systems.Controller_Type': 'controllerType',
    'staff.Position': 'positionTitle',
}


def ordered(model):
    from django.db.models.functions import Lower
    f = ORDER.get(model._meta.label)
    qs = model.objects.all()
    return qs.order_by(Lower(f)) if f else qs.order_by('pk')


def install():
    for label, fn in LABELS.items():
        try:
            m = apps.get_model(label)
        except LookupError:
            continue
        m.__str__ = (lambda f: (lambda self: f(self)))(fn)
