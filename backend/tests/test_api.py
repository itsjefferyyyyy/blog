import os
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import auth, cli, images, main
from app.db import Base, database_url, get_db, normalise_url, set_up
from app.main import app
from app.models import Author

EMAIL, PASSWORD = "author@example.com", "correct horse battery"
DRAFT = {"title": "What's a qubit?", "topic": "physics", "body": "Hello"}
LIVE = DRAFT | {"status": "published"}


@pytest.fixture
def sessions():
    """In-memory SQLite, or the empty PostgreSQL database in TEST_DATABASE_URL."""
    if url := os.environ.get("TEST_DATABASE_URL"):
        engine = create_engine(normalise_url(url))
        Base.metadata.drop_all(engine)
    else:
        engine = create_engine(
            "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
        )
    Base.metadata.create_all(engine)
    yield sessionmaker(engine, expire_on_commit=False)
    engine.dispose()


@pytest.fixture
def client(sessions):
    def db():
        with sessions() as session:
            yield session

    app.dependency_overrides[get_db] = db
    with sessions() as session:
        auth.set_author(session, EMAIL, PASSWORD)
    yield TestClient(app)
    app.dependency_overrides.clear()


def log_in(client, email=EMAIL, password=PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


@pytest.fixture
def writer(client):
    client.headers["Authorization"] = f"Bearer {log_in(client).json()['access_token']}"
    return client


def create(client, **fields):
    response = client.post("/api/admin/articles", json=DRAFT | fields)
    assert response.status_code == 201, response.text
    return response.json()


def test_writing_needs_login(client):
    assert client.get("/api/admin/articles").status_code == 401
    assert client.post("/api/admin/articles", json=DRAFT).status_code == 401
    assert client.put("/api/admin/articles/1", json=DRAFT).status_code == 401
    assert client.delete("/api/admin/articles/1").status_code == 401
    assert client.get("/api/auth/me").status_code == 401


def test_login_and_logout(client):
    wrong, unknown = log_in(client, password="nope"), log_in(client, email="x@example.com")
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()

    done = log_in(client, email=EMAIL.upper())
    assert done.json()["expires_in"] == 14 * 86400
    headers = {"Authorization": f"Bearer {done.json()['access_token']}"}
    assert client.get("/api/auth/me", headers=headers).json() == {"email": EMAIL}
    assert client.post("/api/auth/logout", headers=headers).status_code == 204
    assert client.get("/api/auth/me", headers=headers).status_code == 401


def test_too_many_wrong_passwords(client, monkeypatch):
    for _ in range(auth.MAX_FAILURES):
        assert log_in(client, password="nope").status_code == 401
    assert log_in(client).status_code == 429
    monkeypatch.setattr(auth, "FAILURE_WINDOW", auth.timedelta(0))
    assert log_in(client).status_code == 200


def test_password_reset_ends_sessions(writer, sessions):
    with sessions() as db:
        auth.set_author(db, EMAIL, "another long password")
    assert writer.get("/api/auth/me").status_code == 401


def test_drafts_stay_private(writer):
    draft = create(writer)
    url = f"/api/admin/articles/{draft['id']}"
    assert (draft["slug"], draft["status"]) == ("whats-a-qubit", "draft")
    assert writer.get("/api/articles").json() == {"items": [], "total": 0}
    assert writer.get("/api/articles/whats-a-qubit").status_code == 404

    writer.put(url, json=LIVE)
    assert "body" not in writer.get("/api/articles").json()["items"][0]
    assert writer.get("/api/articles/whats-a-qubit").json()["body"] == "Hello"

    writer.put(url, json=DRAFT)
    assert writer.get("/api/articles/whats-a-qubit").status_code == 404
    assert len(writer.get("/api/admin/articles").json()) == 1


def test_address_and_date_stay_after_publishing(writer):
    url = f"/api/admin/articles/{create(writer)['id']}"
    first = writer.put(url, json=LIVE | {"title": "Qubits"}).json()
    assert first["slug"] == "qubits"
    assert first["published_at"].endswith("Z")
    assert writer.put(url, json=DRAFT | {"title": "New"}).json()["slug"] == "qubits"
    again = writer.put(url, json=LIVE | {"title": "New"}).json()
    assert (again["slug"], again["published_at"]) == ("qubits", first["published_at"])


def test_same_title_gets_its_own_address(writer):
    assert create(writer)["slug"] == "whats-a-qubit"
    assert create(writer)["slug"] == "whats-a-qubit-2"


def test_chosen_address(writer):
    def put(article, **fields):
        return writer.put(f"/api/admin/articles/{article['id']}", json=DRAFT | fields)

    first = create(writer, slug="qubit")
    assert first["slug"] == "qubit"
    taken = writer.post("/api/admin/articles", json=DRAFT | {"slug": "qubit"})
    assert taken.status_code == 409
    assert put(first, title="New", slug="qubit").json()["slug"] == "qubit"
    assert put(first, slug="bit").json()["slug"] == "bit"
    assert put(create(writer), slug="bit").status_code == 409

    assert put(first, slug="bit", status="published").status_code == 200
    assert put(first, slug="other").status_code == 409
    assert put(first, title="Newer").json()["slug"] == "bit"
    for bad in ("Bit", "a--b", "-a", "a/b", ""):
        response = writer.post("/api/admin/articles", json=DRAFT | {"slug": bad})
        assert response.status_code == 422, bad


PNG = b"\x89PNG\r\n\x1a\n" + b"pixels"


def test_images(client, writer):
    def upload(data):
        return writer.post("/api/admin/images", content=data, headers={"Content-Type": "image/png"})

    done = upload(PNG)
    assert done.status_code == 201
    assert upload(PNG).json() == done.json()
    url = done.json()["url"]
    assert url.startswith("/images/") and url.endswith(".png")
    assert create(writer, cover_image=url)["cover_image"] == url

    assert upload(b"\xff\xd8\xff-").json()["url"].endswith(".jpg")
    assert upload(b"RIFF1234WEBPVP8 ").json()["url"].endswith(".webp")
    assert upload(b"<svg onload='alert(1)'>").status_code == 415
    assert upload(b"").status_code == 415
    assert upload(PNG.ljust(images.MAX_BYTES, b"x")).status_code == 201
    assert upload(PNG.ljust(images.MAX_BYTES + 1, b"x")).status_code == 413

    del client.headers["Authorization"]
    assert upload(PNG).status_code == 401
    shown = client.get(f"/api{url}")
    assert (shown.content, shown.headers["content-type"]) == (PNG, "image/png")
    assert "immutable" in shown.headers["cache-control"]
    assert shown.headers["x-content-type-options"] == "nosniff"
    assert client.get("/api/images/nope.png").status_code == 404


def test_filter_and_search(writer):
    create(writer, status="published")
    create(
        writer, title="Neurons", topic="neurotechnology", body="100% electric", status="published"
    )
    create(writer, title="Hidden electric draft")
    assert writer.get("/api/articles?topic=physics").json()["total"] == 1
    assert writer.get("/api/articles?q=ELECTRIC neurons").json()["total"] == 1
    assert writer.get("/api/articles?q=%25").json()["total"] == 1  # a literal percent sign
    assert writer.get("/api/articles?topic=cooking").status_code == 422
    page = writer.get("/api/articles?limit=1&offset=1").json()
    assert (len(page["items"]), page["total"]) == (1, 2)


def test_related_prefers_same_topic(writer):
    create(writer, status="published")
    create(writer, title="Second", status="published")
    create(writer, title="Neurons", topic="neurotechnology", status="published")
    related = writer.get("/api/articles/whats-a-qubit").json()["related"]
    assert [a["title"] for a in related] == ["Second", "Neurons"]


def test_validation(writer):
    def status(**fields):
        return writer.post("/api/admin/articles", json=DRAFT | fields).status_code

    assert status(title=" ") == 422
    assert status(body=" ", status="published") == 422
    assert status(cover_image="javascript:alert(1)") == 422
    assert status(cover_image="//evil.example/x.jpg") == 422
    assert writer.get("/api/admin/articles").json() == []
    assert status(cover_image="/covers/code.jpg") == 201
    assert status(cover_image="https://example.com/a.jpg") == 201


def test_delete(writer):
    url = f"/api/admin/articles/{create(writer)['id']}"
    assert writer.delete(url).status_code == 204
    assert writer.get(url).status_code == 404


def test_import_adds_drafts_once(writer, sessions, monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "SessionLocal", sessions)
    (tmp_path / "README.md").write_text("Not an article")
    (tmp_path / "light.md").write_text(
        "---\ntitle: Light: a wave?\ntopic: physics\n---\n## Idea\n\n---\n\nText\n"
    )
    assert cli.import_articles(tmp_path) == 1
    assert cli.import_articles(tmp_path) == 0
    article = writer.get("/api/admin/articles/1").json()
    assert (article["slug"], article["title"]) == ("light", "Light: a wave?")
    assert (article["status"], article["body"]) == ("draft", "## Idea\n\n---\n\nText")

    keys = ("title", "topic", "body")
    live = {key: article[key] for key in keys} | {"status": "published"}
    assert writer.put("/api/admin/articles/1", json=live).json()["slug"] == "light"

    (tmp_path / "bad.md").write_text("---\ntitle: X\ntopic: cooking\n---\nText")
    with pytest.raises(ValueError, match="bad.md"):
        cli.import_articles(tmp_path)


def test_database_urls():
    assert normalise_url("postgres://u@h/d") == "postgresql+psycopg://u@h/d"
    assert normalise_url("sqlite:///x.db") == "sqlite:///x.db"
    assert database_url("sqlite:///x.db", on_vercel=False) == "sqlite:///x.db"
    assert database_url("postgres://h/d", on_vercel=True) == "postgresql+psycopg://h/d"
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        database_url("sqlite:///x.db", on_vercel=True)


@pytest.mark.skipif("TEST_DATABASE_URL" not in os.environ, reason="needs PostgreSQL")
def test_instances_can_start_together(monkeypatch):
    monkeypatch.setattr(main.settings, "author_email", EMAIL)
    monkeypatch.setattr(main.settings, "author_password", PASSWORD)
    engine = create_engine(normalise_url(os.environ["TEST_DATABASE_URL"]), pool_size=8)
    Base.metadata.drop_all(engine)
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(lambda _: set_up(engine, main.create_first_author), range(8)))
    with sessionmaker(engine)() as db:
        assert [author.email for author in db.scalars(select(Author))] == [EMAIL]
    engine.dispose()
