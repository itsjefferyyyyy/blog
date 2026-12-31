"""Setup commands: python -m app.cli create-author you@example.com | import-articles ../content"""

import argparse
import getpass
import sys
from pathlib import Path

from sqlalchemy import select

from .articles import slugify
from .auth import set_author
from .db import Base, SessionLocal, engine
from .models import Article
from .schemas import ArticleIn


def parse(text: str) -> ArticleIn:
    _, head, body = text.replace("\r\n", "\n").split("---\n", 2)
    fields = dict(line.split(": ", 1) for line in head.strip().splitlines())
    return ArticleIn(**fields, body=body.strip())


def import_articles(folder: Path) -> int:
    """Add Markdown files as drafts. Articles with the same address are left alone."""
    added = 0
    with SessionLocal() as db:
        for file in sorted(folder.glob("*.md")):
            if file.stem == "README" or db.scalar(
                select(Article.id).where(Article.slug == file.stem)
            ):
                continue
            if file.stem != slugify(file.stem):
                raise ValueError(f"{file.name}: use lower case letters, digits and hyphens.")
            try:
                data = parse(file.read_text(encoding="utf-8"))
            except ValueError as error:
                raise ValueError(f"{file.name}: {error}") from error
            db.add(Article(**data.model_dump(), slug=file.stem))
            added += 1
        db.commit()
    return added


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    commands = parser.add_subparsers(dest="command", required=True)
    author = commands.add_parser("create-author", help="create the author or reset the password")
    author.add_argument("email")
    articles = commands.add_parser("import-articles", help="add Markdown files as drafts")
    articles.add_argument("folder", type=Path)
    args = parser.parse_args()

    Base.metadata.create_all(engine)
    if args.command == "import-articles":
        if not args.folder.is_dir():
            sys.exit(f"{args.folder} is not a folder.")
        try:
            print(f"Added {import_articles(args.folder)} drafts.")
        except ValueError as error:
            sys.exit(str(error))
        return
    password = getpass.getpass("Password (at least 12 characters): ")
    if password != getpass.getpass("Repeat password: "):
        sys.exit("The passwords do not match.")
    try:
        with SessionLocal() as db:
            set_author(db, args.email, password)
    except ValueError as error:
        sys.exit(str(error))
    print("Author saved. You can log in now.")


if __name__ == "__main__":
    main()
