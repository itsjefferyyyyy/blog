"""Reads the properties of an Obsidian note."""

import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .errors import BlogError

TOPICS = ("programming", "it", "ai", "neurotechnology", "physics")
# Property names that are also accepted, and what they mean.
ALIASES = {"description": "summary", "cover": "cover_image"}
TEXTS = ("title", "summary", "topic", "cover_image", "cover_alt", "slug")
OBSIDIAN = {"tags", "tag", "aliases", "alias", "cssclasses", "cssclass"}
LIMITS = {"title": 200, "summary": 400, "cover_alt": 300, "slug": 100}


@dataclass
class Note:
    slug: str
    # Only what the note states, so that other values on the blog are kept.
    fields: dict[str, str]
    body: str
    unused: list[str] = field(default_factory=list)


def slugify(text: str) -> str:
    """Same rule as the backend, but German umlauts are spelled out."""
    text = unicodedata.normalize("NFC", text).lower()
    text = text.translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}))
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    plain = re.sub(r"['’]", "", plain)
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-")[:100].strip("-")


def split(text: str) -> tuple[dict, str]:
    text = text.removeprefix("\ufeff").replace("\r\n", "\n")
    match = re.match(r"---[ \t]*\n(.*?)^---[ \t]*(?:\n|\Z)", text, re.S | re.M)
    if not match:
        return {}, text
    try:
        # BaseLoader keeps every value as text: "title: 2027" stays "2027".
        properties = yaml.load(match[1], Loader=yaml.BaseLoader) or {}
    except yaml.YAMLError as error:
        line = getattr(getattr(error, "problem_mark", None), "line", None)
        where = f" near line {line + 2}" if line is not None else ""
        raise BlogError(
            f"The properties cannot be read{where}. Put texts with a colon in quotes."
        ) from error
    if not isinstance(properties, dict):
        raise BlogError('The properties at the top must look like "topic: physics".')
    return properties, text[match.end() :]


def slug_of(file: Path, properties: dict | None = None) -> str:
    if properties is None:
        properties = split(file.read_text(encoding="utf-8"))[0]
    slug = str(properties.get("slug") or "").strip()
    if slug and slug != slugify(slug):
        raise BlogError(f'slug: use "{slugify(slug) or "my-article"}" instead of "{slug}".')
    slug = slug or slugify(file.stem)
    if not slug:
        raise BlogError("Add a slug property, the file name has no usable letters.")
    return slug


def read(file: Path) -> Note:
    try:
        properties, body = split(file.read_text(encoding="utf-8"))
    except UnicodeDecodeError as error:
        raise BlogError("The file is not UTF-8 text.") from error

    fields: dict[str, str] = {}
    unused = []
    for name, value in properties.items():
        key = str(name).strip().lower()
        key = ALIASES.get(key, key)
        if key not in TEXTS:
            if key not in OBSIDIAN:
                unused.append(str(name))
        elif not isinstance(value, str):
            hint = ' Put quotes around it: "[[picture.png]]".' if key == "cover_image" else ""
            raise BlogError(f"{name} must be a single text.{hint}")
        elif value.strip():
            fields[key] = value.strip()

    slug = slug_of(file, fields)
    fields.pop("slug", None)

    # The page shows the title itself, so a first "# Title" line is not repeated.
    heading = re.match(r"\s*# +(.+?)[ #]*(?:\n|\Z)", body)
    if heading and fields.get("title", heading[1]) == heading[1]:
        fields["title"] = heading[1]
        body = body[heading.end() :]
    fields.setdefault("title", unicodedata.normalize("NFC", file.stem))

    for key, limit in LIMITS.items():
        if len(fields.get(key, "")) > limit:
            raise BlogError(f"{key} is too long: {len(fields[key])} of {limit} characters.")

    if "topic" in fields:
        fields["topic"] = fields["topic"].lower()
        check_topic(fields["topic"])
    else:
        tags = properties.get("tags") or properties.get("tag") or []
        tags = re.split(r"[,\s]+", tags) if isinstance(tags, str) else tags
        tagged = {str(tag).lstrip("#").lower() for tag in tags} & set(TOPICS)
        if len(tagged) == 1:
            fields["topic"] = tagged.pop()
    return Note(slug, fields, body.strip(), unused)


def check_topic(topic: str) -> None:
    if topic not in TOPICS:
        raise BlogError(f'Unknown topic "{topic}". Use one of: {", ".join(TOPICS)}.')
