"""Remembers the server, the login and what was last sent from this computer."""

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from .errors import BlogError

LOCAL = {"localhost", "127.0.0.1", "::1"}


def config_file() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base, "itsjefffff", "config.json")


@dataclass
class Config:
    server: str = ""
    site: str = ""
    token: str = ""
    # Article address -> its "updated_at" after the last command. If the server has
    # another value, the article was changed somewhere else in the meantime.
    seen: dict[str, str] = field(default_factory=dict)

    @classmethod
    def load(cls) -> "Config":
        try:
            return cls(**json.loads(config_file().read_text(encoding="utf-8")))
        except FileNotFoundError:
            return cls()
        except (OSError, ValueError, TypeError) as error:
            raise BlogError(f"{config_file()} is damaged. Delete it and log in again.") from error

    def save(self) -> None:
        file = config_file()
        file.parent.mkdir(parents=True, exist_ok=True)
        temporary = file.with_suffix(".tmp")
        temporary.unlink(missing_ok=True)
        # Only the author may read the file, it holds the login token.
        with open(os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as out:
            json.dump(asdict(self), out, indent=2)
        temporary.replace(file)


def is_local(url: str) -> bool:
    return urlsplit(url).hostname in LOCAL


def clean_url(url: str) -> str:
    url = url.strip().rstrip("/").removesuffix("/api")
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise BlogError(f'"{url}" is not an address. It should look like https://example.com.')
    if parts.scheme == "http" and not is_local(url):
        raise BlogError("Use https, otherwise your password is sent unprotected.")
    return url
