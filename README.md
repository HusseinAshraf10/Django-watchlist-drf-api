# 🎬 Watchlist API — Django REST Framework

A REST API for a movie watchlist: streaming platforms, movies, and user reviews.
Built while working through Django REST Framework end to end — serializers, generic
views, viewsets, authentication, custom permissions, throttling, filtering, pagination
and automated tests.

---

## ✨ Features

- **Full CRUD** for streaming platforms (ViewSet + router) and movies (generic views).
- **Reviews** with a one-review-per-user-per-movie rule enforced at the API level.
- **Automatic rating aggregation** — `avg_rating` and `number_ratings` on every movie are
  recalculated whenever a review is created, updated or deleted.
- **Token authentication** — register, login, logout, with tokens created automatically
  for new users via a `post_save` signal.
- **Object-level permissions** — only the review's author (or staff) can edit or delete it.
- **Throttling** per scope (`review-create`, `review-detail`) to limit abuse.
- **Search, ordering and pagination** with client-controlled page size.
- **12 API tests** covering authentication, permissions and core CRUD flows.

---

## 🛠 Tech Stack

| | |
|---|---|
| Language | Python 3.14 |
| Framework | Django 6.1 |
| API | Django REST Framework 3.18 |
| Auth | DRF Token Authentication |
| Filtering | django-filter |
| Config | python-dotenv |
| Database | SQLite (development) |

---

## 📁 Project Structure

```
Learn REST API/
├── IMDB/
│   ├── IMDB/                  # project settings & root urls
│   ├── user_app/
│   │   ├── api/
│   │   │   ├── serializers.py # RegistrationSerializer
│   │   │   ├── view.py        # register / logout views
│   │   │   └── urls.py
│   │   ├── models.py          # post_save signal: auto-create auth token
│   │   └── tests.py
│   ├── watchlist_app/
│   │   ├── api/
│   │   │   ├── views.py       # views & viewsets
│   │   │   ├── serializers.py
│   │   │   ├── permissions.py # IsAdminOrReadOnly, IsReviewUserOrReadOnly
│   │   │   ├── throttling.py
│   │   │   ├── pagination.py
│   │   │   └── urls.py
│   │   ├── models.py          # StreamPlatform, WatchList, Review
│   │   └── tests.py
│   └── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone & install

```bash
git clone https://github.com/HusseinAshraf10/<repo-name>.git
cd "<repo-name>"

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure environment

Create a `.env` file in the project root (next to `requirements.txt`):

```env
SECRET_KEY=change-me-to-a-random-secret
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
```

> `load_dotenv()` looks for `.env` starting from `IMDB/IMDB/settings.py` and walks up,
> so the file must live at the repository root.

### 3. Migrate & run

```bash
cd IMDB
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Admin panel: `http://127.0.0.1:8000/dashboard/`
Browsable API root: `http://127.0.0.1:8000/watch/`

---

## 🔑 Authentication

Every request that needs auth uses a token header:

```http
Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b
```

| Method | Endpoint | Body | Description |
|---|---|---|---|
| POST | `/account/register/` | `username`, `email`, `password`, `password2` | Create account, returns a token |
| POST | `/account/login/` | `username`, `password` | Returns an existing or new token |
| POST | `/account/logout/` | — | Deletes the caller's token |

A token is created automatically for every new user (signal in `user_app/models.py`),
so accounts created with `createsuperuser` or from the admin also get one.

---

## 📡 API Endpoints

### Movies

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/watch/list/` | — | List movies (paginated, searchable, orderable) |
| POST | `/watch/list/` | Staff | Create a movie |
| GET | `/watch/list/<id>/` | — | Movie detail |
| PUT | `/watch/list/<id>/` | Staff | Update a movie (full object) |
| DELETE | `/watch/list/<id>/` | Staff | Delete a movie |
| GET | `/watch/list2/` | — | Read-only movie list (ordering + pagination demo) |

Query parameters on `/watch/list/`:

```
?p=2                       page number
?size=10                   page size (max 10)
?search=inception          search in title & storyline
?ordering=-avg_rating      order by field (prefix - for descending)
```

### Streaming Platforms (ViewSet)

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/watch/streams/` | — | List platforms |
| POST | `/watch/streams/` | Staff | Create platform |
| GET | `/watch/streams/<id>/` | — | Platform detail (includes movie titles) |
| PUT / PATCH | `/watch/streams/<id>/` | Staff | Update platform |
| DELETE | `/watch/streams/<id>/` | Staff | Delete platform |

```json
{
  "name": "Netflix",
  "about": "American subscription video on-demand service",
  "website": "https://www.netflix.com"
}
```

### Reviews

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/watch/<movie_id>/review-create/` | User | Create a review for a movie |
| GET | `/watch/<movie_id>/reviews/` | — | All reviews for a movie (`?search=`) |
| GET | `/watch/reviews/?username=<username>` | — | All reviews by a user |
| GET | `/watch/review/<id>/` | — | Single review |
| PUT | `/watch/review/<id>/` | Owner / Staff | Update a review |
| DELETE | `/watch/review/<id>/` | Owner / Staff | Delete a review |

**Create review body** (`watchlist` and `user_review` are read-only — set by the server):

```json
{
  "rating": 4,
  "description": "Great concept and perfect acting.",
  "active": true
}
```

**Review response:**

```json
{
  "id": 3,
  "user_review": "Hussein",
  "watchlist_title": "Inception",
  "rating": 4,
  "description": "Great concept and perfect acting.",
  "active": true,
  "watchlist": 1
}
```

Rules enforced:

- `rating` must be between **1 and 5**.
- One review per user per movie → `400 "You have already reviewed this movie before!"`.
- Editing or deleting someone else's review → `403 Forbidden`.
- Creating a review without a token → `401 Unauthorized`.

---

## 🧪 Tests

```bash
cd IMDB
python manage.py test
```

```
Ran 12 tests

OK
```

Coverage: registration, login, token logout, platform list/detail and staff-only creation,
movie list/detail and staff-only creation, review creation, duplicate-review rejection,
and unauthenticated access to protected endpoints.

---

## ⚠️ Notes

- `DEBUG=True` and SQLite are for local development only.
- `db.sqlite3` and `.env` are intentionally **not** committed — run migrations and create
  your own `.env` after cloning.

---

## 📄 License

MIT
