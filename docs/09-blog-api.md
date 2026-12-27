# Blog API: List and Create Posts

Our blog pages are made for **people**. An **API** is made for **programs**: a mobile app, another
website or a script can read and create posts without opening a web page.

By the end you can list posts, create a post with `curl`, Postman or Python, and read the error codes.

---

## Table of Contents

- [1. What Is an API?](#1-what-is-an-api)
- [2. The API at a Glance](#2-the-api-at-a-glance)
- [3. Before You Start](#3-before-you-start)
- [4. List Posts (GET)](#4-list-posts-get)
- [5. Create a Post (POST)](#5-create-a-post-post)
- [6. When Something Goes Wrong](#6-when-something-goes-wrong)
- [7. How the Code Works](#7-how-the-code-works)
- [8. Common Mistakes](#8-common-mistakes)
- [9. Exercises](#9-exercises)
- [10. Quiz](#10-quiz)

---

## 1. What Is an API?

Same database, two ways to get the data:

```mermaid
flowchart LR
    A[Person in a browser] -->|/blog/| B[blog_list view]
    C[Program: curl, mobile app] -->|/blog/api/posts/| D[post_api view]
    B --> E[(Database)]
    D --> E
    B -->|sends back HTML| A
    D -->|sends back JSON| C
```

**JSON** is a simple text format for data. It looks a lot like a Python dictionary:

```json
{"title": "My API post", "content": "Hello class!"}
```

---

## 2. The API at a Glance

There is **one URL**: `/blog/api/posts/`. The **method** decides what happens.

| Method | What it does | Login needed? | Success code |
|--------|--------------|---------------|--------------|
| `GET` | List all published posts, newest first | No | `200` OK |
| `POST` | Create a post | Yes | `201` Created |

It is the same rule as the rest of the project: reading is free, writing needs a login.

---

## 3. Before You Start

With `(venv)` showing in your terminal:

```bash
python manage.py migrate
python manage.py createsuperuser     # skip this if you already have a login
python manage.py runserver
```

Leave the server running and open a **second terminal** for the commands below.

---

## 4. List Posts (GET)

The easiest way is the browser. Open:

```
http://127.0.0.1:8000/blog/api/posts/
```

Or use the terminal:

```bash
curl http://127.0.0.1:8000/blog/api/posts/
```

You get something like this (spread over lines here so it is easier to read):

```json
{
  "posts": [
    {
      "title": "First post",
      "slug": "first-post",
      "author": "roshan",
      "content": "Hello!",
      "created_at": "2026-12-27T16:05:14.978Z"
    }
  ]
}
```

No posts yet? You get `{"posts": []}`. Unpublished posts are never in the list.

---

## 5. Create a Post (POST)

Send these four fields as JSON. All are required.

| Field | Meaning |
|-------|---------|
| `username` | Your login name. You become the author |
| `password` | Your password |
| `title` | Title of the post (200 characters at most) |
| `content` | Text of the post |

Pick **one** of the ways below.

### Option A: curl (Mac and Linux)

```bash
curl -X POST http://127.0.0.1:8000/blog/api/posts/ \
  -H "Content-Type: application/json" \
  -d '{"username": "YOUR_USER", "password": "YOUR_PASSWORD", "title": "My API post", "content": "Hello class!"}'
```

| Part | Meaning |
|------|---------|
| `-X POST` | Use the POST method |
| `-H "Content-Type: application/json"` | Tell the server we are sending JSON |
| `-d '...'` | The data to send |

> On Windows the quotes work differently, so use Option B or C.

### Option B: Postman

1. Create a new request and change `GET` to **POST**.
2. URL: `http://127.0.0.1:8000/blog/api/posts/`
3. Open **Body**, choose **raw**, then **JSON**.
4. Paste this with your own login, and click **Send**:

```json
{
  "username": "YOUR_USER",
  "password": "YOUR_PASSWORD",
  "title": "My API post",
  "content": "Hello class!"
}
```

### Option C: Python (works everywhere, nothing to install)

Save this as `create_post.py` **outside** the project folder, so your password is never committed to git:

```python
import json
from urllib.request import Request, urlopen

data = {
    'username': 'YOUR_USER',
    'password': 'YOUR_PASSWORD',
    'title': 'My Python post',
    'content': 'Created by a script!',
}
request = Request(
    'http://127.0.0.1:8000/blog/api/posts/',
    data=json.dumps(data).encode(),
    headers={'Content-Type': 'application/json'},
    method='POST',
)
with urlopen(request) as response:
    print(response.status, json.load(response))
```

Run it with `python create_post.py`.

### Check the result

The API answers with the new post. Notice that Django made the `slug` for you:

```json
{"title": "My API post", "slug": "my-api-post", "author": "roshan", "content": "Hello class!", "created_at": "2026-12-27T16:05:14.978Z"}
```

Now open `http://127.0.0.1:8000/blog/`. Your post is at the top.

---

## 6. When Something Goes Wrong

The **status code** tells the program what happened. Add `-i` to `curl` to see it (`curl -i ...`).
Postman always shows it.

| Code | Meaning | Response |
|------|---------|----------|
| `400` | The body is not valid JSON | `{"error": "Body must be valid JSON"}` |
| `400` | A field is missing, empty or too long | `{"errors": {"title": ["This field cannot be blank."]}}` |
| `401` | Wrong username or password | `{"error": "Wrong username or password"}` |
| `405` | Method not allowed, for example `DELETE` | (empty) |

**Easy way to remember:** `2xx` = it worked, `4xx` = the sender made a mistake, `5xx` = the server broke.

---

## 7. How the Code Works

The URL is in `blog/urls.py`:

```python
path('api/posts/', views.post_api, name='post_api'),
```

The view is `post_api` in `blog/views.py`:

```mermaid
flowchart TD
    A[Request arrives] --> B{Method?}
    B -->|GET| C[Get published posts] --> D[200 + list]
    B -->|POST| E{Valid JSON?}
    E -->|No| F[400]
    E -->|Yes| G{Login correct?}
    G -->|No| H[401]
    G -->|Yes| I{Title and content OK?}
    I -->|No| J[400]
    I -->|Yes| K[Save post] --> L[201 + new post]
```

| Code | What it does |
|------|--------------|
| `JsonResponse(...)` | Like `render()`, but sends JSON instead of HTML |
| `post_to_dict(post)` | Turns a `Post` into a dictionary, because JSON cannot hold a model object |
| `json.loads(request.body)` | Turns the JSON text we received into a Python dictionary |
| `authenticate(...)` | Checks the username and password. Returns the user, or `None` if wrong |
| `post.full_clean()` | Checks the fields before saving. `save()` alone does not do this |
| `@csrf_exempt` | Django's CSRF check protects forms on web pages. API programs have no CSRF token, so we skip it here |
| `@require_http_methods` | Allows only `GET` and `POST`. Anything else gets `405` |

> **This is a demo.** Real APIs do not send the password with every request. They usually use a **token**.
> Many Django projects also use **Django REST Framework** to build bigger APIs.

---

## 8. Common Mistakes

| Problem | Likely cause and fix |
|---------|----------------------|
| `Connection refused` | The server is not running. Start `runserver` in another terminal |
| `404` page | Check the URL. It is `/blog/api/posts/`, not `/api/posts/` |
| Error page about `APPEND_SLASH` | The `/` at the end of the URL is missing |
| `Body must be valid JSON` | Use double quotes `"` inside the JSON, and no comma after the last field |
| `Wrong username or password` | Use the same login that works at `/admin/` |
| `HTTPError` in the Python script | The API refused the request. The number is the status code, see section 6 |
| `no such table` | You forgot `python manage.py migrate` |

---

## 9. Exercises

1. Create a post with the API, then find it in the `/admin/` panel.
2. Create two posts with the same title. What is different about their slugs?
3. Send a wrong password, then a post without a title. Write down both status codes.
4. Untick **published** on a post in `/admin/`. Is it still in the API list?
5. Add `updated_at` to `post_to_dict()` and check the output.
6. **Challenge:** show the category name in the list. Careful: a post can have no category.

---

## 10. Quiz

1. What is the difference between `/blog/` and `/blog/api/posts/`?
2. What does `GET` do here? What does `POST` do?
3. What is the difference between status codes `200` and `201`?
4. Why do we need `post_to_dict()`?
5. Which code do you get for a wrong password?
6. Why should a real API not send the password every time?
