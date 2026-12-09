# CPM 10: deploying to AWS (read-only phase)

This is the Django 5.2 rebuild of CPM 1.0. Phase 1 is read-only: every page is a GET view, and edit and create forms come in phase 2.

## What you need

- **Code:** this folder, `cpm10/`.
- **Data:**
  - `db.sqlite3` (about 84 MB): all migrated tables, built by `cpm_tools/build_all.py` and `manage.py load_cpm`.
  - `static_media/`: CSS and JS, plus uploaded files such as asbuilts, sketches, maps, WO pictures and docfiles (about 2.5 GB).
  - Both of these are rebuilt from the `cpm_bundle_*.json.gz` files with `cpm_tools/merge_bundles.py` followed by `build_all.py`.

## Recommended AWS layout

| Piece | Service |
|---|---|
| App server | 1× EC2 t3.small (Ubuntu 24.04), gunicorn + nginx |
| Database | SQLite on the instance (simplest), or RDS PostgreSQL 16 (db.t4g.micro) |
| Uploaded files | EBS disk on the instance (`/srv/cpm/static_media`), with a daily snapshot. S3 sync is optional |
| HTTPS | Certbot (Let's Encrypt) on nginx, or an ALB with an ACM certificate |

## Steps

1. Set up the server:
   ```
   sudo apt update && sudo apt install -y python3-venv nginx
   sudo mkdir -p /srv/cpm && sudo chown $USER /srv/cpm
   ```
2. Copy the code and the media:
   ```
   rsync -a cpm10/ /srv/cpm/app/
   rsync -a static_media/ /srv/cpm/static_media/
   ```
3. Create a virtual environment:
   ```
   python3 -m venv /srv/cpm/venv && /srv/cpm/venv/bin/pip install -r /srv/cpm/app/requirements.txt
   ```
4. Create `/srv/cpm/env` with these variables:
   - `CPM_SECRET_KEY=<a long random string>`
   - `CPM_DEBUG=0`
   - `CPM_ALLOWED_HOSTS=cpm.example.com`
   - `CPM_MEDIA_ROOT=/srv/cpm/static_media`
   - `CPM_STATIC_ROOT=/srv/cpm/static`
   - For PostgreSQL only: `CPM_DB_HOST`, `CPM_DB_NAME`, `CPM_DB_USER` and `CPM_DB_PASSWORD`.
5. Load the data:
   - With SQLite, copy `db.sqlite3` to `/srv/cpm/app/`.
   - With PostgreSQL, run:
     ```
     set -a; . /srv/cpm/env; set +a
     cd /srv/cpm/app && ../venv/bin/python manage.py migrate
     ../venv/bin/python manage.py load_cpm --replace /path/to/out/*.json
     ```
6. Create the user accounts. CPM 1.0 passwords were not migrated, so each person gets a new password:
   ```
   ../venv/bin/python manage.py createsuperuser
   ```
   Add the other staff accounts in `/admin/`.
7. Run gunicorn as a systemd unit (`/etc/systemd/system/cpm.service`):
   ```
   [Service]
   EnvironmentFile=/srv/cpm/env
   WorkingDirectory=/srv/cpm/app
   ExecStart=/srv/cpm/venv/bin/gunicorn cpm.wsgi -b 127.0.0.1:8000 -w 3
   Restart=always
   [Install]
   WantedBy=multi-user.target
   ```
8. Configure nginx:
   ```
   server {
     server_name cpm.example.com;
     client_max_body_size 20m;
     location /static_media/ { alias /srv/cpm/static_media/; }
     location /static/ { alias /srv/cpm/static/; }
     location / { proxy_pass http://127.0.0.1:8000; proxy_set_header Host $host; proxy_set_header X-Forwarded-Proto $scheme; }
   }
   ```
   Then run `manage.py collectstatic`, then `sudo certbot --nginx -d cpm.example.com`.
9. Restrict access. The security group should allow only ports 80 and 443 from the internet, and port 22 only from the office IP.

## Notes

- `DEBUG` must be `0` in production. The old site ran with DEBUG on, and its error pages leaked settings.
- Back up the database (SQLite file or RDS snapshot) and `/srv/cpm/static_media` every night.
- A few old pages always crashed in CPM 1.0 (DEBUG error pages). They are intentionally not reproduced.
