"use client";

/* The links here are plain <a> on purpose: a full page load starts the editor
   fresh and lets the browser warn about unsaved text. */
/* eslint-disable @next/next/no-html-link-for-pages */

import { useDeferredValue, useEffect, useRef, useState, useTransition } from "react";
import { deleteArticleAction, logoutAction, saveArticleAction } from "@/lib/actions";
import { SITE_NAME } from "@/lib/site";
import { COVERS, TOPICS } from "@/lib/topics";
import type { Article, ArticleInput, ArticleStatus, ArticleSummary } from "@/lib/types";
import { Markdown } from "./markdown";

const EMPTY: ArticleInput = {
  title: "",
  summary: "",
  topic: TOPICS[0].slug,
  cover_image: "",
  cover_alt: "",
  body: "",
  status: "draft",
};

function toInput(article: Article): ArticleInput {
  const { title, summary, topic, cover_image, cover_alt, body, status } = article;
  return { title, summary, topic, cover_image, cover_alt, body, status };
}

interface EditorProps {
  articles: ArticleSummary[];
  article: Article | null;
}

export function Editor({ articles: initialArticles, article }: EditorProps) {
  const [articles, setArticles] = useState(initialArticles);
  const [current, setCurrent] = useState<{ id: number; slug: string } | null>(article);
  const [form, setForm] = useState<ArticleInput>(article ? toInput(article) : EMPTY);
  const [saved, setSaved] = useState(form);
  const [message, setMessage] = useState<{ text: string; error?: boolean; loggedOut?: boolean }>();
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [pending, startTransition] = useTransition();
  const leaving = useRef(false);
  const previewTitle = useDeferredValue(form.title);
  const previewBody = useDeferredValue(form.body);

  const dirty = JSON.stringify(form) !== JSON.stringify(saved);
  const published = saved.status === "published";

  useEffect(() => {
    if (!dirty) return;
    const warn = (event: BeforeUnloadEvent) => {
      if (!leaving.current) event.preventDefault();
    };
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [dirty]);

  function update(change: Partial<ArticleInput>) {
    setForm((value) => ({ ...value, ...change }));
    setMessage(undefined);
  }

  function save(status: ArticleStatus) {
    if (!form.title.trim()) {
      setMessage({ text: "Give the article a title first.", error: true });
      return;
    }
    if (status === "published" && !form.body.trim()) {
      setMessage({ text: "Write some text before you publish.", error: true });
      return;
    }
    const input = { ...form, status };
    startTransition(async () => {
      const result = await saveArticleAction(current?.id ?? null, input).catch(() => ({
        ok: false as const,
        error: "Not saved, there is no connection. Your text is still here.",
        loggedOut: false,
      }));
      if (!result.ok) {
        setMessage({ text: result.error, error: true, loggedOut: result.loggedOut });
        return;
      }
      const { id, slug } = result.data;
      if (!current) window.history.replaceState(null, "", `/write/${id}`);
      setCurrent({ id, slug });
      setSaved(input);
      // Text typed while saving stays and counts as unsaved.
      setForm((value) => ({ ...value, status }));
      setArticles((list) => [result.data, ...list.filter((item) => item.id !== id)]);
      setMessage({ text: status === "published" ? "Published" : "Draft saved" });
    });
  }

  function remove(id: number) {
    startTransition(async () => {
      const result = await deleteArticleAction(id).catch(() => ({
        ok: false as const,
        error: "Not deleted, there is no connection.",
        loggedOut: false,
      }));
      if (!result.ok) {
        setMessage({ text: result.error, error: true, loggedOut: result.loggedOut });
        return;
      }
      leaving.current = true; // the text is meant to go, so no warning
      // eslint-disable-next-line @next/next/no-location-assign-relative-destination
      window.location.assign("/write");
    });
  }

  const status = dirty ? "Unsaved changes" : published ? "Published" : current ? "Draft" : "New draft";

  return (
    <div className="writer">
      <header className="writer-header">
        <a href="/" className="site-name">
          {SITE_NAME}
        </a>
        <div className="writer-actions">
          <span role="status" className="writer-status">
            {pending ? "Saving…" : status}
          </span>
          {published && current && (
            <a href={`/articles/${current.slug}`} target="_blank" className="button">
              View article
            </a>
          )}
          <form action={logoutAction} onSubmit={(event) => {
            if (dirty && !window.confirm("Log out and lose your unsaved changes?")) event.preventDefault();
          }}>
            <button type="submit" className="button">
              Log out
            </button>
          </form>
          {published ? (
            <>
              <button type="button" className="button" disabled={pending} onClick={() => save("draft")}>
                Unpublish
              </button>
              <button
                type="button"
                className="button button-primary"
                disabled={pending || !dirty}
                onClick={() => save("published")}
              >
                Save changes
              </button>
            </>
          ) : (
            <>
              <button
                type="button"
                className="button"
                disabled={pending || !dirty}
                onClick={() => save("draft")}
              >
                Save draft
              </button>
              <button
                type="button"
                className="button button-primary"
                disabled={pending}
                onClick={() => save("published")}
              >
                Publish
              </button>
            </>
          )}
        </div>
      </header>

      <div role="alert">
        {message?.error && (
          <p className="writer-error">
            {message.text}{" "}
            {message.loggedOut && (
              <>
                <a href="/login" target="_blank">
                  Log in again in a new tab
                </a>
                , then come back and save. Your text is still here.
              </>
            )}
          </p>
        )}
      </div>

      <main className="writer-main">
        <section className="writer-list">
          <h2>Your articles</h2>
          <a href="/write" className="button">
            New article
          </a>
          {articles.length === 0 && <p>Nothing here yet.</p>}
          <ul>
            {articles.map((item) => (
              <li key={item.id}>
                <a href={`/write/${item.id}`} aria-current={item.id === current?.id ? "page" : undefined}>
                  <span className="writer-list-title">{item.title}</span>
                  <span className="writer-list-status">
                    {item.status === "published" ? "Published" : "Draft"}
                    {item.id === current?.id && ", open now"}
                  </span>
                </a>
              </li>
            ))}
          </ul>
        </section>

        <section className="writer-form">
          <h1>Write</h1>
          <div className="field">
            <label htmlFor="title">Title</label>
            <input
              id="title"
              className="input"
              value={form.title}
              maxLength={200}
              onChange={(event) => update({ title: event.target.value })}
            />
          </div>
          <div className="field">
            <label htmlFor="summary">Summary</label>
            <textarea
              id="summary"
              className="input"
              rows={3}
              value={form.summary}
              maxLength={400}
              aria-describedby="summary-help"
              onChange={(event) => update({ summary: event.target.value })}
            />
            <p id="summary-help" className="field-help">
              One or two sentences, shown on the home page and in search engines.
            </p>
          </div>
          <div className="field-row">
            <div className="field">
              <label htmlFor="topic">Topic</label>
              <select
                id="topic"
                className="input"
                value={form.topic}
                onChange={(event) => update({ topic: event.target.value })}
              >
                {TOPICS.map((topic) => (
                  <option key={topic.slug} value={topic.slug}>
                    {topic.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="field">
              <label htmlFor="cover">Picture</label>
              <select
                id="cover"
                className="input"
                value={form.cover_image}
                onChange={(event) => update({ cover_image: event.target.value, cover_alt: "" })}
              >
                <option value="">Same as topic</option>
                {COVERS.map((cover) => (
                  <option key={cover.path} value={cover.path}>
                    {cover.name}
                  </option>
                ))}
                {form.cover_image && !COVERS.some((cover) => cover.path === form.cover_image) && (
                  <option value={form.cover_image}>{form.cover_image}</option>
                )}
              </select>
            </div>
          </div>
          <div className="field">
            <label htmlFor="body">Text (Markdown)</label>
            <textarea
              id="body"
              className="input writer-body"
              value={form.body}
              aria-describedby="body-help"
              onChange={(event) => update({ body: event.target.value })}
            />
            <p id="body-help" className="field-help">
              ## for a heading, $E = mc^2$ for a formula, ``` before and after code.
            </p>
          </div>
          {current && (
            <div className="writer-delete">
              {confirmDelete ? (
                <>
                  <span>Delete this article for good?</span>
                  <button
                    type="button"
                    className="button button-danger"
                    disabled={pending}
                    onClick={() => remove(current.id)}
                  >
                    Delete for good
                  </button>
                  <button type="button" className="button" onClick={() => setConfirmDelete(false)}>
                    Keep it
                  </button>
                </>
              ) : (
                <button type="button" className="button" onClick={() => setConfirmDelete(true)}>
                  Delete article
                </button>
              )}
            </div>
          )}
        </section>

        <section className="writer-preview">
          <h2>Preview</h2>
          <div className="writer-paper">
            <p className="writer-paper-title">{previewTitle || "Untitled"}</p>
            <Markdown>{previewBody}</Markdown>
          </div>
        </section>
      </main>
    </div>
  );
}
