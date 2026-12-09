"""Load CPM 1.0 crawl exports (admin change-form records) into the new database.

Usage: python manage.py load_cpm <file> [<file> ...]
Accepts cpm_export_admin__*.json files and cpm_bundle_*.json.gz bundles.
"""
import gzip, json, datetime
from decimal import Decimal, InvalidOperation
from django.apps import apps
from django.core.management.base import BaseCommand
from django.db import models, transaction

APP_MODEL_ALIASES = {}
REPLACE = [False]


def get_model(key):
    app, model = key.replace('/', '.').split('.')
    return apps.get_model(app, model)


def conv(field, raw, f):
    name = field.name
    if isinstance(field, models.DateTimeField):
        if isinstance(raw, str) and len(raw) >= 10 and raw[4] == '-':
            return datetime.datetime.fromisoformat(raw)
        d, t = f.get(name + '_0', ''), f.get(name + '_1', '')
        if not d:
            return None
        return datetime.datetime.fromisoformat(d + ' ' + (t or '00:00:00'))
    if raw is None:
        return None
    if raw == '\x00EMPTY\x00':  # exact empty string seen on an old page (vs NULL)
        return ''
    if isinstance(field, models.BooleanField):
        return raw in (True, 1, '1', 'True', 'true', 'on')
    if raw == '':
        return '' if isinstance(field, (models.CharField, models.TextField)) and not field.null else None
    if isinstance(field, models.ForeignKey):
        return raw
    if isinstance(field, models.DateField):
        return datetime.date.fromisoformat(raw)
    if isinstance(field, models.DecimalField):
        try:
            return Decimal(raw)
        except InvalidOperation:
            return None
    if isinstance(field, (models.IntegerField,)) and not isinstance(field, models.AutoField):
        try:
            return int(Decimal(raw))
        except Exception:
            return None
    if isinstance(field, models.FileField):
        return raw.replace('/static_media/', '', 1) if raw.startswith('/static_media/') else raw
    return raw


def load_rows(model, rows, stdout):
    pk_field = model._meta.pk
    objs, m2m = [], []
    for r in rows:
        f = r['f']
        kw = {}
        for field in model._meta.concrete_fields:
            if field.primary_key and isinstance(field, models.AutoField):
                kw[field.attname] = int(r['pk'])
                continue
            if field.attname in f and field.name not in f:
                f[field.name] = f[field.attname]
            if field.name not in f and not (isinstance(field, models.DateTimeField) and field.name + '_0' in f):
                if field.primary_key:
                    kw[field.attname] = r['pk']
                continue
            kw[field.attname] = conv(field, f.get(field.name), f)
        objs.append(model(**kw))
        for mf in model._meta.many_to_many:
            if mf.name in f:
                m2m.append((r['pk'], mf, f[mf.name]))
    with transaction.atomic():
        if REPLACE[0]:
            model.objects.all().delete()
        model.objects.bulk_create(objs, batch_size=500, ignore_conflicts=True)
        for pk, mf, vals in m2m:
            getattr(model.objects.get(pk=pk), mf.name).set(vals)
    stdout.write('%s: %d rows' % (model._meta.label, len(objs)))


class Command(BaseCommand):
    help = 'Load CPM 1.0 crawl exports'

    def add_arguments(self, parser):
        parser.add_argument('files', nargs='+')
        parser.add_argument('--replace', action='store_true', help='delete existing rows of each model first')

    def handle(self, *args, **o):
        files = o["files"]
        REPLACE[0] = o["replace"]
        for fn in files:
            op = gzip.open if fn.endswith('.gz') else open
            with op(fn, 'rt', encoding='utf-8') as fh:
                data = json.load(fh)
            if 'admin' in data:  # bundle
                for key, block in data['admin'].items():
                    load_rows(get_model(key), block['rows'], self.stdout)
            elif 'model' in data:
                load_rows(get_model(data['model']), data['rows'], self.stdout)
