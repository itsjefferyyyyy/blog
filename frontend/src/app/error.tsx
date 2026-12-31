"use client";

export default function ErrorPage({ retry }: { error: unknown; retry: () => void }) {
  return (
    <main className="container message">
      <h1 className="page-title">Something went wrong</h1>
      <p>The page could not be loaded. Please try again in a moment.</p>
      <button type="button" className="button" onClick={() => retry()}>
        Try again
      </button>
    </main>
  );
}
