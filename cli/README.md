# CLI

The command `blog` publishes Markdown notes from Obsidian. It never changes your notes.

## Install

Needs [uv](https://docs.astral.sh/uv/). In this folder:

```bash
uv tool install .              # later, to update: uv tool install --reinstall .
blog login                     # blog on this computer
blog login --server https://YOUR-BACKEND.vercel.app --site https://YOUR-WEBSITE.vercel.app
```

The login lasts 14 days. It is kept in `~/.config/itsjefffff/config.json`, your password is not.

## Use

```bash
blog publish "Black holes.md"            # publish, or update the article
blog publish --dry-run "Black holes.md"  # only show the result
blog publish --draft "Black holes.md"    # save as a draft
blog unpublish "Black holes.md"          # take offline, keep as a draft
blog list
```

Several files at once work too. If one has a mistake, none is sent.

## Properties

```yaml
---
topic: physics
summary: One or two sentences for the home page.
cover_image: "[[Black hole.png]]"
cover_alt: A dark disc in front of stars
---
```

| Name | Meaning |
| --- | --- |
| `topic` | Required: `programming`, `it`, `ai`, `neurotechnology` or `physics`. A tag with that name also works. |
| `title` | Default: a `# Title` in the first line, otherwise the file name. |
| `summary` | Or `description`. |
| `cover_image` | Or `cover`. A picture in the vault, an https address or `/covers/…`. |
| `cover_alt` | Describes the picture for people who cannot see it. |
| `slug` | End of the article address. Default: the file name. |

Properties you leave out keep the value they have on the blog.

**Renaming a note** changes its address, so the next `publish` would create a second article. To rename a published note, first set `slug` to the old address.

If an article was changed in the browser since your last `publish`, the command asks before it replaces it.

## What happens to Obsidian syntax

| In Obsidian | On the blog |
| --- | --- |
| `![[picture.png]]`, `![](picture.png)` | Uploaded. Shrunk to 2000 pixels, without metadata such as the place it was taken. |
| `[[Note]]`, `[text](Note.md)` | A link if that note is published, otherwise plain text. |
| `%%comment%%` | Removed |
| `==highlight==` | Bold |
| `> [!note] Title` | A quote with a bold title |
| `$$formula$$` | A formula on its own line |
| Lines with only `#tags` | Removed |
| Embedded notes, PDF, audio, SVG | Not possible, the command stops and names them. |
| Mermaid, Dataview | Shown as code, with a warning |

## Checks

```bash
uv run ruff check . && uv run ruff format --check .
uv run pytest
```
