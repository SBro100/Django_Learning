# API Reference

The Django Learning Dashboard exposes a RESTful API at `/api/v1/` powered by Django REST Framework. Interactive documentation is available at `/api/docs/` (Swagger UI) and `/api/redoc/` (ReDoc).

## Authentication

- **Session authentication** — automatic for logged-in browser users
- **Token authentication** — pass `Authorization: Token <key>` header

Endpoints marked **Auth Required** return `403 Forbidden` for unauthenticated requests.

## Pagination

All list endpoints use page-based pagination with a default page size of 20.

```json
{
  "count": 42,
  "next": "http://localhost:8000/api/v1/modules/?page=2",
  "previous": null,
  "results": [...]
}
```

## Rate Limiting

| User Type | Rate |
|-----------|------|
| Anonymous | 100 requests/hour |
| Authenticated | 1,000 requests/hour |

---

## Endpoints

### Categories

| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| GET | `/api/v1/categories/` | No | List all categories |
| GET | `/api/v1/categories/{id}/` | No | Retrieve a category |

**Response fields:** `id`, `name`, `slug`, `icon`, `description`, `order`

---

### Modules

| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| GET | `/api/v1/modules/` | No | List published modules |
| GET | `/api/v1/modules/{slug}/` | No | Retrieve module with contents |
| GET | `/api/v1/modules/{slug}/content/` | No | Get content sections only |

**Query parameters:**
- `difficulty` — filter by `beginner`, `intermediate`, or `advanced`
- `category__slug` — filter by category slug
- `search` — search title and description
- `ordering` — sort by `order`, `difficulty`, `estimated_time`, `created_at`

**List response fields:** `id`, `slug`, `title`, `description`, `category_name`, `difficulty`, `estimated_time`, `is_published`

**Detail response** adds: `contents[]`, `prerequisites_list[]`, `category{}`, `created_at`, `updated_at`

---

### Progress (Auth Required)

| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| GET | `/api/v1/progress/` | Yes | List user's progress entries |
| POST | `/api/v1/progress/` | Yes | Create a progress entry |
| GET | `/api/v1/progress/{id}/` | Yes | Retrieve a progress entry |
| PUT | `/api/v1/progress/{id}/` | Yes | Update a progress entry |
| PATCH | `/api/v1/progress/{id}/` | Yes | Partially update progress |
| DELETE | `/api/v1/progress/{id}/` | Yes | Delete a progress entry |
| GET | `/api/v1/progress/summary/` | Yes | Aggregated progress summary |

**Query parameters:** `status` (filter), `ordering` (`started_at`, `completed_at`)

**Progress entry fields:** `id`, `module` (slug), `module_title`, `status`, `started_at`, `completed_at`, `time_spent`

**Summary response:**
```json
{
  "total_modules": 15,
  "completed": 5,
  "in_progress": 3,
  "completion_percentage": 33.3,
  "total_time_minutes": 120
}
```

**Creating a progress entry:**
```json
POST /api/v1/progress/
{
  "module": "models-and-migrations",
  "status": "in_progress"
}
```

---

### Activity (Auth Required)

| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| GET | `/api/v1/activity/` | Yes | List user's activity logs |
| GET | `/api/v1/activity/{id}/` | Yes | Retrieve an activity entry |

**Response fields:** `id`, `activity_type`, `module_title`, `details`, `created_at`

**Activity types:** `module_started`, `module_completed`, `code_executed`, `badge_earned`

---

### Badges

| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| GET | `/api/v1/badges/` | No | List all badges |
| GET | `/api/v1/badges/{slug}/` | No | Retrieve a badge |

**Query parameters:** `badge_type` (filter by `module_completion`, `level_completion`, `streak`, `special`)

**Response fields:** `id`, `name`, `slug`, `description`, `icon`, `badge_type`, `criteria`, `points`

---

### User Badges (Auth Required)

| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| GET | `/api/v1/user-badges/` | Yes | List badges earned by user |
| GET | `/api/v1/user-badges/{id}/` | Yes | Retrieve an earned badge |

**Response fields:** `id`, `badge{}` (nested badge object), `earned_at`

---

### Leaderboard

| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| GET | `/api/v1/leaderboard/` | No | List leaderboard entries |
| GET | `/api/v1/leaderboard/{id}/` | No | Retrieve a leaderboard entry |

**Response fields:** `id`, `username`, `total_points`, `modules_completed`, `rank`, `last_updated`

---

### Search

| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| GET | `/api/v1/search/?q={query}` | No | Search published modules |

**Query parameters:**
- `q` (required) — search term
- `difficulty` — optional difficulty filter

**Response:**
```json
{
  "query": "models",
  "count": 3,
  "results": [...]
}
```

---

### Code Execution

| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| POST | `/api/v1/execute/` | No | Execute Python code in sandbox |

**Request:**
```json
{
  "code": "print('Hello, Django!')"
}
```

**Response:**
```json
{
  "success": true,
  "output": "Hello, Django!\n",
  "error": "",
  "execution_time": 0.042
}
```

**Constraints:** 5-second timeout, 50 MB memory limit, restricted imports (no `os`, `subprocess`, `sys`, etc.)

---

## Interactive Documentation

| URL | Tool |
|-----|------|
| `/api/docs/` | Swagger UI — try endpoints interactively |
| `/api/redoc/` | ReDoc — clean, readable reference |
| `/api/schema/` | Raw OpenAPI 3.0 JSON schema |
| `/api/` | Built-in API explorer page |
