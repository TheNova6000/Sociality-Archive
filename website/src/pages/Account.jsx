import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router";
import { api } from "../api.js";
import { useAuth } from "../auth.jsx";
import SaveButton from "../components/SaveButton.jsx";
import TagPicker from "../components/TagPicker.jsx";

// The saved stories, newest first. A story taken out stays in view until the page is opened again, so a wrong click is easy to undo.
function Saved() {
  const [state, setState] = useState({ events: null, error: "" });
  useEffect(() => {
    api("/users/saved").then(({ events }) => setState({ events, error: "" })).catch((e) => setState({ events: null, error: e.message }));
  }, []);
  if (state.error) return <p className="state error">{state.error}</p>;
  if (!state.events) return <p className="state">Loading…</p>;
  if (!state.events.length) return <p className="state">Nothing saved yet. Open a story and press Save.</p>;
  return (
    <ul className="saved">
      {state.events.map((e) => <li key={e._id}><Link to={`/events/${e._id}`}>{e.title}</Link><SaveButton id={e._id} /></li>)}
    </ul>
  );
}

export default function Account() {
  const { user, setUser, logout } = useAuth();
  const go = useNavigate();
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [sure, setSure] = useState(false);
  const [tags, setTags] = useState({ topics: user.topics || [], areas: user.areas || [] });

  async function run(work, done) {
    setMessage(""); setError("");
    try { await work(); setMessage(done); } catch (e) { setError(e.message); }
  }

  const rename = (event) => {
    event.preventDefault();
    const name = new FormData(event.target).get("name");
    run(async () => setUser(await api("/users/profile", { method: "PUT", body: { name } })), "Name saved.");
  };
  const saveTags = () => run(async () => setUser(await api("/users/profile", { method: "PUT", body: tags })), "Tags saved.");
  const changePassword = (event) => {
    event.preventDefault();
    const form = event.target;
    const { current, next } = Object.fromEntries(new FormData(form));
    run(async () => { await api("/users/change-password", { method: "PUT", body: { currentPassword: current, newPassword: next } }); form.reset(); },
        "Password changed.");
  };
  const remove = () => run(async () => { await api("/users/profile", { method: "DELETE" }); logout(); go("/"); }, "");

  return (
    <div className="panel wide">
      <h1>Your account</h1>
      <dl className="facts">
        <dt>Email</dt><dd>{user.email}</dd>
        <dt>Joined</dt><dd>{new Date(user.createdAt).toLocaleDateString("en-IN", { day: "numeric", month: "long", year: "numeric" })}</dd>
      </dl>
      {message && <p className="state ok" role="status">{message}</p>}
      {error && <p className="state error" role="alert">{error}</p>}

      <h2>Saved stories</h2>
      <Saved />

      <h2>My tags</h2>
      <TagPicker {...tags} onChange={setTags} />
      <button className="button" onClick={saveTags}>Save tags</button>

      <form onSubmit={rename}>
        <h2>Name</h2>
        <label>Shown at the top of the site<input name="name" defaultValue={user.name} minLength={3} maxLength={60} required /></label>
        <button className="button">Save name</button>
      </form>

      <form onSubmit={changePassword}>
        <h2>Password</h2>
        <label>Current password<input name="current" type="password" autoComplete="current-password" required /></label>
        <label>New password<input name="next" type="password" autoComplete="new-password" minLength={8} maxLength={128} required /></label>
        <button className="button">Change password</button>
      </form>

      <h2>Leave</h2>
      <div className="row-buttons">
        <button className="button plain" onClick={() => { logout(); go("/"); }}>Log out</button>
        {!sure ? <button className="button danger" onClick={() => setSure(true)}>Delete account…</button>
               : <button className="button danger" onClick={remove}>Yes, delete my account for good</button>}
      </div>
    </div>
  );
}
