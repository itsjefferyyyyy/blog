import Link from "next/link";

export default function NotFound() {
  return (
    <main className="container message">
      <h1 className="page-title">This page does not exist</h1>
      <p>The address may be wrong, or the article is no longer online.</p>
      <Link href="/" className="button">
        Go to the home page
      </Link>
    </main>
  );
}
