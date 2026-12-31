import "server-only";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { cache } from "react";
import { SESSION_COOKIE } from "./site";
import type { Article, ArticleInput, ArticleList, ArticleSummary, PublicArticle } from "./types";

const BACKEND_URL = process.env.BACKEND_URL ?? "http://localhost:8000";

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
}

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (options.body !== undefined) headers["Content-Type"] = "application/json";
  if (options.token) headers.Authorization = `Bearer ${options.token}`;

  const response = await fetch(`${BACKEND_URL}/api${path}`, {
    method: options.method ?? "GET",
    headers,
    body: options.body === undefined ? undefined : JSON.stringify(options.body),
    cache: "no-store",
    signal: AbortSignal.timeout(10_000),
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

// Public articles

export function listArticles(params: {
  topic?: string;
  q?: string;
  limit?: number;
  offset?: number;
}) {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== "") query.set(key, String(value));
  }
  return request<ArticleList>(`/articles?${query}`);
}

export const getArticle = cache(async (slug: string) => {
  try {
    return await request<PublicArticle>(`/articles/${encodeURIComponent(slug)}`);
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
    signal: AbortSignal.timeout(10_000),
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
export const isLoggedIn = cache(async () => {
  const token = await getSessionToken();
  if (!token) return false;
  try {
    await request("/auth/me", { token });
    return true;
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) return false;
    throw error;
  }
});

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
