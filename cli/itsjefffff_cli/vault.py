"""Finds the notes and pictures an Obsidian note refers to."""

import json
import os
import unicodedata
from functools import cached_property
from pathlib import Path


def same(name: str) -> str:
    """macOS may store "ü" as two characters, and Obsidian ignores upper and lower case."""
    return unicodedata.normalize("NFC", name).casefold()


class Vault:
    def __init__(self, note: Path):
        self.note = note.resolve()
        folder = self.note.parent
        self.root = next(
            (p for p in (folder, *folder.parents) if (p / ".obsidian").is_dir()), folder
        )

    @cached_property
    def files(self) -> dict[str, Path]:
        """Every visible file, by its path inside the vault."""
        found = {}
        for folder, subfolders, names in os.walk(self.root):
            subfolders[:] = [name for name in subfolders if not name.startswith(".")]
            for name in names:
                path = Path(folder, name)
                found[same(path.relative_to(self.root).as_posix())] = path
        return found

    @cached_property
    def strict_line_breaks(self) -> bool:
        try:
            settings = json.loads((self.root / ".obsidian/app.json").read_text(encoding="utf-8"))
            return settings.get("strictLineBreaks") is True
        except (OSError, ValueError, AttributeError):
            return False

    def find(self, target: str) -> Path | None:
        """Look next to the note, then from the top of the vault, then anywhere by name."""
        target = target.strip()
        here = self.note.parent.relative_to(self.root).as_posix()
        for name in (target, target + ".md"):
            for start in (here, "."):
                path = os.path.normpath(os.path.join(start, name.lstrip("/")))
                if file := self.files.get(same(path)):
                    return file
        if target.startswith("."):
            return None
        for name in (target, target + ".md"):
            ending = "/" + same(name.lstrip("/"))
            matches = [key for key in self.files if ("/" + key).endswith(ending)]
            if matches:
                return self.files[min(matches, key=lambda key: (key.count("/"), key))]
        return None
