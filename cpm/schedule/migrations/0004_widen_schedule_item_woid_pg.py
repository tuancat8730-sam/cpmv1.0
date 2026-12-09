"""PostgreSQL only: let schedule_item.woID_id hold long text.

In the CPM 1.0 data, "Misc" schedule items keep free text (up to ~850 chars) in
woID instead of a work-order id. SQLite never enforced varchar(25), PostgreSQL
does, so the column becomes text there. The FK has db_constraint=False, so no
constraint depends on the column type. SQLite is left untouched.
"""
from django.db import migrations


def widen(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute('ALTER TABLE "schedule_schedule_item" ALTER COLUMN "woID_id" TYPE text')


class Migration(migrations.Migration):
    dependencies = [
        ("schedule", "0003_alter_lawn_route_year_alter_route_items_position_and_more"),
    ]

    operations = [migrations.RunPython(widen, migrations.RunPython.noop)]
