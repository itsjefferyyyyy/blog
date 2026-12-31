"""Turns Obsidian Markdown into the Markdown the blog shows."""

import re
from collections.abc import Callable
from pathlib import Path
from urllib.parse import unquote

from .errors import BlogError
from .pictures import SUFFIXES
from .vault import Vault

FENCE = re.compile(r"^(?P<quote>[ \t>]*(?:(?:[-*+]|\d+[.)])[ \t]+)?)(?P<mark>`{3,}|~{3,})(.*)$")
WEB = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//|#)", re.I)

# Tried in this order at every position. Code and formulas come first and stay as they are.
TOKEN = re.compile(
    r"""
    (?P<escape>\\[^\n])
  | (?P<code>(?<!`)(?P<ticks>`+)(?!`)(?:(?!\n[ \t]*\n).)+?(?<!`)(?P=ticks)(?!`))
  | (?P<comment>%%.*?%%|<!--.*?-->)
  | (?P<open_comment>%%|<!--)
  | (?P<display>\$\$(?P<formula>.+?)\$\$)
  | (?P<math>\$(?![\s$])(?:\\.|[^$\\\n])*?(?<![\s\\])\$(?!\d))
  | (?P<dollar>\$)
  | (?P<wiki>(?P<embed>!?)\[\[(?P<target>[^\[\]\n|]*?)\\?(?:\|(?P<label>[^\[\]\n]*))?\]\])
  | (?P<picture>!\[(?P<alt>[^\]\n]*)\]\((?P<src><[^>\n]+>|[^)\s]+)(?P<title>[ ]+"[^"\n]*")?\))
  | (?P<link>\[(?P<text>[^\[\]\n]+)\]\((?P<href><[^>\n]+>|[^)\s]+)(?P<rest>[ ]+"[^"\n]*")?\))
  | (?P<mark>==(?=\S)(?P<marked>[^\n]+?)(?<=\S)==)
  | (?P<html></?[a-z][a-z0-9-]*(?:\s[^<>\n]*)?/?>)
  | (?P<footnote>\^\[)
    """,
    re.X | re.S | re.I,
)


def anchor(heading: str) -> str:
    """The id the website gives a heading."""
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def escape(text: str) -> str:
    return re.sub(r"([\\\[\]*_`$<])", r"\\\1", text)


class Converter:
    def __init__(
        self,
        vault: Vault,
        picture: Callable[[Path], str],
        article: Callable[[Path], str | None],
    ):
        """picture returns the address of a picture, article that of a published note."""
        self.vault = vault
        self.picture = picture
        self.article = article
        self.warnings: list[str] = []

    def warn(self, text: str) -> None:
        if text not in self.warnings:
            self.warnings.append(text)

    def convert(self, text: str) -> str:
        text, blocks = self.set_code_aside(text)
        text = TOKEN.sub(self.replace, text)
        text = self.fix_lines(text)
        text = re.sub(r"\x00(\d+)\x00", lambda match: blocks[int(match[1])], text)
        return text.strip()

    def set_code_aside(self, text: str) -> tuple[str, list[str]]:
        """Replace code blocks by a placeholder, so nothing inside them changes."""
        out: list[str] = []
        blocks: list[str] = []
        block: list[str] = []
        closing = None
        for line in text.replace("\x00", "").split("\n"):
            if closing:
                block.append(line)
                if closing.match(line):
                    out[-1] += f"\x00{len(blocks)}\x00"
                    blocks.append("\n".join(block))
                    closing = None
                continue
            start = FENCE.match(line)
            if start and not (start["mark"][0] == "`" and "`" in start[3]):
                language = start[3].strip().split(" ")[0].lower()
                if language in {"mermaid", "dataview", "dataviewjs", "query"}:
                    self.warn(f'The "{language}" block is shown as plain code.')
                mark = start["mark"]
                closing = re.compile(rf"^[ \t>]*{re.escape(mark[0])}{{{len(mark)},}}[ \t]*$")
                out.append(start["quote"])
                block = [line[len(start["quote"]) :]]
                continue
            out.append(line)
        if closing:
            raise BlogError("A code block is never closed.")
        return "\n".join(out), blocks

    def replace(self, match: re.Match) -> str:
        text = match[0]
        for name in ("escape", "code", "math"):
            if match[name]:
                return text
        if match["comment"]:
            return ""
        if match["open_comment"]:
            raise BlogError(f'A comment starts with "{text}" but never ends.')
        if match["display"]:
            return self.formula(match)
        if match["dollar"]:
            return r"\$"
        if match["wiki"]:
            return self.wiki(match)
        if match["picture"]:
            src = match["src"].strip("<>")
            if WEB.match(src) or src.startswith(("/images/", "/covers/")):
                return text
            alt = self.without_size(match["alt"].split("|"))
            return f"![{alt}]({self.local_picture(unquote(src))}{match['title'] or ''})"
        if match["link"]:
            href = match["href"].strip("<>")
            shown = TOKEN.sub(self.replace, match["text"])
            if WEB.match(href) or href.startswith("/"):
                return f"[{shown}]({match['href']}{match['rest'] or ''})"
            path, _, heading = unquote(href).partition("#")
            address = self.address(path)
            if not address:
                return shown
            return f"[{shown}]({address}{'#' + anchor(heading) if heading else ''})"
        if match["mark"]:
            return f"**{TOKEN.sub(self.replace, match['marked'])}**"
        if match["html"]:
            self.warn(f"HTML is not supported and is shown as text: {text}")
        else:
            self.warn("Footnotes like ^[text] are shown as text. Use [^1] instead.")
        return text

    def formula(self, match: re.Match) -> str:
        """The website needs the $$ of a separate formula on lines of their own."""
        before = match.string[: match.start()].rpartition("\n")[2]
        after = match.string[match.end() :].partition("\n")[0]
        if after.strip() or not re.fullmatch(r"[ \t>]*", before):
            return match[0]
        lines = [line.strip(" \t") for line in match["formula"].strip().split("\n")]
        if ">" in before:
            lines = [line.lstrip("> \t") for line in lines]
        lines = [line for line in lines if line]
        return f"\n{before}".join(["$$", *lines, "$$"])

    def without_size(self, parts: list[str]) -> str:
        parts = [part.strip() for part in parts]
        return " ".join(part for part in parts if part and not re.fullmatch(r"\d+(x\d+)?", part))

    def local_picture(self, target: str) -> str:
        file = self.vault.find(target)
        if file is None:
            raise BlogError(f'The picture "{target}" was not found in {self.vault.root}.')
        return self.picture(file)

    def wiki(self, match: re.Match) -> str:
        target, _, heading = match["target"].partition("#")
        target = target.strip()
        label = (match["label"] or "").strip()
        if match["embed"]:
            if Path(target).suffix.lower() in SUFFIXES:
                alt = self.without_size(label.split("|"))
                return f"![{escape(alt)}]({self.local_picture(target)})"
            raise BlogError(
                f'"{match[0]}" cannot be embedded. Only PNG, JPEG, GIF and WebP pictures can.'
            )
        shown = escape(label or " > ".join(p for p in (target, *heading.split("#")) if p))
        fragment = ""
        if heading and not heading.startswith("^"):
            fragment = "#" + anchor(heading.rpartition("#")[2])
        if not target:
            return f"[{shown}]({fragment})" if fragment else shown
        address = self.address(target)
        return f"[{shown}]({address}{fragment})" if address else shown

    def address(self, target: str) -> str | None:
        file = self.vault.find(target)
        address = self.article(file) if file and file.suffix == ".md" else None
        if not address:
            self.warn(f'"{target}" is not online yet, so the link to it became plain text.')
        return address

    def fix_lines(self, text: str) -> str:
        lines = text.split("\n")
        out: list[str] = []
        in_formula = False
        for number, line in enumerate(lines):
            if line.lstrip(" \t>") == "$$":
                in_formula = not in_formula
                out.append(line)
                continue
            if in_formula:
                out.append(line)
                continue
            if re.fullmatch(r"\s*(?:#[^\W\d][\w/-]*\s*)+", line):
                continue  # a line with nothing but tags
            line = re.sub(r"(?:^|(?<=\s))\^[a-zA-Z0-9-]+\s*$", "", line)  # block id
            callout = re.match(r"^([ \t>]*>[ \t]*)\[!([\w-]+)[^\]]*\][+-]?[ \t]*(.*)$", line)
            if callout:
                quote, name, title = callout.groups()
                out += [f"{quote}**{title.strip() or name.capitalize()}**", quote.rstrip()]
                continue
            following = lines[number + 1] if number + 1 < len(lines) else ""
            if (
                not self.vault.strict_line_breaks
                and line.strip(" \t>")
                and following.strip(" \t>")
                and not line.lstrip().startswith(("|", "#"))
                and not re.match(r"[ \t>]*(?:[-*+]|1[.)])[ \t]", following)
                and "\x00" not in line + following
            ):
                # Obsidian shows a single line break, plain Markdown would join the lines.
                line = line.rstrip() + "  "
            out.append(line)
        return "\n".join(out)
