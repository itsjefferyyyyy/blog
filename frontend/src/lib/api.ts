import "server-only";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { cache } from "react";
import { SESSION_COOKIE } from "./site";
import type { Article, ArticleInput, ArticleList, ArticleSummary, PublicArticle } from "./types";

const BACKEND_URL = process.env.BACKEND_URL ?? "http://localhost:8000";

/** Backend and database may have to start first. */
const TIMEOUT_MS = 25_000;

export const ARTICLES_TAG = "articles";

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly detail: string,
  ) {
    super(`API answered ${status}: ${detail}`);
  }
}

interface RequestOptions {
  method?: "GET" | "POST" | "PUT" | "DELETE";
  body?: unknown;
  token?: string;
  /** Keep the answer until ARTICLES_TAG is cleared. For public articles only. */
  keep?: boolean;
}

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (options.body !== undefined) headers["Content-Type"] = "application/json";
  if (options.token) headers.Authorization = `Bearer ${options.token}`;

  const response = await fetch(`${BACKEND_URL}/api${path}`, {
    method: options.method ?? "GET",
    headers,
    body: options.body === undefined ? undefined : JSON.stringify(options.body),
    ...(options.keep
      ? { next: { revalidate: 24 * 60 * 60, tags: [ARTICLES_TAG] } }
      : { cache: "no-store" as const }),
    signal: AbortSignal.timeout(TIMEOUT_MS),
  });

  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new ApiError(response.status, errorDetail(data) ?? response.statusText);
  }
  if (response.status === 204) return undefined as T;
  return response.json();
}

/** FastAPI sends a string, or a list of field errors when validation fails. */
function errorDetail(data: { detail?: unknown } | null): string | undefined {
  const detail = data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail
      .map((item) => `${item?.loc?.at(-1) ?? "field"}: ${item?.msg ?? "invalid"}`)
      .join(", ");
  }
}

// Public articles. These answers are kept so that a visit does not have to wake
// the database. Every change to an article must clear ARTICLES_TAG.

/** The backend sends at most this many articles at once. */
const BATCH = 100;

const loadAllArticles = cache(async (): Promise<ArticleSummary[]> => {
  const articles: ArticleSummary[] = [];
  for (;;) {
    const page = await request<ArticleList>(`/articles?limit=${BATCH}&offset=${articles.length}`, {
      keep: true,
    });
    articles.push(...page.items);
    if (page.items.length === 0 || articles.length >= page.total) return articles;
  }
});

/** Only a search asks the backend each time. Everything else comes from the kept list. */
export async function listArticles(params: {
  topic?: string;
  q?: string;
  limit: number;
  offset?: number;
}): Promise<ArticleList> {
  const { topic, q, limit, offset = 0 } = params;
  if (q) {
    const query = new URLSearchParams({ q, limit: String(limit), offset: String(offset) });
    if (topic) query.set("topic", topic);
    return request<ArticleList>(`/articles?${query}`);
  }
  const all = await loadAllArticles();
  const matching = topic ? all.filter((article) => article.topic === topic) : all;
  return { items: matching.slice(offset, offset + limit), total: matching.length };
}

export const getArticle = cache(async (slug: string) => {
  // Unknown addresses end here, without a request to the backend.
  const all = await loadAllArticles();
  if (!all.some((article) => article.slug === slug)) return null;
  try {
    return await request<PublicArticle>(`/articles/${encodeURIComponent(slug)}`, { keep: true });
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) return null;
    throw error;
  }
});

/** The raw answer, whatever its status. Pictures are already compressed. */
export function fetchImage(name: string) {
  return fetch(`${BACKEND_URL}/api/images/${name}`, {
    headers: { "Accept-Encoding": "identity" },
    cache: "no-store",
    signal: AbortSignal.timeout(TIMEOUT_MS),
  });
}

// Login

export function login(email: string, password: string) {
  return request<{ access_token: string; expires_in: number }>("/auth/login", {
    method: "POST",
    body: { email, password },
  });
}

export function logout(token: string) {
  return request<void>("/auth/logout", { method: "POST", token });
}

export async function getSessionToken() {
  return (await cookies()).get(SESSION_COOKIE)?.value;
}

/** True only if the backend accepts the token, not just because a cookie exists. */
export const isLoggedIn = cache(async () => isValidToken(await getSessionToken()));

export async function isValidToken(token: string | undefined) {
  if (!token) return false;
  try {
    await request("/auth/me", { token });
    return true;
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) return false;
    throw error;
  }
}

// Articles for the author, drafts included. The backend checks the token on
// each of these calls.

async function authorRequest<T>(path: string, options: RequestOptions = {}) {
  const token = await getSessionToken();
  if (!token) throw new ApiError(401, "Not logged in");
  return request<T>(path, { ...options, token });
}

export function saveArticle(id: number | null, input: ArticleInput) {
  return id === null
    ? authorRequest<Article>("/admin/articles", { method: "POST", body: input })
    : authorRequest<Article>(`/admin/articles/${id}`, { method: "PUT", body: input });
}

export function deleteArticle(id: number) {
  return authorRequest<void>(`/admin/articles/${id}`, { method: "DELETE" });
}

/** Loads the writing page, or sends the visitor to the login. */
export async function loadEditor(id?: number) {
  try {
    const [list, article] = await Promise.all([
      authorRequest<ArticleSummary[]>("/admin/articles"),
      id === undefined ? null : authorRequest<Article>(`/admin/articles/${id}`),
    ]);
    return { articles: list, article };
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) redirect("/login");
    if (error instanceof ApiError && error.status === 404) return null;
    throw error;
  }
}
