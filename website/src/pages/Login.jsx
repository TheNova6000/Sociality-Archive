import { useState } from "react";
import { Link, Navigate, useNavigate, useSearchParams } from "react-router";
import { useAuth } from "../auth.jsx";
import TagPicker from "../components/TagPicker.jsx";

// Only go back to pages on this site after logging in.
const safeNext = (next) => (next && next.startsWith("/") && !next.startsWith("//") ? next : "/");

function useForm(submit) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function onSubmit(event) {
    event.preventDefault();
    setError(""); setBusy(true);
    try { await submit(Object.fromEntries(new FormData(event.target))); } catch (e) { setError(e.message); } finally { setBusy(false); }
  }
  return { error, busy, onSubmit };
}

export function Login() {
  const { user, login } = useAuth();
  const [params] = useSearchParams();
  const go = useNavigate();
  const next = safeNext(params.get("next"));
  const form = useForm(async ({ email, password }) => { await login(email, password); go(next, { replace: true }); });
  if (user) return <Navigate to={next} replace />;
  return (
    <form className="panel" onSubmit={form.onSubmit}>
      <h1>Log in</h1>
      <label>Email<input name="email" type="email" autoComplete="email" required /></label>
      <label>Password<input name="password" type="password" autoComplete="current-password" minLength={8} maxLength={128} required /></label>
      {form.error && <p className="state error" role="alert">{form.error}</p>}
      <button className="button" disabled={form.busy}>{form.busy ? "Checking…" : "Log in"}</button>
      <p>New here? <Link to={`/register${next !== "/" ? `?next=${encodeURIComponent(next)}` : ""}`}>Create an account</Link></p>
    </form>
  );
}

export function Register() {
  const { user, register } = useAuth();
  const [params] = useSearchParams();
  const go = useNavigate();
  const [tags, setTags] = useState({ topics: [], areas: [] });
  const next = safeNext(params.get("next") || "/feed"); // a new account starts with its own feed
  const form = useForm(async ({ name, email, password, again }) => {
    if (password !== again) throw new Error("the two passwords are different");
    if (!tags.topics.length || !tags.areas.length) throw new Error("choose at least one topic and one area");
    await register({ name, email, password, ...tags });
    go(next, { replace: true });
  });
  if (user) return <Navigate to={next} replace />;
  return (
    <form className="panel" onSubmit={form.onSubmit}>
      <h1>Create an account</h1>
      <label>Name<input name="name" autoComplete="name" minLength={3} maxLength={60} required /></label>
      <label>Email<input name="email" type="email" autoComplete="email" required /></label>
      <label>Password <small>(8 to 128 characters; a short sentence is easy to remember)</small>
        <input name="password" type="password" autoComplete="new-password" minLength={8} maxLength={128} required /></label>
      <label>Password again<input name="again" type="password" autoComplete="new-password" minLength={8} maxLength={128} required /></label>
      <TagPicker {...tags} onChange={setTags} />
      {form.error && <p className="state error" role="alert">{form.error}</p>}
      <button className="button" disabled={form.busy}>{form.busy ? "Creating…" : "Create account"}</button>
      <p>Already have one? <Link to="/login">Log in</Link></p>
    </form>
  );
}
