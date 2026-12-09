"""Copy every CPM table from a db.sqlite3 backup into the current database (PostgreSQL).

Usage:
    python manage.py migrate
    python manage.py import_sqlite /data/db.sqlite3 [--replace]

The schema must already exist (run `migrate` first). Rows are copied model by
model with their original primary keys, then PostgreSQL sequences are reset so
new rows get fresh ids. Crawled data can hold foreign keys that point to rows the
old site no longer had, so FK checks are switched off during the copy (needs the
database user to be a superuser, which the docker-compose `db` user is).
"""
import time
from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.core.management.color import no_style
from django.db import connections, transaction

SRC = "sqlite_src"
# Rebuilt by `migrate` itself, or not worth carrying over.
SKIP = {"contenttypes.contenttype", "auth.permission", "sessions.session", "admin.logentry"}


class Command(BaseCommand):
    help = "Copy all data from a CPM db.sqlite3 file into the configured database"

    def add_arguments(self, parser):
        parser.add_argument("sqlite_path")
        parser.add_argument("--replace", action="store_true", help="empty each target table first")
        parser.add_argument("--batch", type=int, default=2000)

    def handle(self, sqlite_path, replace, batch, **o):
        dst = connections["default"]
        if dst.vendor == "sqlite":
            raise CommandError("Target DB is SQLite. Set CPM_DB_HOST to import into PostgreSQL, "
                               "or just copy db.sqlite3 next to manage.py.")
        connections.databases[SRC] = {**connections.databases["default"],
                                      "ENGINE": "django.db.backends.sqlite3", "NAME": sqlite_path,
                                      "HOST": "", "PORT": "", "USER": "", "PASSWORD": "", "OPTIONS": {}}
        src = connections[SRC]
        src_tables = set(src.introspection.table_names())

        models = [m for m in apps.get_models(include_auto_created=True)
                  if m._meta.label_lower not in SKIP and not m._meta.proxy and m._meta.managed]
        total, t0 = 0, time.time()
        with transaction.atomic():
            with dst.cursor() as cur:
                cur.execute("SET session_replication_role = replica")  # no FK triggers during copy
                if replace:
                    tables = [m._meta.db_table for m in models]
                    cur.execute("TRUNCATE %s CASCADE" % ", ".join(dst.ops.quote_name(t) for t in tables))
            for m in models:
                table = m._meta.db_table
                if table not in src_tables:
                    self.stdout.write("  skip %s (not in sqlite file)" % table)
                    continue
                try:
                    n = self.copy(m, batch)
                except Exception as e:
                    raise CommandError("Copying %s failed: %s" % (table, e)) from e
                total += n
                self.stdout.write("  %-45s %8d rows" % (table, n))
            with dst.cursor() as cur:
                for sql in dst.ops.sequence_reset_sql(no_style(), models):
                    cur.execute(sql)
                cur.execute("SET session_replication_role = DEFAULT")
        self.stdout.write(self.style.SUCCESS("Done: %d rows in %.0fs" % (total, time.time() - t0)))

    def copy(self, model, batch):
        cols = [f.column for f in model._meta.local_concrete_fields]
        q = connections[SRC].ops.quote_name
        sql = "SELECT %s FROM %s" % (", ".join(q(c) for c in cols), q(model._meta.db_table))
        fields = model._meta.local_concrete_fields
        dst = connections["default"]
        ins = "INSERT INTO %s (%s) VALUES (%s)" % (
            dst.ops.quote_name(model._meta.db_table),
            ", ".join(dst.ops.quote_name(c) for c in cols), ", ".join(["%s"] * len(cols)))
        convs = [self.converter(f) for f in fields]
        n = 0
        with connections[SRC].cursor() as sc, dst.cursor() as dc:
            sc.execute(sql)
            while True:
                rows = sc.fetchmany(batch)
                if not rows:
                    break
                rows = [tuple(c(v) for c, v in zip(convs, r)) for r in rows]
                dc.executemany(ins, rows)
                n += len(rows)
        return n

    @staticmethod
    def converter(field):
        it = field.get_internal_type()
        if it in ("BooleanField", "NullBooleanField"):
            return lambda v: None if v is None else bool(v)
        if it in ("CharField", "TextField"):
            # PostgreSQL text cannot hold NUL bytes.
            return lambda v: v.replace("\x00", "") if isinstance(v, str) else v
        return lambda v: v
