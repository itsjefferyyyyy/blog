import { fetchImage } from "@/lib/api";

const IMAGE_NAME = /^[0-9a-f]{64}\.(png|jpg|gif|webp)$/;
const PASSED_HEADERS = [
  "content-type",
  "content-length",
  "cache-control",
  "etag",
  "x-content-type-options",
];

/** Hands pictures from the backend to the browser, which never talks to it directly. */
export async function GET(_: Request, { params }: RouteContext<"/images/[name]">) {
  const { name } = await params;
  if (!IMAGE_NAME.test(name)) return new Response("Not found", { status: 404 });

  let image: Response;
  try {
    image = await fetchImage(name);
  } catch (error) {
    console.error(error);
    return new Response("The picture could not be loaded", { status: 502 });
  }

  const headers = new Headers();
  for (const header of PASSED_HEADERS) {
    const value = image.headers.get(header);
    if (value) headers.set(header, value);
  }
  // The name is the hash of the content, so a CDN can keep the picture for good.
  if (image.ok) headers.set("CDN-Cache-Control", "public, max-age=31536000, immutable");
  return new Response(image.body, { status: image.status, headers });
}
