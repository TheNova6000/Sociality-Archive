import { Link, useSearchParams } from "react-router";
import { todayInIndia } from "../days.js";
import { useData } from "../useData.js";

const WEEK = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

function shiftMonth(month, by) {
  const [y, m] = month.split("-").map(Number);
  const d = new Date(Date.UTC(y, m - 1 + by, 1));
  return d.toISOString().slice(0, 7);
}

// A month. Each day shows how many articles were collected; click to read them.
export default function Calendar() {
  const [params, setParams] = useSearchParams();
  const today = todayInIndia();
  const month = /^\d{4}-(0[1-9]|1[0-2])$/.test(params.get("month") || "") ? params.get("month") : today.slice(0, 7);
  const { loading, error, data } = useData(`/articles/calendar/${month}`);
  const [y, m] = month.split("-").map(Number);
  const first = (new Date(Date.UTC(y, m - 1, 1)).getUTCDay() + 6) % 7; // Monday = 0
  const length = new Date(Date.UTC(y, m, 0)).getUTCDate();
  const title = new Date(Date.UTC(y, m - 1, 1)).toLocaleDateString("en-IN", { month: "long", year: "numeric", timeZone: "UTC" });
  const most = Math.max(1, ...Object.values(data?.days || {}));

  return (
    <>
      <div className="page-head">
        <h1>Archive calendar</h1>
        <div className="pager">
          <button onClick={() => setParams({ month: shiftMonth(month, -1) })}>← Earlier</button>
          <strong>{title}</strong>
          <button onClick={() => setParams({ month: shiftMonth(month, 1) })}>Later →</button>
        </div>
      </div>
      {loading && <p className="state">Counting the articles of this month…</p>}
      {error && <p className="state error">Couldn't load this month: {error}</p>}
      <div className="calendar" role="grid" aria-label={title}>
        {WEEK.map((w) => <div key={w} className="weekday" role="columnheader">{w}</div>)}
        {Array.from({ length: first }, (_, i) => <div key={`gap${i}`} />)}
        {Array.from({ length }, (_, i) => {
          const day = `${month}-${String(i + 1).padStart(2, "0")}`;
          const count = data?.days?.[day] || 0;
          return (
            <Link key={day} to={`/day/${day}`} role="gridcell" className={`date${day === today ? " today" : ""}${count ? " has" : ""}`}
                  style={count ? { "--fill": 0.15 + 0.6 * (count / most) } : undefined}
                  aria-label={`${day}: ${count} article${count === 1 ? "" : "s"}`}>
              <span>{i + 1}</span>
              <small>{count ? `${count} article${count === 1 ? "" : "s"}` : loading ? "…" : "–"}</small>
            </Link>
          );
        })}
      </div>
    </>
  );
}
