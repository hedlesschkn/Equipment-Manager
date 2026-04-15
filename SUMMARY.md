# Makerspace Equipment Manager — Full Project Summary

## Project Overview

A full-stack web application for managing a makerspace's inventory, built with Python/Flask and SQLite. The system tracks three categories of items — loanable equipment (sensors, microcontrollers, etc.), tools/machines (requiring maintenance scheduling), and consumables (tracked by stock level). It includes user authentication via Google OAuth (SSO), email notifications, QR code generation, a daily task checklist for student workers, and an analytics dashboard.

The project was designed to work locally first (on a laptop or small server on the makerspace network) and then be deployable to a cloud host such as Railway or Render.

---

## Architecture

```
Equipment Manager/
├── run.py                   # Entry point — creates and runs the Flask app
├── config.py                # All configuration (env vars, paths, defaults)
├── requirements.txt         # Python dependencies
├── seed_demo.py             # One-time script to populate demo items
├── .env.example             # Template for environment variables
├── SETUP.md                 # End-user setup guide
│
└── app/
    ├── __init__.py          # App factory, extension init, blueprint registration,
    │                        # Jinja filters (markdown renderer)
    ├── models.py            # All SQLAlchemy ORM models
    │
    ├── routes/
    │   ├── auth.py          # Google OAuth login/logout/callback
    │   ├── main.py          # Dashboard, user management
    │   ├── items.py         # Item CRUD, QR generation, categories
    │   ├── loans.py         # Loan creation, return, extend, remind
    │   ├── maintenance.py   # Maintenance schedules and completion logs
    │   ├── tasks.py         # Daily task checklist for student workers
    │   ├── consumables.py   # Consumable stock adjustment
    │   ├── analytics.py     # Charts and usage statistics
    │   └── api.py           # JSON endpoints for AJAX (user/item search)
    │
    ├── utils/
    │   ├── email.py         # All email templates and send functions
    │   └── qr.py            # QR code PNG generation with item label
    │
    ├── static/
    │   ├── css/style.css    # Custom styles (Bootstrap overrides, layout)
    │   ├── js/main.js       # Auto-dismiss alerts, tooltips, debounce
    │   ├── qrcodes/         # Generated QR code PNGs (one per item)
    │   └── uploads/         # Item photo uploads
    │
    └── templates/
        ├── base.html            # Master layout: navbar, flash messages, scripts
        ├── dashboard.html       # Overview stats and activity feeds
        ├── users.html           # Admin user management table
        ├── auth/login.html      # Google SSO login page
        ├── items/
        │   ├── list.html        # Item grid with search/filter
        │   ├── detail.html      # Full item page (docs, QR, loans, maintenance)
        │   ├── form.html        # Create/edit item (dynamic fields by type)
        │   ├── categories.html  # Category management
        │   └── category_form.html
        ├── loans/
        │   ├── list.html        # Loans table with status tabs
        │   └── form.html        # Create new loan
        ├── maintenance/
        │   ├── list.html        # Maintenance schedule cards
        │   ├── form.html        # Create/edit schedule
        │   └── log.html         # History of completions
        ├── tasks/
        │   ├── list.html        # Today's task checklist (student view)
        │   ├── manage.html      # Admin task management table
        │   └── form.html        # Create/edit task
        ├── consumables/
        │   └── list.html        # Stock levels with adjust modal
        └── analytics/
            └── index.html       # Charts and stats (Chart.js)
```

---

## Database Models

All models are defined in `app/models.py` using Flask-SQLAlchemy. The database is SQLite by default, but the `DATABASE_URL` environment variable can point to any SQLAlchemy-compatible database (PostgreSQL recommended for production).

### User
Stores all authenticated users. The first user to sign in via Google automatically receives the `admin` role. All subsequent users get `student`.

Fields: `id`, `google_id`, `email`, `name`, `avatar_url`, `role` (admin/student), `created_at`, `active`

### ItemCategory
Pre-seeded with 20 categories (loanable, tool, consumable types). Each has a Bootstrap icon name and hex color for display.

Fields: `id`, `name`, `item_type`, `description`, `icon`, `color`

### Item
Unified model for all three item types. Type-specific fields (stock quantity for consumables, serial number for tools, quantity available for loanable) are all on the same table — unused fields are simply null.

Fields: `id`, `name`, `slug` (unique URL-safe identifier), `description`, `category_id`, `item_type`, `location`, `status`, `image_url`, `notes`, `documentation` (Markdown), `code_examples` (Markdown), `external_docs_url`, `qr_code_path`, `quantity_total`, `quantity_available`, `stock_quantity`, `min_quantity`, `unit`, `manufacturer`, `model_number`, `serial_number`, `purchase_date`, `created_at`, `updated_at`

### ItemTag
Many tags per item, used for search and filtering.

Fields: `id`, `item_id`, `tag`

### Loan
Records each checkout. Status is `active`, `returned`, `overdue`, or `lost`. When a loan is created, `quantity_available` on the Item decreases. When returned, it increases.

Fields: `id`, `item_id`, `user_id`, `quantity`, `loan_date`, `due_date`, `return_date`, `status`, `notes`, `reminder_sent`, `overdue_sent`

### MaintenanceSchedule
Associates a recurring maintenance task with a tool. Tracks frequency in days, last performed date, and calculated next due date.

Fields: `id`, `item_id`, `title`, `description`, `frequency_days`, `last_performed`, `next_due`, `active`

### MaintenanceLog
Records each time a maintenance task is completed, who did it, and any notes.

Fields: `id`, `schedule_id`, `performed_by_id`, `performed_date`, `notes`

### DailyTask
A recurring task for student workers. Can be daily, weekly (specific weekday), or monthly (specific day of month). Grouped by `area` (e.g., "Laser Room", "3D Print Area").

Fields: `id`, `title`, `description`, `area`, `frequency`, `day_of_week`, `day_of_month`, `active`, `order_index`

### TaskCompletion
Records each time a task is marked complete during a session.

Fields: `id`, `task_id`, `completed_by_id`, `completed_date`, `notes`

---

## Python Libraries

### Core Framework

| Library | Version | Purpose |
|---------|---------|---------|
| `Flask` | 3.0.3 | Web framework — routing, templating, request handling |
| `Flask-SQLAlchemy` | 3.1.1 | ORM wrapper for SQLAlchemy, integrates with Flask app context |
| `SQLAlchemy` | 2.0.30 | Database ORM — model definitions, queries, relationships |
| `Werkzeug` | 3.0.3 | WSGI utilities, security helpers (used by Flask internally) |
| `itsdangerous` | 2.2.0 | Secure token signing (used by Flask sessions) |

### Authentication

| Library | Version | Purpose |
|---------|---------|---------|
| `Flask-Login` | 0.6.3 | Session management — `login_user`, `@login_required`, `current_user` |
| `authlib` | 1.3.1 | OAuth 2.0 / OpenID Connect client — handles Google SSO flow |
| `requests` | 2.31.0 | HTTP client (used by authlib internally for token exchange) |

### Email

| Library | Version | Purpose |
|---------|---------|---------|
| `Flask-Mail` | 0.10.0 | SMTP email sending — wraps Python's smtplib with Flask config |

### Forms & Validation

| Library | Version | Purpose |
|---------|---------|---------|
| `Flask-WTF` | 1.2.1 | CSRF protection (used implicitly on all POST forms) |
| `WTForms` | 3.1.2 | Form field definitions and validation |
| `email-validator` | 2.1.1 | Email address validation for WTForms |

### QR Code Generation

| Library | Version | Purpose |
|---------|---------|---------|
| `qrcode[pil]` | 7.4.2 | Generates QR code images; `[pil]` extra adds PIL rendering backend |
| `Pillow` | 10.4.0+ | Image processing — used to add the item name label strip below the QR code |

### Markdown Rendering

| Library | Version | Purpose |
|---------|---------|---------|
| `markdown` | 3.6 | Converts Markdown text to HTML (used in Jinja `\|markdown` filter) |
| `bleach` | 6.1.0 | Sanitizes rendered HTML — strips disallowed tags before sending to browser |

### Scheduling

| Library | Version | Purpose |
|---------|---------|---------|
| `apscheduler` | 3.10.4 | Background job scheduling — intended for automated overdue email checks |
| `pytz` | 2024.1 | Timezone handling for APScheduler jobs |

### Configuration

| Library | Version | Purpose |
|---------|---------|---------|
| `python-dotenv` | 1.0.1 | Loads `.env` file into `os.environ` at startup |

---

## Frontend Libraries (CDN — no install required)

| Library | Version | Purpose |
|---------|---------|---------|
| Bootstrap | 5.3.3 | CSS framework — grid, components, utilities, dark mode support |
| Bootstrap Icons | 1.11.3 | Icon font — used throughout nav, cards, and badges |
| Chart.js | 4.4.2 | Canvas-based charts — loan activity bar chart, category doughnut |
| Prism.js | 1.29.0 | Syntax highlighting for code examples (Python, JavaScript, Arduino/C++) |

All CDN assets are loaded from `cdn.jsdelivr.net` and `cdnjs.cloudflare.com`. No npm or build step is required.

---

## Key Design Decisions

### Unified Item Model
Rather than separate tables for loanable items, tools, and consumables, a single `Item` table is used with nullable type-specific columns. This simplifies queries, allows a single CRUD form (with JavaScript-driven field visibility), and makes it easy to add new item types later.

### Slug-Based URLs
Each item gets a URL-safe slug derived from its name (e.g., `arduino-uno-r3`). This makes QR code URLs human-readable and stable. A uniqueness check appends a number suffix if the slug already exists.

### Markdown + Bleach Pipeline
Documentation and code examples are stored as raw Markdown in the database. At render time, a Jinja2 filter converts them to HTML using the `markdown` library (with `tables`, `fenced_code`, and `nl2br` extensions), then sanitizes the result with `bleach` before passing it to the template with `| safe`. This prevents XSS while still allowing rich formatting.

### QR Code Generation
QR codes encode the full public URL of the item's detail page (`{BASE_URL}/items/{slug}`). A PIL canvas adds a labeled strip with the item name below the QR image. The PNG is saved to `app/static/qrcodes/` and served as a static file. They can be downloaded individually from the item detail page.

### First-User Admin
The first Google account to authenticate is automatically granted the `admin` role. All subsequent accounts get `student`. Admins can promote/demote any user from the Users page.

### App Factory Pattern
The Flask app is created via a `create_app()` factory function in `app/__init__.py`. This allows different configurations (development vs. production) to be passed in, and makes the app testable without side effects.

### Google SSO (Authlib + OpenID Connect)
The app registers a Google OAuth client via Authlib using Google's well-known OpenID configuration endpoint. On callback, it extracts the user's email, name, and profile picture from the ID token. The `ALLOWED_DOMAIN` config variable restricts login to a specific Google Workspace domain (e.g., `brandeis.edu`).

---

## Environment Variables

All configuration is via a `.env` file (loaded by `python-dotenv`). See `.env.example` for the full list.

| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | Yes | Flask session signing key — use a long random string |
| `BASE_URL` | Yes | Public URL of the app — used in QR codes and email links |
| `GOOGLE_CLIENT_ID` | Yes | From Google Cloud Console OAuth 2.0 credentials |
| `GOOGLE_CLIENT_SECRET` | Yes | From Google Cloud Console OAuth 2.0 credentials |
| `ALLOWED_DOMAIN` | Recommended | Restrict logins to this domain (e.g., `brandeis.edu`) |
| `MAIL_SERVER` | For email | SMTP server (default: `smtp.gmail.com`) |
| `MAIL_PORT` | For email | SMTP port (default: `587`) |
| `MAIL_USE_TLS` | For email | Whether to use TLS (default: `true`) |
| `MAIL_USERNAME` | For email | Gmail address |
| `MAIL_PASSWORD` | For email | Gmail App Password (not your real password) |
| `MAIL_DEFAULT_SENDER` | For email | From address in emails |
| `MAKERSPACE_NAME` | No | Display name in navbar and emails (default: `Makerspace`) |
| `LOAN_DEFAULT_DAYS` | No | Default loan duration in days (default: `7`) |
| `DATABASE_URL` | No | SQLAlchemy DB URI. Defaults to `sqlite:///makerspace.db` |
| `FLASK_ENV` | No | `development` or `production` (default: `development`) |

---

## How to Recreate From Scratch

### 1. Bootstrap the project

```bash
mkdir makerspace-equipment-manager
cd makerspace-equipment-manager
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install Flask Flask-SQLAlchemy Flask-Login Flask-Mail Flask-WTF \
    authlib requests qrcode[pil] Pillow python-dotenv markdown \
    bleach apscheduler pytz email-validator
pip freeze > requirements.txt
```

### 3. Create the project structure

Create the directory tree shown in the Architecture section above. Key files to write first:

1. `config.py` — reads `.env` and exposes config classes
2. `app/models.py` — all SQLAlchemy models
3. `app/__init__.py` — app factory, registers blueprints, seeds defaults, adds Jinja filters
4. `run.py` — calls `create_app()` and runs the dev server

### 4. Implement routes as Flask Blueprints

Each module in `app/routes/` is a Blueprint registered with a URL prefix. The pattern for each blueprint:

```python
from flask import Blueprint
bp = Blueprint('name', __name__)

@bp.route('/')
def index():
    ...
```

Register in `app/__init__.py`:
```python
from .routes.name import bp as name_bp
app.register_blueprint(name_bp, url_prefix='/name')
```

### 5. Google OAuth Setup

1. Create a Google Cloud project at console.cloud.google.com
2. Enable Google Identity / OpenID Connect
3. Create OAuth 2.0 Web Application credentials
4. Set User Type to **Internal** (for Google Workspace / institutional accounts)
5. Add authorized redirect URI: `http://localhost:5000/auth/callback`
6. Copy client ID and secret to `.env`

The Authlib registration in `__init__.py`:
```python
oauth.register(
    name='google',
    client_id=app.config['GOOGLE_CLIENT_ID'],
    client_secret=app.config['GOOGLE_CLIENT_SECRET'],
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'},
)
```

### 6. Gmail App Password Setup

1. Use a dedicated Gmail account for the makerspace
2. Enable 2-Factor Authentication
3. Go to Google Account → Security → App Passwords
4. Generate an App Password for Mail
5. Use the 16-character password as `MAIL_PASSWORD` in `.env`

### 7. QR Code Generation

The `qrcode` library generates the QR image. Pillow is used to composite a label strip below it:

```python
qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H)
qr.add_data(url)
img = qr.make_image().convert('RGB')
# Then use PIL to add a labeled strip with the item name
```

QR images are stored in `app/static/qrcodes/` as `qr-{slug}.png` and served as static files.

### 8. Markdown Rendering

Add a Jinja2 filter in the app factory:

```python
import markdown as md
import bleach

@app.template_filter('markdown')
def render_markdown(text):
    html = md.markdown(text, extensions=['tables', 'fenced_code', 'nl2br'])
    return bleach.clean(html, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS)
```

Use in templates as: `{{ item.documentation | markdown | safe }}`

### 9. Seed Default Data

Run `seed_demo.py` once after first launch to populate:
- 4 distance/proximity sensors with full pinouts and Arduino code examples
- 8 microcontroller boards with setup instructions and code examples  
- 3 machines (bandsaw, CNC router, soldering station) with safety and usage docs

---

## Deployment (Production)

### Railway

```bash
npm i -g @railway/cli
railway login
railway init
railway up
```

Set environment variables in the Railway dashboard. Add a PostgreSQL plugin and set `DATABASE_URL` to the provided connection string.

### Render

1. Push the project to a GitHub repository
2. Create a new Web Service on Render connected to the repo
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn run:app`
5. Add all environment variables in the Render dashboard

### Production Checklist

- [ ] Set `FLASK_ENV=production`
- [ ] Set `SECRET_KEY` to a long random string (not the default)
- [ ] Set `BASE_URL` to your actual domain
- [ ] Update Google OAuth authorized redirect URI to production URL
- [ ] Switch `DATABASE_URL` to PostgreSQL (SQLite is not suitable for multi-user production)
- [ ] Verify email sending works with a test loan

---

## Features Not Yet Implemented (Future Work)

- **Automated overdue emails** — APScheduler is installed and configured; a nightly job to scan for overdue loans and send emails automatically needs to be wired up
- **Bulk QR printing** — a page to generate a printable sheet of multiple QR codes at once
- **Loan request workflow** — students request a loan, admin approves
- **Waitlist** — notify next in line when an item is returned
- **Import/export** — CSV import of inventory, CSV export of loan history
- **Item photos** — upload is implemented but no image resize/thumbnail step
- **Push notifications** — browser push or SMS as alternative to email
- **PostgreSQL migration** — Alembic migrations for schema changes
