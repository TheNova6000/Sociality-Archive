import { useState } from "react";
import { Link } from "react-router";
import { useAuth } from "../auth.jsx";
import DaySection from "../components/DaySection.jsx";
import { areaName, titled } from "../components/TagPicker.jsx";
import { indianDay, longDay, shiftDay, todayInIndia } from "../days.js";
import { useData } from "../useData.js";

// The home page with the user's own tags: one tag at a time, never mixed, with today first, then yesterday, then earlier days.
export default function Feed() {
  const { user } = useAuth();
  const tags = [
    ...(user.topics || []).map((t) => ({ label: titled(t), filter: `topic=${t}` })),
    ...(user.areas || []).map((a) => ({ label: areaName(a), filter: `area=${a}` })),
  ];
  const [chosen, setChosen] = useState("");
  const [earlier, setEarlier] = useState(1);
  const latest = useData("/events/latest");
  const tag = tags.find((t) => t.filter === chosen) || tags[0];

  const today = todayInIndia();
  const leadDay = latest.data ? indianDay(latest.data.last) : null;
  const days = [today, shiftDay(today, -1), ...Array.from({ length: earlier }, (_, i) => shiftDay(today, -2 - i))];
  const name = (d, i) => (i === 0 ? "Today" : i === 1 ? "Yesterday" : longDay(d).split(",")[0]);

  return (
    <>
      <div className="page-head"><h1>Your Feed</h1><Link to="/account">Change tags</Link></div>
      {!tag && <p className="state">You have no tags yet. <Link to="/account">Choose your tags</Link></p>}
      {tag && (
        <>
          <nav className="filters" aria-label="Your tags">
            <div className="chips">
              {tags.map((t) => (
                <button key={t.filter} className={`chip${t === tag ? " on" : ""}`} aria-pressed={t === tag} onClick={() => setChosen(t.filter)}>{t.label}</button>
              ))}
            </div>
          </nav>
          {days.map((d, i) => (
            <DaySection key={d} day={d} label={name(d, i)} open={d === leadDay ? 8 : 5} lead={d === leadDay} filter={tag.filter} />
          ))}
          <button className="more wide" onClick={() => setEarlier(earlier + 3)}>Show earlier days</button>
        </>
      )}
    </>
  );
}
