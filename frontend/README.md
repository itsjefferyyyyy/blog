# Frontend

Next.js site for the blog Itsjefffff: home page, articles by topic with search, article pages, and the author's login and editor.

## Start

Start the backend first (see `../backend/README.md`), then:

```bash
cd frontend
npm install
npm run dev
```

The site is at http://localhost:3000, the login at http://localhost:3000/login.

## Settings

Copy `.env.example` to `.env.local` or set environment variables.

| Name | Meaning |
| --- | --- |
| `BACKEND_URL` | Where the Next.js server reaches the backend. Default: `http://localhost:8000` |
| `SITE_URL` | Public address of the site, for link previews and search engines. |

Only the Next.js server talks to the backend, never the browser. The login token is kept in an HttpOnly cookie. In production the cookie needs HTTPS (or `localhost`).

Public articles are kept for up to 24 hours, so a visit does not wake the database. Saving or deleting in the editor clears them. A tool that changes articles directly in the backend must do the same afterwards, with the token from the login:

```bash
curl -X POST https://<site>/revalidate -H "Authorization: Bearer <token>"
```

It answers 204, or 401 if the token is not valid.

## Writing articles

Articles are Markdown with tables, formulas (`$E = mc^2$` in a line, `$$` on its own lines for a block) and code blocks with a language. An empty code block with the language `double-slit` shows the interactive double slit figure. More figures can be added in `src/components/markdown.tsx`.

The author's own pictures are stored in the backend and shown under `/images/<name>`. The six pictures to pick from in the editor are in `public/covers` and listed in `src/lib/topics.ts`.

## Checks

```bash
npm run lint
npm run build
```
