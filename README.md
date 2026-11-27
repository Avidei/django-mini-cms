# django-mini-cms

A lightweight Django mini-CMS for publishing posts with images and tags via the admin panel, complete with keyword search and an RSS feed.

![MiniCMS Preview](docs/preview.png)

## Features

- **Admin Publishing:** Create, edit, and manage posts directly through the built-in Django admin interface.
- **Media & Tags:** Attach images and thumbnails to posts and organize content with tags.
- **Keyword Search:** Search across all published posts using keywords.
- **RSS Feed:** Built-in RSS syndication for post updates.
- **Sitemap:** Automatic XML sitemap generation.

## Project Structure

```text
django-mini-cms/
├── src/
│   ├── blog/           # Main blog application (models, views, feeds, sitemaps)
│   ├── core/           # Project settings and root URL configuration
│   ├── media/          # Uploaded images and default assets
│   └── manage.py       # Django management script
├── LICENSE
├── README.md
└── requirements.txt
```

## Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/Avidei/django-mini-cms
cd django-mini-cms
```

### 2. Create and activate a virtual environment
**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Apply database migrations
Navigate into the `src` directory and run migrations to initialize the SQLite database:
```bash
cd src
python manage.py migrate
```

### 5. Create an admin user
Create a superuser account so you can log in and publish posts:
```bash
python manage.py createsuperuser
```

## Running the Project

From inside the `src` directory, start the Django development server:
```bash
python manage.py runserver
```

Once running, open your browser and visit:
- **Public Blog:** `http://127.0.0.1`
- **Admin Panel:** `http://127.0.0.1/admin/`

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
