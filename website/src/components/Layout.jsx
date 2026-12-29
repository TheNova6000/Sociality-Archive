import { useEffect, useRef, useState } from "react";
import { Link, NavLink, Outlet, useLocation, useNavigate } from "react-router";
import { useAuth } from "../auth.jsx";
import { scrollToTop, startSmoothScroll } from "../motion.jsx";
import { currentTheme, setTheme } from "../theme.js";
import ErrorBoundary from "./ErrorBoundary.jsx";

// One row on every screen size: name, the two sections, then search, theme and account as small buttons.
export default function Layout() {
  const { user } = useAuth();
  const here = useLocation();
  const go = useNavigate();
  const [query, setQuery] = useState("");
  const [searching, setSearching] = useState(false);
  const [theme, setThemeState] = useState(currentTheme());
  const box = useRef(null);

  useEffect(() => { startSmoothScroll(); }, []);
  useEffect(() => { scrollToTop(); setSearching(false); }, [here.pathname]);
  useEffect(() => { if (searching) box.current?.focus(); }, [searching]);

  function search(event) {
    event.preventDefault();
    if (query.trim()) go(`/search?q=${encodeURIComponent(query.trim())}`);
  }
  function flip() {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    setThemeState(next);
  }

  return (
    <>
      <a className="skip" href="#main">Skip to the news</a>
      <header className="bar">
        <div className="wrap bar-inner">
          <Link to="/" className="brand" aria-label="Sociality, home">
            {/* The Sociality logo, used exactly as given (black S on white), with the blue bracket of the earlier page. */}
            <span className="logo-mark"><img className="logo" src="/logo.jpg" alt="" width="34" height="34" /></span>
            <span>Sociality</span>
          </Link>
          <nav className="sections" aria-label="Main">
            <NavLink to="/" end>
              <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.6"><rect x="3" y="4" width="18" height="16" rx="1.5" /><path d="M7 8h10M7 12h4M7 16h4M14 12h3v4h-3z" /></svg>
              <span>News Feed</span>
            </NavLink>
            {user && (
              <NavLink to="/feed">
                <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.6"><path d="M6 4h12v16l-6-4-6 4z" /></svg>
                <span>Your Feed</span>
              </NavLink>
            )}
            <NavLink to="/calendar">
              <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.6"><rect x="3" y="5" width="18" height="16" rx="2" /><path d="M3 10h18M8 3v4M16 3v4" /></svg>
              <span>Archive Calendar</span>
            </NavLink>
          </nav>
          <div className="tools">
            <button className="icon" aria-label="Search" aria-expanded={searching} onClick={() => setSearching(!searching)}>
              <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" strokeWidth="2" /><path d="M20 20l-4-4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" /></svg>
            </button>
            <button className="icon" aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`} onClick={flip}>
              {theme === "dark"
                ? <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="12" r="4.5" fill="currentColor" /><g stroke="currentColor" strokeWidth="2" strokeLinecap="round"><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" /></g></svg>
                : <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" fill="currentColor" /></svg>}
            </button>
            {user
              ? <NavLink to="/account" className="account" title="Your account">{user.name.slice(0, 1).toUpperCase()}</NavLink>
              : <NavLink to="/login" className="login">Log in</NavLink>}
          </div>
        </div>
        {searching && (
          <form className="wrap searchrow" role="search" onSubmit={search}>
            <input ref={box} type="search" value={query} onChange={(e) => setQuery(e.target.value)}
                   placeholder="Search every headline in the archive" aria-label="Search headlines" />
          </form>
        )}
      </header>
      <main id="main" className="wrap">
        <ErrorBoundary key={here.pathname}><Outlet /></ErrorBoundary>
      </main>
      <footer className="wrap foot">
        <span className="mono">SOCIALITY ARCHIVE</span> · news arranged by story · times are Indian time · every headline links to its original
      </footer>
    </>
  );
}
