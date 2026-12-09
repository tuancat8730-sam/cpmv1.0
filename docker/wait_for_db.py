import os
import time

import psycopg

for _ in range(60):
    try:
        psycopg.connect(
            host=os.environ["CPM_DB_HOST"],
            port=os.environ.get("CPM_DB_PORT", "5432"),
            dbname=os.environ.get("CPM_DB_NAME", "cpm"),
            user=os.environ.get("CPM_DB_USER", "cpm"),
            password=os.environ.get("CPM_DB_PASSWORD", ""),
        ).close()
        break
    except Exception:
        time.sleep(1)
else:
    raise SystemExit("PostgreSQL is not reachable")
