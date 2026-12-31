import json
import sys
from hashlib import sha256

import httpx
import pytest
from PIL import Image

from itsjefffff_cli import main as cli
from itsjefffff_cli.api import Api
from itsjefffff_cli.config import Config, clean_url, config_file
from itsjefffff_cli.convert import Converter
from itsjefffff_cli.errors import BlogError
from itsjefffff_cli.note import read
from itsjefffff_cli.pictures import prepare
from itsjefffff_cli.vault import Vault

HEAD = "---\ntopic: physics\nsummary: Short.\n---\n"


@pytest.fixture
def vault(tmp_path):
    root = tmp_path / "vault"
    (root / ".obsidian").mkdir(parents=True)
    (root / "Posts").mkdir()
    (root / "Attachments").mkdir()
    Image.new("RGB", (40, 30), "red").save(root / "Attachments/My wave.png")
    (root / "Posts/Black holes.md").write_text(HEAD + "Text", encoding="utf-8")
    return root


@pytest.fixture
def convert(vault):
    note = vault / "Posts/Note.md"
    note.write_text("")
    converter = Converter(
        Vault(note),
        lambda file: f"/images/{file.name.replace(' ', '')}",
        lambda file: "/articles/black-holes" if file.stem == "Black holes" else None,
    )
    result = converter.convert
    return lambda text: (result(text), converter.warnings)


@pytest.mark.parametrize(
    ("obsidian", "blog"),
    [
        ("![[My wave.png]]", "![](/images/Mywave.png)"),
        ("![[my WAVE.png|A wave|300]]", "![A wave](/images/Mywave.png)"),
        ("![[Attachments/My wave.png|300x200]]", "![](/images/Mywave.png)"),
        ("![A|300](../Attachments/My%20wave.png)", "![A](/images/Mywave.png)"),
        ("![A](<../Attachments/My wave.png>)", "![A](/images/Mywave.png)"),
        ("![A](https://a.b/c.png)", "![A](https://a.b/c.png)"),
        ("See [[Black holes]].", "See [Black holes](/articles/black-holes)."),
        ("[[Black holes#Event horizon|here]]", "[here](/articles/black-holes#event-horizon)"),
        ("| [[Black holes\\|b]] |", "| [b](/articles/black-holes) |"),
        ("[b](Black%20holes.md)", "[b](/articles/black-holes)"),
        ("[[#The idea]]", "[The idea](#the-idea)"),
        ("[a](https://a.b) ", "[a](https://a.b)"),
        ("a %%secret%% b", "a  b"),
        ("a\n\n%%\nsecret\n\n```\nx\n```\n%%", "a"),
        ("==Important==", "**Important**"),
        ("It costs $5 and $10.", r"It costs \$5 and \$10."),
        ("$E = mc^2$ and $x$", "$E = mc^2$ and $x$"),
        ("$$E = mc^2$$", "$$\nE = mc^2\n$$"),
        ("$$a\n+ b$$", "$$\na\n+ b\n$$"),
        ("> $$a$$", "> $$\n> a\n> $$"),
        ("`$5 [[x]] ==y==`", "`$5 [[x]] ==y==`"),
        ("```py\na = '$5'\n\n\n\n# [[x]] %%\n```", "```py\na = '$5'\n\n\n\n# [[x]] %%\n```"),
        ("> [!note] Careful\n> Hot", "> **Careful**\n>\n> Hot"),
        ("> [!tip]-\n> Hot", "> **Tip**\n>\n> Hot"),
        ("one\ntwo\n\nthree", "one  \ntwo\n\nthree"),
        ("text\n- a\n- b", "text\n- a\n- b"),
        ("Text\n\n#physics #ai", "Text"),
        ("Text ^block-1", "Text"),
    ],
)
def test_obsidian_syntax(convert, obsidian, blog):
    assert convert(obsidian)[0] == blog


def test_missing_link_becomes_text(convert):
    text, warnings = convert("See [[Private note|this]] and [that](Private.md).")
    assert text == "See this and that."
    assert len(warnings) == 2


@pytest.mark.parametrize("text", ["![[gone.png]]", "![[Black holes]]", "a %% b", "```\nopen"])
def test_problems_stop_publishing(convert, text):
    with pytest.raises(BlogError):
        convert(text)


def test_strict_line_breaks(vault):
    (vault / ".obsidian/app.json").write_text('{"strictLineBreaks": true}')
    converter = Converter(Vault(vault / "Posts/Black holes.md"), str, str)
    assert converter.convert("one\ntwo") == "one\ntwo"


def test_properties(tmp_path):
    file = tmp_path / "Über Wellen.md"
    file.write_text(
        '---\ntags: [physics, x]\ndescription: "A: b"\nmood: good\n---\n# Waves\n\nText\n',
        encoding="utf-8",
    )
    note = read(file)
    assert note.slug == "ueber-wellen"
    assert note.fields == {"summary": "A: b", "title": "Waves", "topic": "physics"}
    assert note.body == "Text"
    assert note.unused == ["mood"]


@pytest.mark.parametrize(
    "head", ["topic: cooking", "title: a: b", "slug: Not Ok", "cover: [[a.png]]"]
)
def test_bad_properties(tmp_path, head):
    file = tmp_path / "a.md"
    file.write_text(f"---\n{head}\n---\nText")
    with pytest.raises(BlogError):
        read(file)


def test_picture_is_shrunk_and_loses_its_position(tmp_path):
    file = tmp_path / "photo.jpg"
    exif = Image.Exif()
    exif[0x010F] = "Camera"
    exif.get_ifd(0x8825)[1] = "N"
    Image.new("RGB", (5000, 1000), "blue").save(file, exif=exif)
    data, kind = prepare(file)
    (tmp_path / "out.jpg").write_bytes(data)
    with Image.open(tmp_path / "out.jpg") as out:
        assert out.size == (2000, 400) and not out.getexif()
    assert kind == "image/jpeg"


@pytest.mark.parametrize("url", ["http://example.com", "example.com", "ftp://a.b"])
def test_unsafe_server(url):
    with pytest.raises(BlogError):
        clean_url(url)
    assert clean_url("https://a.b/api/") == "https://a.b"


class Server:
    """The part of the backend the CLI uses."""

    def __init__(self):
        self.articles = {}
        self.images = {}
        self.writes = 0
        self.clock = 0
        self.refreshed = 0
        self.site_status = 204

    def __call__(self, request):
        path = request.url.path.removeprefix("/api")
        if path == "/auth/login":
            return httpx.Response(200, json={"access_token": "secret", "expires_in": 1})
        if request.headers.get("authorization") != "Bearer secret":
            return httpx.Response(401, json={"detail": "Log in first."})
        if path == "/revalidate":
            self.refreshed += 1
            return httpx.Response(self.site_status)
        if path == "/admin/images":
            url = f"/images/{sha256(request.content).hexdigest()}.png"
            self.images[url] = request.content
            return httpx.Response(201, json={"url": url})
        if request.method == "GET":
            number = path.removeprefix("/admin/articles").strip("/")
            found = self.articles[int(number)] if number else list(self.articles.values())
            return httpx.Response(200, json=found)
        self.writes += 1
        self.clock += 1
        new = request.method == "POST"
        number = len(self.articles) + 1 if new else int(path.rpartition("/")[2])
        blank = {"id": number, "summary": "", "cover_image": "", "cover_alt": ""}
        article = self.articles.get(number, blank) | json.loads(request.content)
        article["updated_at"] = str(self.clock)
        self.articles[number] = article
        return httpx.Response(201 if new else 200, json=article)


@pytest.fixture
def server(monkeypatch, tmp_path):
    fake = Server()
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setattr(
        cli, "Api", lambda url, token="": Api(url, token, httpx.MockTransport(fake))
    )
    monkeypatch.setattr("getpass.getpass", lambda _: "password")
    run("login", "--email", "a@b.c")
    return fake


def run(*args):
    old, sys.argv = sys.argv, ["blog", *map(str, args)]
    try:
        cli.main()
    finally:
        sys.argv = old


def test_publish_update_and_unpublish(server, vault, capsys):
    note = vault / "Posts/Waves.md"
    note.write_text(HEAD + "![[My wave.png]]\n\n[[Black holes]]")
    run("publish", note, vault / "Posts/Black holes.md")
    first = server.articles[1]
    assert first["slug"] == "waves" and first["status"] == "published"
    assert first["body"].endswith("[Black holes](/articles/black-holes)")
    assert len(server.images) == 1
    assert "http://localhost:3000/articles/waves" in capsys.readouterr().out

    run("publish", note)
    assert server.writes == 2 and "No changes" in capsys.readouterr().out

    note.write_text(HEAD + "New text")
    run("publish", note)
    assert len(server.articles) == 2 and server.articles[1]["body"] == "New text"

    run("unpublish", note)
    assert server.articles[1]["status"] == "draft"
    run("publish", note)
    assert server.articles[1]["status"] == "published"
    assert server.refreshed == 5


def test_website_not_refreshed(server, vault):
    server.site_status = 502
    with pytest.raises(SystemExit, match="24 hours"):
        run("publish", vault / "Posts/Black holes.md")
    assert server.articles[1]["status"] == "published"


def test_change_made_elsewhere_is_not_lost(server, vault):
    note = vault / "Posts/Black holes.md"
    run("publish", note)
    server.articles[1] |= {"body": "Edited in the browser", "updated_at": "later"}
    with pytest.raises(SystemExit, match="--yes"):
        run("publish", note)
    assert server.articles[1]["body"] == "Edited in the browser"
    run("publish", "--yes", note)
    assert server.articles[1]["body"] == "Text"


def test_one_bad_file_changes_nothing(server, vault):
    bad = vault / "Posts/Bad.md"
    bad.write_text(HEAD + "![[My wave.png]] ![[gone.png]]")
    with pytest.raises(SystemExit, match="gone.png"):
        run("publish", vault / "Posts/Black holes.md", bad)
    assert not server.articles and not server.images


def test_dry_run_and_draft(server, vault, capsys):
    note = vault / "Posts/Black holes.md"
    run("publish", "--dry-run", note)
    assert not server.articles and "Text" in capsys.readouterr().out
    run("publish", "--draft", note)
    assert server.articles[1]["status"] == "draft"
    run("publish", note)
    with pytest.raises(SystemExit, match="unpublish"):
        run("publish", "--draft", note)


def test_token_is_private_and_expiry_is_explained(server, vault):
    assert config_file().stat().st_mode & 0o077 == 0
    config = Config.load()
    config.token = "old"
    config.save()
    with pytest.raises(SystemExit, match="blog login"):
        run("list")
