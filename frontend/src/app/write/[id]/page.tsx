import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Editor } from "@/components/editor";
import { loadEditor } from "@/lib/api";

export const metadata: Metadata = { title: "Write", robots: { index: false } };

export default async function EditArticlePage({ params }: PageProps<"/write/[id]">) {
  const id = Number((await params).id);
  if (!Number.isSafeInteger(id) || id < 1) notFound();
  const data = await loadEditor(id);
  if (!data) notFound();
  return <Editor key={id} {...data} />;
}
