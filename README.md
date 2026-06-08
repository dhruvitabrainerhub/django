# Brainerhub 2.0 — Django Chai Blog

A beginner-friendly Django web application that showcases core framework concepts through a **chai (tea) variety** blog. The project includes a public site with Tailwind CSS styling, a custom `blog` app, and the Django admin for content management.

## Features

- **Chai varieties** — List and view chai items with images, types (Masala, Ginger, Plain, Cardamom), and descriptions
- **Django ORM relationships** — Examples of one-to-many (`ChaiReview`), many-to-many (`Store`), and one-to-one (`chai_certificate`) models
- **Payments (Stripe)** — Full checkout flow with success/cancellation pages and Webhook integration
- **Search (Elasticsearch)** — High-performance search for chai varieties indexed via `django-elasticsearch-dsl`
- **Tailwind CSS** — Styled UI via `django-tailwind` and the `theme` app
- **Live reload** — `django-browser-reload` for faster development

## Tech Stack

| Layer        | Technology                          |
| ------------ | ----------------------------------- |
| Backend      | Django 6.0.x                        |
| Database     | SQLite (`first/db.sqlite3`)         |
| Payments     | Stripe API                          |
| Search       | Elasticsearch                       |
| Frontend CSS | Tailwind CSS (`django-tailwind`)    |
| Media        | User-uploaded images (`media/`)     |

## Project Structure

```
Django/
├── .venv/                 # Python virtual environment
└── first/                 # Django project root (run commands from here)
    ├── manage.py
    ├── blog/              # Main application (models, views, URLs)
    ├── first/             # Project settings (settings.py, urls.py)
    ├── theme/             # Tailwind theme app
    ├── templates/         # Global templates (layout, website pages)
    ├── static/            # Static assets (e.g. style.css)
    ├── media/             # Uploaded images
    └── db.sqlite3         # Local database
```

## Prerequisites

- **Python** 3.10+ (project uses a `.venv` in the repo root)
- **Node.js** and **npm** — Required for Tailwind CSS build (`NPM_BIN_PATH` is set in `settings.py` for Windows)

**Or use Docker** (Django + Elasticsearch together):

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running

## Run with Docker (recommended)

From the `Django/` folder (where `docker-compose.yml` is):

```bash
# 1. Ensure .env exists (copy from .env.example and add Stripe keys)
copy .env.example .env

# 2. Build and start Django + Elasticsearch
docker compose up --build
```

Open:

- App: [http://localhost:8000](http://localhost:8000)
- Elasticsearch: [http://localhost:9200](http://localhost:9200)
- Admin: [http://localhost:8000/admin/](http://localhost:8000/admin/)

Stop containers:

```bash
docker compose down
```

**Stripe webhook** (on host, while Docker is running):

```bash
stripe listen --forward-to localhost:8000/blog/webhook/stripe/
```

## Installation (without Docker)

### 1. Clone or open the project

```bash
cd path/to/Brainerhub2.0/Django
```

### 2. Activate the virtual environment

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows (CMD):**

```cmd
.venv\Scripts\activate.bat
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

If you do not have a virtual environment yet:

```bash
python -m venv .venv
# Activate as above, then:
pip install -r requirements.txt
```

### 3. Install Tailwind (first-time setup)

From the `first` directory:

```bash
cd first
python manage.py tailwind install
```

On Windows, ensure `NPM_BIN_PATH` in `first/first/settings.py` points to your `npm.cmd` (default: `C:\Program Files\nodejs\npm.cmd`).

### 4. Apply database migrations

```bash
cd first
python manage.py migrate
```

### 5. Create a superuser (optional, for admin)

```bash
python manage.py createsuperuser
```

## Running the Development Server

Open **two terminals**, both with the virtual environment activated and working directory `first/`.

**Terminal 1 — Django:**

```bash
cd first
python manage.py runserver
```

**Terminal 2 — Tailwind (watch mode):**

```bash
cd first
python manage.py tailwind start
```

Visit: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

## URL Routes

| URL                    | Description                    |
| ---------------------- | ------------------------------ |
| `/`                    | Home page                      |
| `/blog/`               | All chai varieties             |
| `/blog/search/`        | Search chais via Elasticsearch |
| `/payments/checkout/`  | Stripe Checkout page           |
| `/admin/`              | Django admin                   |

## Models Overview

| Model            | Purpose                                      |
| ---------------- | -------------------------------------------- |
| `Chaivarity`     | Chai name, image, type, description          |
| `ChaiReview`     | User reviews and ratings for a chai          |
| `Store`          | Store name, location, linked chai varieties  |
| `chai_certificate` | One certificate per chai variety           |

Add sample data via **Django Admin** (`/admin/`) after creating a superuser.

## Advanced Features Setup

### Elasticsearch
1. Ensure Elasticsearch is running at `localhost:9200`.
2. Populate the search index:
   ```bash
   python manage.py search_index --rebuild
   ```

### Stripe Webhooks
To test payments locally:
1. Run the Stripe CLI listener from the `first` directory:
   ```bash
   ./stripe listen --api-key <YOUR_SECRET_KEY> --forward-to localhost:8000/payments/webhook/
   ```
2. Update `STRIPE_WEBHOOK_SECRET` in your `.env` with the key provided by the command.

## Configuration Notes

- **Debug mode** is enabled (`DEBUG = True`) — not suitable for production as-is
- **Secret key** is in `first/first/settings.py` — change it before any deployment
- **Media files** are served in development via `urls.py`; use a proper web server or storage in production

## Common Commands

```bash
cd first

python manage.py makemigrations   # Create new migrations after model changes
python manage.py migrate          # Apply migrations
python manage.py collectstatic    # Collect static files (production)
python manage.py tailwind build   # Build Tailwind CSS for production
```

## License

This project is part of **Brainerhub 2.0** learning material. Use and modify as needed for education and practice.
