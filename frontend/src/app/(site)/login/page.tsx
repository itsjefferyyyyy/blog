import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { Cover } from "@/components/cover";
import { LoginForm } from "@/components/login-form";
import { isLoggedIn } from "@/lib/api";

export const metadata: Metadata = { title: "Log in", robots: { index: false } };

export default async function LoginPage() {
  if (await isLoggedIn()) redirect("/write");

  return (
    <main className="login">
      <div className="login-text">
        <h1>Log in to write</h1>
        <p>Only the author needs an account. Reading is open to everyone.</p>
        <LoginForm />
      </div>
      <div className="login-image">
        <Cover src="/covers/neuron.jpg" sizes="(max-width: 900px) 100vw, 50vw" />
      </div>
    </main>
  );
}
