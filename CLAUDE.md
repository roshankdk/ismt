# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

A small Django 6.1 blog used as teaching material. The code and the student guides in `docs/` belong together.

## Commands

Requires Python 3.12+ (CI uses 3.12).

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver          # blog is at http://127.0.0.1:8000/blog/

python manage.py test               # all tests
python manage.py test blog.tests.BlogPublicTests.test_detail_is_public   # single test

# CI runs these two as well as the tests
python manage.py check
python manage.py makemigrations --check --dry-run
```

`python manage.py seed_demo` adds sample data and is safe to re-run. It creates an admin only if `DEMO_ADMIN_USER` and `DEMO_ADMIN_PASSWORD` are set, and skips the sample posts if there is no superuser or any post already exists.

No linter or formatter is configured.

## Architecture

- `blogsite/` is the project package, `home/` is a static welcome page at `/` and `/hello/`, and `blog/` is the real app at `/blog/`.
- The HTML pages are read-only; posts and categories are created through `/admin/`. The one exception is the demo JSON API at `/blog/api/posts/` (plain Django, no DRF): `GET` lists published posts, `POST` creates one, with `username` and `password` sent in the JSON body.
- Drafts are hidden by each view filtering on `published=True`; there is no custom manager, so any new public query must filter too.
- Slugs are filled in by `save()` when blank. `Post` resolves collisions with `-2`, `-3`, etc. `Category` does not, so a colliding slug raises an `IntegrityError`.
- URL names are not namespaced (`blog_list`, `post_detail`, `home`).
- Blog templates go in `blog/templates/blog/` and extend `blog/base.html`, which holds all the CSS inline.

## Deployment

Render auto-deploys and runs `build.sh` (install, migrate, `seed_demo`). The SQLite database is wiped on every deploy. Running `runserver` with `DEBUG = True` is a deliberate demo setup, not production (see `docs/07-cd-demo.md`). `RENDER_EXTERNAL_HOSTNAME` is added to `ALLOWED_HOSTS` when set.

## Docs vs. code

`docs/` is a numbered tutorial series for beginners, written in simple language. Several guides embed copies of the code, so a code change may need a matching docs change. Known differences:

- `docs/04-blog-project-plan.md` describes login, create/edit/delete, search and pagination. These "Day 2" features are planned, not implemented.
- `docs/07-cd-demo.md` describes a GitHub Actions `deploy` job with Render's Auto-Deploy off. That job is commented out in `ci.yml`; Render now auto-deploys.
- `docs/08-docker-basics.md` has students create a `Dockerfile` and `.dockerignore`; neither is in the repo.
