"use client";

import Form from "next/form";
import { useRouter } from "next/navigation";
import { useEffect, useRef } from "react";

/** Searches while typing. Without JavaScript it is a normal form. */
export function SearchBox({ topic, query }: { topic?: string; query: string }) {
  const router = useRouter();
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);

  useEffect(() => () => clearTimeout(timer.current), []);

  function search(value: string) {
    clearTimeout(timer.current);
    timer.current = setTimeout(() => {
      const params = new URLSearchParams();
      if (topic) params.set("topic", topic);
      if (value.trim()) params.set("q", value.trim());
      router.replace(params.size ? `/articles?${params}` : "/articles", { scroll: false });
    }, 250);
  }

  return (
    <Form action="/articles" role="search" className="search" onSubmit={() => clearTimeout(timer.current)}>
      {topic && <input type="hidden" name="topic" value={topic} />}
      <label htmlFor="q">Search</label>
      <input
        id="q"
        name="q"
        type="search"
        className="input"
        defaultValue={query}
        maxLength={100}
        onChange={(event) => search(event.target.value)}
      />
    </Form>
  );
}
