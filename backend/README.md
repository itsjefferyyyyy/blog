# Backend

FastAPI service for articles, search and the author login.

## Start

Needs [uv](https://docs.astral.sh/uv/).

```bash
cd backend
uv sync
uv run python -m app.cli create-author you@example.com
uv run python -m app.cli import-articles ../content   # optional, adds drafts
uv run uvicorn app.main:app --reload --port 8000
```

The API description is at http://localhost:8000/docs.

Run `create-author` again to change the password. This also logs you out everywhere.

## Images

`POST /api/admin/images` takes the raw bytes of a PNG, JPEG, GIF or WebP file up to 4 MB and answers with its address, `/images/<name>`. Images are stored in the database.

## Settings

Copy `.env.example` to `.env` or set environment variables.

| Name | Meaning |
| --- | --- |
| `DATABASE_URL` | PostgreSQL address. Without it, a local SQLite file is used. |
| `AUTHOR_EMAIL`, `AUTHOR_PASSWORD` | Create the author on first start, for hosts without a terminal. |

Tables are created on start. Changing an existing table later needs a migration.

## Tests

```bash
uv run ruff check . && uv run ruff format --check .
uv run pytest
TEST_DATABASE_URL=postgresql://user:password@localhost/test uv run pytest   # empties that database
```
