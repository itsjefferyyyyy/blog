import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Editor } from "@/components/editor";
import { loadEditor } from "@/lib/api";

export const metadata: Metadata = { title: "Write", robots: { index: false } };

export default async function NewArticlePage() {
  const data = await loadEditor();
  if (!data) notFound();
  return <Editor {...data} />;
}
