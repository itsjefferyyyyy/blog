"use server";

import { revalidateTag } from "next/cache";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import * as api from "./api";
import { SESSION_COOKIE } from "./site";
import type { Article, ArticleInput } from "./types";

export type ActionResult<T> = { ok: true; data: T } | { ok: false; error: string; loggedOut?: boolean };

export interface LoginState {
  error?: string;
  email?: string;
}

export async function loginAction(_: LoginState, form: FormData): Promise<LoginState> {
  const email = String(form.get("email") ?? "").trim();
  const password = String(form.get("password") ?? "");
  if (!email || !password) return { email, error: "Enter your email and password." };

  try {
    const session = await api.login(email, password);
    (await cookies()).set(SESSION_COOKIE, session.access_token, {
      httpOnly: true,
      sameSite: "lax",
      secure: process.env.NODE_ENV === "production",
      path: "/",
      maxAge: session.expires_in,
    });
  } catch (error) {
    if (error instanceof api.ApiError) {
      if (error.status === 401 || error.status === 422) {
        return { email, error: "Email or password is wrong." };
      }
      if (error.status === 429) {
        return { email, error: "Too many attempts. Wait a few minutes and try again." };
      }
    }
    console.error(error);
    return { email, error: "The login is not working right now. Try again later." };
  }
  redirect("/write");
}

export async function logoutAction() {
  const token = await api.getSessionToken();
  // The visitor is logged out here even if the backend cannot be reached.
  if (token) await api.logout(token).catch(console.error);
  (await cookies()).delete(SESSION_COOKIE);
  redirect("/");
}

export async function saveArticleAction(
  id: number | null,
  input: ArticleInput,
): Promise<ActionResult<Article>> {
  try {
    return { ok: true, data: await api.saveArticle(id, input) };
  } catch (error) {
    return failure(error);
  } finally {
    clearKeptArticles();
  }
}

export async function deleteArticleAction(id: number): Promise<ActionResult<null>> {
  try {
    await api.deleteArticle(id);
    return { ok: true, data: null };
  } catch (error) {
    return failure(error);
  } finally {
    clearKeptArticles();
  }
}

/**
 * Also runs after a failed save, because the backend may have saved before the
 * connection broke. "expire: 1" means readers see the change after a second. With
 * 0 (or updateTag) Next.js would reload the editor and drop text typed meanwhile.
 */
function clearKeptArticles() {
  revalidateTag(api.ARTICLES_TAG, { expire: 1 });
}

function failure(error: unknown): { ok: false; error: string; loggedOut?: boolean } {
  if (error instanceof api.ApiError) {
    if (error.status === 401) {
      return { ok: false, loggedOut: true, error: "Your login has expired." };
    }
    if (error.status === 404) return { ok: false, error: "This article no longer exists." };
    if (error.status < 500) return { ok: false, error: `Not saved. ${error.detail}` };
  }
  console.error(error);
  return { ok: false, error: "Not saved, the server did not answer. Your text is still here." };
}
