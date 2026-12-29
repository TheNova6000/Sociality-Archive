import { useState } from "react";
import { Link, useNavigate } from "react-router";
import DaySection from "../components/DaySection.jsx";
import { indianDay, longDay, shiftDay, todayInIndia } from "../days.js";
import { CountUp, Reveal } from "../motion.jsx";
import { useData } from "../useData.js";

// India includes the news of its states. "States" opens one collection for each state.
const AREAS = [["", "All"], ["national", "India"], ["state", "States"], ["international", "World"]];

// Today first, then yesterday, then earlier days, one under the other.
// The big "most covered" lead goes to the newest day that has stories, so an empty today never leads.
export default function Home() {
  const today = todayInIndia();
  const [earlier, setEarlier] = useState(1);
  const stats = useData("/articles/stats");
  const latest = useData("/events/latest");
  const labels = useData("/events/filters");
  const [area, setArea] = useState("");
  const [state, setState] = useState("");
  const [topic, setTopic] = useState("");
  const chooseArea = (a) => { setArea(a); setState(""); };
  const filter = new URLSearchParams({ ...(area && { area }), ...(state && { state }), ...(topic && { topic }) }).toString();
  const leadDay = latest.data ? indianDay(latest.data.last) : null;
  const ticker = useData(leadDay ? `/events?day=${leadDay}&kind=stories` : null);
  const days = [today, shiftDay(today, -1), ...Array.from({ length: earlier }, (_, i) => shiftDay(today, -2 - i))];
  const name = (d, i) => (i === 0 ? "Today" : i === 1 ? "Yesterday" : longDay(d).split(",")[0]);
  const go = useNavigate();
  const [query, setQuery] = useState("");
  const search = (event) => { event.preventDefault(); if (query.trim()) go(`/search?q=${encodeURIComponent(query.trim())}`); };

  return (
    <>
      <section className="hero center">
        <Reveal as="h1">Stay informed with <em>Sociality</em></Reveal>
        <p className="lede">Your daily digest of what matters. Explore the full history of events, arranged by story.</p>
        <form className="bigsearch" role="search" onSubmit={search}>
          <input type="search" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search headlines..." aria-label="Search headlines" />
          <button type="submit">Search</button>
        </form>
        <p className="mono counts">
          <CountUp value={stats.data?.events || 0} /> stories from {stats.data?.articles?.toLocaleString("en-IN") ?? "…"} articles
          {leadDay ? ` · last update ${longDay(leadDay).split(", ").slice(1).join(" ")}` : ""}
        </p>
      </section>

      {ticker.data?.events?.length > 0 && (
        <div className="ticker" aria-label="Most covered stories">
          <div className="ticker-track">
            {[0, 1].map((copy) => (
              <span key={copy} aria-hidden={copy === 1}>
                {ticker.data.events.map((e) => (
                  <Link key={`${copy}${e._id}`} to={`/events/${e._id}`} tabIndex={copy ? -1 : 0}>
                    <b className="mono">{e.size}</b> {e.title}
                  </Link>
                ))}
              </span>
            ))}
          </div>
        </div>
      )}

      {labels.data && (
        <nav className="filters" aria-label="Choose which news to show">
          <div className="chips" role="group" aria-label="Area">
            <span className="mono">Area</span>
            {AREAS.map(([a, label]) => (
              <button key={a || "all"} className={`chip${area === a ? " on" : ""}`} aria-pressed={area === a} onClick={() => chooseArea(a)}>
                {label}
              </button>
            ))}
          </div>
          {area === "state" && (
            <div className="chips states" role="group" aria-label="State" data-lenis-prevent>
              <span className="mono">State</span>
              {["", ...labels.data.states].map((s) => (
                <button key={s || "all"} className={`chip${state === s ? " on" : ""}`} aria-pressed={state === s} onClick={() => setState(s)}>
                  {s || "All states"}
                </button>
              ))}
            </div>
          )}
          <div className="chips" role="group" aria-label="Topic">
            <span className="mono">Topic</span>
            {["", ...labels.data.topics].map((t) => (
              <button key={t || "all"} className={`chip${topic === t ? " on" : ""}`} aria-pressed={topic === t} onClick={() => setTopic(t)}>
                {t ? t[0].toUpperCase() + t.slice(1) : "All"}
              </button>
            ))}
          </div>
          <p className="side-note">Topics and areas are guessed from each article's link and words, so some will be wrong.</p>
        </nav>
      )}

      {days.map((d, i) => (
        <DaySection key={d} day={d} label={name(d, i)} open={d === leadDay ? 8 : 5} lead={d === leadDay && !filter} filter={filter} />
      ))}
      <button className="more wide" onClick={() => setEarlier(earlier + 3)}>Show earlier days</button>
    </>
  );
}
