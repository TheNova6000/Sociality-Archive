import { useEffect, useRef, useState } from "react";
import { Link } from "react-router";
import { getNews } from "../cache.js";
import { longDay } from "../days.js";
import { remeasure } from "../motion.jsx";
import { paper, plural } from "../papers.js";
import StoryRow from "./StoryRow.jsx";

// Load one list of a day's events, a page at a time.
function usePaged(path) {
  const [state, setState] = useState({ items: [], total: null, page: 0, loading: false, error: null });
  const newest = useRef(0); // after a quick change of filter, a late answer to the old one is ignored
  async function load(page) {
    const mine = ++newest.current;
    setState((s) => ({ ...s, loading: true, error: null }));
    try {
      const data = await getNews(`${path}&page=${page}`);
      if (mine !== newest.current) return;
      setState((s) => ({ items: page === 1 ? data.events : [...s.items, ...data.events], total: data.total,
                          page, loading: false, error: null }));
    } catch (error) {
      if (mine !== newest.current) return;
      setState((s) => ({ ...s, loading: false, error: error.message }));
    }
  }
  return { ...state, first: () => load(1), more: () => load(state.page + 1) };
}

// One day: a sticky heading with the day's totals, its stories (most papers first) with "Show more",
// the single reports folded away, and beside it the stories only one paper covered.
// `filter` is "" or a query like "topic=sports&area=state&state=Kerala", chosen on the home page.
export default function DaySection({ day, label, open = 5, lead = false, onLoaded, filter = "" }) {
  const stories = usePaged(`/events?day=${day}&kind=stories${filter ? `&${filter}` : ""}`);
  const singles = usePaged(`/events?day=${day}&kind=singles${filter ? `&${filter}` : ""}`);
  const onePaper = usePaged(`/events?day=${day}&kind=onepaper${filter ? `&${filter}` : ""}`);
  const [showSingles, setShowSingles] = useState(false);
  const [shown, setShown] = useState(open);

  useEffect(() => {
    setShown(open);
    setShowSingles(false);
    stories.first(); singles.first(); onePaper.first();
  }, [day, filter]); // eslint-disable-line react-hooks/exhaustive-deps

  const ready = stories.total !== null && singles.total !== null;
  useEffect(() => { if (ready) { onLoaded?.(day, stories.total + singles.total); remeasure(); } }, [ready, stories.items.length, showSingles]); // eslint-disable-line react-hooks/exhaustive-deps

  const [weekday, ...date] = longDay(day).split(", ");
  if (ready && stories.total === 0 && singles.total === 0) {
    return (
      <section className="day empty" aria-label={`${label}: no stories yet`}>
        <p className="mono"><b>{label}</b> · {date.join(", ")} · {filter ? "no stories of this kind" : "no stories in the archive yet"}</p>
      </section>
    );
  }

  const visible = stories.items.slice(0, shown);
  async function showMore() {
    const next = shown + 10;
    if (next > stories.items.length && stories.items.length < stories.total) await stories.more();
    setShown(next);
  }

  return (
    <section className="day" aria-labelledby={`h-${day}`}>
      <header className="day-head">
        <h2 id={`h-${day}`}><Link to={`/day/${day}`}>{label}</Link> <em>{label === weekday ? date.join(", ") : `${weekday}, ${date.join(", ")}`}</em></h2>
        {ready && (
          <p className="mono day-sum">
            {plural(stories.total, "story")}
            {singles.total ? ` · ${singles.total} single reports` : ""}
          </p>
        )}
      </header>
      {(stories.error || singles.error) && <p className="state error">Couldn't load this day: {stories.error || singles.error}</p>}

      <div className="day-body">
        <div className="day-main">
          {visible.map((e, i) => <StoryRow key={e._id} event={e} lead={lead && i === 0} />)}
          {stories.loading && <p className="state">Loading…</p>}
          {!stories.loading && shown < (stories.total ?? 0) && (
            <button className="more" onClick={showMore}>Show more stories <span className="mono">{stories.total - visible.length} left</span></button>
          )}
          {singles.total > 0 && (
            <div className="singles">
              <button className="fold" aria-expanded={showSingles} onClick={() => setShowSingles(!showSingles)}>
                <span aria-hidden="true">{showSingles ? "−" : "+"}</span> {plural(singles.total, "single report")}
                <span className="mono"> only one article so far</span>
              </button>
              {showSingles && (
                <>
                  <ul className="single-list">
                    {singles.items.map((e) => <li key={e._id}><Link to={`/events/${e._id}`}>{e.title}</Link></li>)}
                  </ul>
                  {singles.items.length < singles.total && !singles.loading && (
                    <button className="more small" onClick={singles.more}>Show more <span className="mono">{singles.total - singles.items.length} left</span></button>
                  )}
                </>
              )}
            </div>
          )}
        </div>

        <aside className="day-side" aria-label="Stories only one paper covered">
          <p className="kicker mono">Only one paper</p>
          <p className="side-note">Several articles, but every one from the same paper. Nobody else has reported these yet.</p>
          {onePaper.total === 0 && <p className="state">None this day.</p>}
          <ol className="side-list">
            {onePaper.items.slice(0, 6).map((e) => {
              const [owner] = Object.keys(e.papers || {});
              return (
                <li key={e._id}>
                  <Link to={`/events/${e._id}`}>{e.title}</Link>
                  <span className="mono"><i style={{ background: paper(owner).color }} />{paper(owner).name} · {plural(e.size, "article")}</span>
                </li>
              );
            })}
          </ol>
        </aside>
      </div>
    </section>
  );
}
