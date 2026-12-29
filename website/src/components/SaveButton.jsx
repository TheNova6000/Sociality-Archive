import { useState } from "react";
import { api } from "../api.js";
import { useAuth } from "../auth.jsx";

// Save a story to the account, or take it out again. Only shown to a logged-in user.
export default function SaveButton({ id }) {
  const { user, setUser } = useAuth();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  if (!user) return null;
  const saved = (user.savedEvents || []).includes(id);
  async function click() {
    setBusy(true); setError("");
    try {
      const { savedEvents } = await api(`/users/saved/${id}`, { method: saved ? "DELETE" : "POST" });
      setUser((u) => u && { ...u, savedEvents });
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  }
  return (
    <>
      <button className={`chip save${saved ? " on" : ""}`} aria-pressed={saved} disabled={busy} onClick={click}>{saved ? "Saved" : "Save"}</button>
      {error && <span className="state error" role="alert"> {error}</span>}
    </>
  );
}
