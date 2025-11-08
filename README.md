# Courier Management System

A lightweight Django web app to track courier packages by Tracking ID. Implements form handling, JSON data lookup, status presentation with icons/colors, and responsive UI using Bootstrap.

## Tech Stack
- Python 3.10+
- Django 4.2 LTS
- HTML, CSS, Bootstrap (via CDN)

## Setup (Windows / macOS / Linux)

1. Create and activate a virtual environment

```bash
python -m venv .venv
# Windows
.venv\\Scripts\\activate
# macOS/Linux
source .venv/bin/activate
```

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run migrations (uses SQLite by default)

```bash
python manage.py migrate
```

4. Start the server

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ and try sample Tracking IDs:
- TRK123456
- TRK654321
- TRK000111
- TRK999888
- TRK777666

## Project Structure
- `tracking/data/tracking_data.json`: Sample data source (edit freely).
- `tracking/utils.py`: Data loading and status presentation mapping.
- `tracking/views.py`: Form handling and result rendering.
- `tracking/templates/`: Templates with Bootstrap and icons.

## Notes
- No admin/auth per SRS.
- For larger datasets, you can later switch to a database model and ORM without changing the UI.
