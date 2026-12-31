"""The "blog" command."""

import argparse
import getpass
import sys
from dataclasses import dataclass
from pathlib import Path

from .api import Api
from .config import Config, clean_url, is_local
from .convert import WEB, Converter
from .errors import BlogError
from .note import TOPICS, Note, read, slug_of
from .pictures import prepare
from .vault import Vault

FIELDS = ("title", "summary", "topic", "cover_image", "cover_alt", "body", "status")


@dataclass
class Job:
    file: Path
    note: Note
    vault: Vault
    old: dict | None
    data: dict
    warnings: list[str]


def confirm(question: str, yes: bool) -> bool:
    if yes:
        return True
    if not sys.stdin.isatty():
        raise BlogError(f"{question} Add --yes to agree.")
    return input(f"{question} [y/N] ").strip().lower() in {"y", "yes", "j", "ja"}


def connect() -> tuple[Config, Api]:
    config = Config.load()
    if not config.token:
        raise BlogError('Log in first: "blog login --server https://…".')
    return config, Api(config.server, config.token)


def address(config: Config, slug: str) -> str:
    return f"{config.site}/articles/{slug}"


def login(args: argparse.Namespace) -> None:
    config = Config.load()
    server = clean_url(args.server or config.server or "http://localhost:8000")
    if server != config.server:
        config = Config(server=server, site="http://localhost:3000" if is_local(server) else "")
    if args.site:
        config.site = clean_url(args.site)
    print(f"Server: {server}")
    if not config.site:
        config.site = clean_url(input("Address of the website: "))
    email = args.email or input("Email: ")
    config.token = Api(server).login(email, getpass.getpass("Password: "))
    config.save()
    print("Logged in. The login lasts 14 days.")


def logout(_: argparse.Namespace) -> None:
    config = Config.load()
    if config.token:
        try:
            Api(config.server, config.token).logout()
        finally:
            config.token = ""
            config.save()
    print("Logged out.")


def body_and_cover(job: Job, slugs: dict[Path, str], online: set[str], picture) -> list[str]:
    """Convert the note into job.data and return the warnings."""

    def article(file: Path) -> str | None:
        try:
            slug = slugs.get(file) or slug_of(file)
        except (BlogError, OSError, UnicodeDecodeError):
            return None
        return f"/articles/{slug}" if slug in online else None

    converter = Converter(job.vault, picture, article)
    job.data["body"] = converter.convert(job.note.body)
    cover = job.note.fields.get("cover_image")
    if cover:
        cover = cover.removeprefix("!").removeprefix("[[").removesuffix("]]").split("|")[0]
        if not WEB.match(cover) and not cover.startswith(("/covers/", "/images/")):
            cover = converter.local_picture(cover)
        job.data["cover_image"] = cover
    return converter.warnings


def load(file: Path, args: argparse.Namespace, api: Api, articles: dict[str, dict]) -> Job:
    if file.suffix.lower() != ".md" or not file.is_file():
        raise BlogError("This is not a Markdown file.")
    note = read(file)
    old = api.article(articles[note.slug]["id"]) if note.slug in articles else None
    if args.draft and old and old["status"] == "published":
        raise BlogError(
            f'The article is online. Take it offline with "blog unpublish {note.slug}".'
        )
    data = {key: old[key] for key in FIELDS} if old else {}
    data |= note.fields
    if args.topic:
        data["topic"] = args.topic
    if "topic" not in data:
        raise BlogError(f"Add a topic property: {', '.join(TOPICS)}.")
    data["status"] = "draft" if args.draft else "published"
    data["slug"] = note.slug
    warnings = []
    if not data.get("summary"):
        warnings.append("There is no summary, so the article has no short text on the home page.")
    if note.unused:
        warnings.append(f"Not used: {', '.join(note.unused)}.")
    return Job(file, note, Vault(file), old, data, warnings)


def publish(args: argparse.Namespace) -> None:
    config, api = connect()
    articles = api.articles()

    # First check every file completely, so that a mistake leaves the blog untouched.
    jobs: list[Job] = []
    problems = []
    for file in dict.fromkeys(path.resolve() for path in args.files):
        try:
            job = load(file, args, api, articles)
            twin = next((other for other in jobs if other.note.slug == job.note.slug), None)
            if twin:
                raise BlogError(f'Has the same address "{job.note.slug}" as {twin.file.name}.')
            jobs.append(job)
        except (BlogError, OSError) as error:
            problems.append(f"{file.name}: {error}")
    slugs = {job.file: job.note.slug for job in jobs}
    online = {slug for slug, item in articles.items() if item["status"] == "published"}
    if not args.draft:
        online |= set(slugs.values())
    pictures: dict[Path, tuple[bytes, str]] = {}

    def check(file: Path) -> str:
        if file not in pictures:
            pictures[file] = prepare(file)
        return file.name

    for job in jobs:
        try:
            job.warnings += body_and_cover(job, slugs, online, check)
            if not args.draft and not job.data["body"]:
                raise BlogError("Write some text before you publish.")
            if len(job.data["body"]) > 200_000:
                raise BlogError("The text is too long, at most 200,000 characters fit.")
        except (BlogError, OSError) as error:
            problems.append(f"{job.file.name}: {error}")
    if problems:
        raise BlogError("\n".join([*problems, "Nothing was changed on the blog."]))

    if args.dry_run:
        for job in jobs:
            show_warnings(job)
            print(f"{'Update' if job.old else 'New'}: {address(config, job.note.slug)}\n")
            for key in FIELDS[:-2]:
                print(f"{key}: {job.data.get(key, '')}")
            print(f"\n{job.data['body']}\n")
        print("This was only a preview, nothing was changed on the blog.")
        return

    uploaded: dict[Path, str] = {}

    def upload(file: Path) -> str:
        if file not in uploaded:
            uploaded[file] = api.upload(*pictures[file])
        return uploaded[file]

    # Ask everything before the first change.
    jobs = [job for job in jobs if may_replace(job, config, args.yes)]
    try:
        for job in jobs:
            send(job, args, config, api, slugs, online, upload)
    except BlogError:
        api.refresh(config.site)  # some articles may have been saved already
        raise
    if not args.draft:
        refresh(config, api)


def refresh(config: Config, api: Api) -> None:
    """The website keeps articles for up to a day. Ask it to load them again."""
    problem = api.refresh(config.site)
    if problem:
        raise BlogError(
            f"The blog has saved this, but the website may show the old state for up to 24 hours "
            f"({problem}). Run the same command again to retry."
        )


def may_replace(job: Job, config: Config, yes: bool) -> bool:
    slug, old = job.note.slug, job.old
    if not old or config.seen.get(slug) == old["updated_at"]:
        return True
    question = (
        f'"{old["title"]}" ({slug}) is already on the blog and was changed or created '
        f"somewhere else. Replace it with {job.file.name}?"
    )
    if confirm(question, yes):
        return True
    print(f"Skipped: {job.file.name}")
    return False


def show_warnings(job: Job) -> None:
    for warning in job.warnings:
        print(f"{job.file.name}: {warning}", file=sys.stderr)


def send(job: Job, args, config: Config, api: Api, slugs, online, upload) -> None:
    slug, old = job.note.slug, job.old
    body_and_cover(job, slugs, online, upload)
    show_warnings(job)
    if old and all(job.data[key] == old[key] for key in FIELDS):
        saved, verb = old, "No changes"
    else:
        saved = api.save(old["id"] if old else None, job.data)
        verb = "Draft saved" if args.draft else "Published"
        if old and old["status"] == "published":
            verb = "Updated"
    config.seen[slug] = saved["updated_at"]
    config.save()
    where = f"{config.site}/write/{saved['id']}" if args.draft else address(config, slug)
    print(f"{verb}: {where}")


def unpublish(args: argparse.Namespace) -> None:
    config, api = connect()
    file = Path(args.article)
    slug = slug_of(file) if file.is_file() else args.article
    item = api.articles().get(slug)
    if item is None:
        raise BlogError(f'There is no article "{slug}" on the blog.')
    if item["status"] == "draft":
        refresh(config, api)
        print(f"Already offline: {slug}")
        return
    old = api.article(item["id"])
    saved = api.save(old["id"], {key: old[key] for key in FIELDS} | {"status": "draft"})
    if config.seen.get(slug) == old["updated_at"]:
        config.seen[slug] = saved["updated_at"]
        config.save()
    refresh(config, api)
    print(f"Offline: {slug}. The text is kept as a draft.")


def list_articles(_: argparse.Namespace) -> None:
    _, api = connect()
    for slug, item in api.articles().items():
        print(f"{item['status']:<10} {slug}  ({item['title']})")


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(prog="blog", description="Publish Obsidian notes on the blog.")
    commands = result.add_subparsers(dest="command", required=True)

    command = commands.add_parser("login", help="log in and remember the server")
    command.add_argument(
        "--server", help="address of the backend, for example https://….vercel.app"
    )
    command.add_argument("--site", help="address of the website")
    command.add_argument("--email")
    command.set_defaults(run=login)

    commands.add_parser("logout", help="end the login").set_defaults(run=logout)

    command = commands.add_parser("publish", help="publish notes or update their articles")
    command.add_argument("files", nargs="+", type=Path, metavar="note.md")
    command.add_argument("--draft", action="store_true", help="save without publishing")
    command.add_argument("--topic", choices=TOPICS, help="use this topic")
    command.add_argument("--dry-run", action="store_true", help="show the result, change nothing")
    command.add_argument("--yes", action="store_true", help="replace articles without asking")
    command.set_defaults(run=publish)

    command = commands.add_parser("unpublish", help="take an article offline, keep it as a draft")
    command.add_argument("article", metavar="note.md|address")
    command.set_defaults(run=unpublish)

    commands.add_parser("list", help="show all articles").set_defaults(run=list_articles)
    return result


def main() -> None:
    args = parser().parse_args()
    try:
        args.run(args)
    except BlogError as error:
        sys.exit(str(error))
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nStopped.")
