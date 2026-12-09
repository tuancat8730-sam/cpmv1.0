# CPM v.10: chạy local bằng Docker Compose

Gồm 2 container: `web` (Django 5.2, `runserver` cổng 8000) và `db` (PostgreSQL 16). Dữ liệu được nạp một lần từ file backup `db.sqlite3` vào Postgres bằng lệnh `import_sqlite`.

## 0. Cần có

- Docker Desktop (Mac/Windows) hoặc Docker Engine + Compose v2 (Linux). Kiểm tra: `docker compose version`.
- Khoảng 2 GB trống.
- 2 file từ project: `cpm10-local-docker.tgz` (code) và `db.sqlite3.gz` (dữ liệu, khoảng 22 MB, giải nén ra khoảng 90 MB).

## 1. Giải nén code

```bash
mkdir -p ~/cpm && cd ~/cpm
tar xzf ~/Downloads/cpm10-local-docker.tgz      # tạo thư mục cpm10/
cd cpm10
```

## 2. Đặt file dữ liệu vào `data/`

```bash
mkdir -p data
gunzip -c ~/Downloads/db.sqlite3.gz > data/db.sqlite3
```

## 3. Tạo file `.env`

```bash
cp .env.example .env
```

Mở `.env`, đổi `CPM_SECRET_KEY` thành một chuỗi ngẫu nhiên dài (ví dụ lấy từ `python3 -c "import secrets; print(secrets.token_urlsafe(50))"`). Nếu máy đã dùng cổng 8000 hoặc 5432 thì đổi `CPM_WEB_PORT` / `CPM_DB_PUBLISH_PORT`.

## 4. Build và chạy

```bash
docker compose up -d --build
docker compose logs -f web     # chờ dòng "Starting development server", rồi Ctrl+C
```

Lúc khởi động, `web` tự chờ Postgres sẵn sàng rồi chạy `migrate` để tạo bảng.

## 5. Nạp dữ liệu (chỉ làm lần đầu)

```bash
docker compose exec web python manage.py import_sqlite /data/db.sqlite3
```

Mất khoảng 30 giây, kết thúc bằng `Done: 554115 rows`. Muốn nạp lại từ đầu thì thêm `--replace`.

## 6. Tạo tài khoản đăng nhập

Mật khẩu của CPM 1.0 không được chuyển sang, nên phải tạo tài khoản mới:

```bash
docker compose exec web python manage.py createsuperuser
```

## 7. Mở trang

- Ứng dụng: http://localhost:8000/ (đăng nhập tại `/accounts/login/`)
- Django admin: http://localhost:8000/admin/

## Lệnh hay dùng

| Việc | Lệnh |
|---|---|
| Dừng | `docker compose stop` |
| Chạy lại | `docker compose start` |
| Xem log | `docker compose logs -f web` |
| Mở shell Django | `docker compose exec web python manage.py shell` |
| Vào psql | `docker compose exec db psql -U cpm cpm` |
| Xoá hết, kể cả dữ liệu Postgres | `docker compose down -v` (sau đó làm lại từ bước 4) |
| Sau khi sửa `requirements.txt` | `docker compose up -d --build` |

Code được mount vào container (`./:/app`), nên sửa file `.py` hoặc template thì `runserver` tự reload, không cần build lại.

## Lưu ý

- **File upload (asbuilts, sketches, wo_pics, first_call, khoảng 2.5 GB) không có trong gói này.** Gói chỉ có CSS/JS trong `static_media/`. Các trang vẫn chạy, nhưng link ảnh hoặc tài liệu đính kèm sẽ báo 404 cho đến khi copy các thư mục đó vào `static_media/` (dựng lại từ các file `cpm_bundle_*.json.gz` bằng `tools/merge_bundles.py`).
- **Cách đơn giản hơn, không dùng Postgres:** copy `data/db.sqlite3` thành `cpm10/db.sqlite3` (cạnh `manage.py`), rồi chạy `python manage.py runserver` trong virtualenv mà không đặt `CPM_DB_HOST`. Bản Postgres giống AWS (RDS) hơn nên nên dùng khi test trước khi deploy.
- **Đã kiểm tra:** 243 trang (danh sách, chi tiết system/WO/invoice, báo cáo) render giống hệt nhau giữa Postgres và SQLite; số dòng của mọi bảng khớp với file sqlite.
- Bảng `schedule_schedule_item.woID_id` được đổi sang `text` trên Postgres (migration `schedule/0004`), vì các "Misc item" của CPM 1.0 lưu đoạn text dài ở cột này. SQLite không bị ảnh hưởng.
- `import_sqlite` tạm tắt kiểm tra khoá ngoại trong lúc copy (dữ liệu crawl có vài khoá ngoại trỏ tới bản ghi không còn). Việc này cần user Postgres là superuser; user `cpm` trong compose là superuser. Trên RDS thì dùng user master.
- Không đưa `.env` lên git. `CPM_DEBUG=1` chỉ dùng cho local; production phải là `0` (xem `DEPLOY.md`).
- **Windows:** nếu `web` báo lỗi kiểu `set: illegal option -` thì `docker/entrypoint.sh` đang có xuống dòng CRLF. Đổi sang LF (VS Code: góc dưới phải, CRLF -> LF) rồi `docker compose up -d`.
- Mac Apple Silicon (M1/M2/M3) chạy được, các image đều hỗ trợ arm64.
