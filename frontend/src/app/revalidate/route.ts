import { revalidateTag } from "next/cache";
import { ARTICLES_TAG, isValidToken } from "@/lib/api";

/** For tools that change articles directly in the backend, such as the command line. */
export async function POST(request: Request) {
  const token = request.headers.get("authorization")?.match(/^Bearer (\S+)$/i)?.[1];
  try {
    if (!(await isValidToken(token))) {
      return Response.json({ detail: "Not logged in" }, { status: 401 });
    }
  } catch (error) {
    console.error(error);
    return Response.json({ detail: "The backend did not answer" }, { status: 502 });
  }
  revalidateTag(ARTICLES_TAG, { expire: 0 });
  return new Response(null, { status: 204 });
}
