# Setup Guide

Set up the blog, fill it with demo data and try the API.
Run everything from the project folder (the one with `manage.py`). You need Python 3.12 or newer.

## 1. Setup (once)

**Mac / Linux**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
```

**Windows (PowerShell)**

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
```

## 2. Add the demo data

This creates an admin login and 3 sample posts.

**Mac / Linux**

```bash
DEMO_ADMIN_USER=demoadmin DEMO_ADMIN_PASSWORD=demo12345 python manage.py seed_demo
```

**Windows (PowerShell)**

```powershell
$env:DEMO_ADMIN_USER="demoadmin"
$env:DEMO_ADMIN_PASSWORD="demo12345"
python manage.py seed_demo
```

You should see:

```
Admin user "demoadmin": created
Created 3 sample posts
```

It is safe to run again: it skips the sample posts if any post exists, and it does not change an
existing user's password.

> `demo12345` is only for your own laptop. Use a different password on a public site such as Render.

## 3. Start the server

```bash
python manage.py runserver
```

| Page | URL |
|------|-----|
| Blog | http://127.0.0.1:8000/blog/ |
| Admin | http://127.0.0.1:8000/admin/ (`demoadmin` / `demo12345`) |
| API | http://127.0.0.1:8000/blog/api/posts/ |

## 4. Use the API

Leave the server running and open a second terminal.

**List posts:** open the API URL in the browser, or run:

```bash
curl http://127.0.0.1:8000/blog/api/posts/
```

**Create a post (Mac / Linux)**

```bash
curl -X POST http://127.0.0.1:8000/blog/api/posts/ \
  -H "Content-Type: application/json" \
  -d '{"username": "demoadmin", "password": "demo12345", "title": "My API post", "content": "Hello class!"}'
```

**Create a post (Windows PowerShell)**

```powershell
$body = @{username="demoadmin"; password="demo12345"; title="My API post"; content="Hello class!"} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/blog/api/posts/ -ContentType "application/json" -Body $body
```

Refresh `/blog/`, and the new post is at the top.

**See an error:** use a wrong password to get `401`, or remove the title to get `400`.

The API is explained in more detail in [docs/09-blog-api.md](docs/09-blog-api.md).

## 5. Start over with a clean database

Stop the server with Ctrl+C. This **deletes all local posts and users**:

```bash
rm db.sqlite3
python manage.py migrate
```

Then repeat step 2.
