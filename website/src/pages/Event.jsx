import { useMemo, useState } from "react";
import { Link, useParams } from "react-router";
import ArticleRow from "../components/ArticleRow.jsx";
import SaveButton from "../components/SaveButton.jsx";
import PaperBar from "../components/PaperBar.jsx";
import Timeline from "../components/Timeline.jsx";
import { dateTimeOf, indianDay, shortDay, timeOf } from "../days.js";
import { CountUp, Reveal, useLineDraw } from "../motion.jsx";
import { paper, plural, wordsBeyond } from "../papers.js";
import { useData } from "../useData.js";

const hoursAfter = (first, published) => {
  const h = Math.round((Date.parse(published) - Date.parse(first)) / 3600000);
  return h <= 0 ? "first report" : h < 48 ? `${h} h after the first report` : `${Math.round(h / 24)} days after the first report`;
};

// "How it developed": one line per day, for small stories. Larger ones get the Timeline of new information.
function Developed({ articles }) {
  const { list, line } = useLineDraw();
  const days = useMemo(() => {
    const byDay = new Map();
    for (const a of [...articles].sort((x, y) => (x.published < y.published ? -1 : 1))) {
      const d = indianDay(a.published);
      if (!byDay.has(d)) byDay.set(d, []);
      byDay.get(d).push(a);
    }
    return [...byDay.entries()];
  }, [articles]);
  if (days.length < 2) return null;
  return (
    <section className="developed">
      <h2>How it <em>developed</em></h2>
      <ol className="tl" ref={list}>
        <span className="tl-line" ref={line} aria-hidden="true" />
        {days.map(([d, items]) => {
          const papers = [...new Set(items.map((a) => paper(a.owner).name))];
          return (
            <Reveal as="li" key={d}>
              <time className="mono" dateTime={d}>{shortDay(d)}</time>
              <a href={items[0]._id} target="_blank" rel="noopener noreferrer">{items[0].title}</a>
              <span className="mono">{timeOf(items[0].published)} · {plural(items.length, "article")} · {papers.join(", ")}</span>
            </Reveal>
          );
        })}
      </ol>
    </section>
  );
}

// "What ties it together": the words that hold the story, strongest first. The bar is their weight in bits (pipeline/process/why.py).
function WhyTogether({ why, size }) {
  if (!why || why.length === 0) return null;
  const most = Math.max(...why.map((w) => w.bits));
  return (
    <section className="why">
      <h2>What ties it <em>together</em></h2>
      <ul>
        {why.map((w) => (
          <li key={w.words}>
            <span className="why-words">{w.words}</span>
            <span className="why-bar" aria-hidden="true"><i style={{ width: `${Math.max(4, (100 * w.bits) / most)}%` }} /></span>
            <span className="mono">in {w.in} of {size}</span>
          </li>
        ))}
      </ul>
      <p className="fine">Rare words that many of these articles share. A longer bar ties more strongly.</p>
    </section>
  );
}

// One story, Ground News style: what it is, who covered it, how it developed, then every article.
export default function Event() {
  const { id } = useParams();
  const { loading, error, data: reply } = useData(`/events/${id}`);
  const data = useMemo(() => reply && { ...reply.event, articles: reply.articles }, [reply]);
  const [tab, setTab] = useState("all");
  const [open, setOpen] = useState({});

  // Articles with almost the same headline (a bundle) are folded under the first of them.
  const rows = useMemo(() => {
    if (!data) return [];
    const under = new Map();
    for (const b of data.bundles || []) {
      const [head, ...rest] = b.articles;
      under.set(head, rest);
      rest.forEach((k) => under.set(k, null));
    }
    return data.articles
      .map((a, k) => ({ a, k, copies: under.get(k) }))
      .filter((r) => r.copies !== null)
      .map((r) => ({ ...r, copies: (r.copies || []).map((k) => data.articles[k]) }));
  }, [data]);

  if (loading) return <p className="state">Loading…</p>;
  if (error) return <p className="state error">{error === "Event not found" ? "This story doesn't exist (any more)." : error}</p>;

  const papers = data.papers || {};
  const owners = data.support?.owners ?? Object.keys(papers).length;
  const wordings = data.support?.separate_wordings;
  const daySpan = new Set(data.articles.map((a) => indianDay(a.published))).size;
  const shown = tab === "all" ? rows : rows.filter((r) => r.a.owner === tab || r.copies.some((c) => c.owner === tab));

  return (
    <article className="event">
      <header className="event-head">
        <p className="kicker mono">Story · first reported {dateTimeOf(data.first)} · updated {dateTimeOf(data.last)}</p>
        <Reveal as="h1">{data.title}</Reveal>
        <SaveButton id={data._id} />
        {wordsBeyond(data.about, data.title).length > 0 && <p className="about large">Also about {wordsBeyond(data.about, data.title).join(", ")}</p>}
        {data.about?.length === 0 && data.pieces && (
          <p className="notice">The headlines in this story share almost no words. They may not belong together.</p>
        )}
        <dl className="numbers">
          <div><dt className="mono">Articles</dt><dd><CountUp value={data.size} /></dd></div>
          {data.pieces && <div><dt className="mono">Bundles</dt><dd><CountUp value={data.news} /></dd></div>}
          <div><dt className="mono">Papers</dt><dd><CountUp value={owners} /></dd></div>
          <div><dt className="mono">Days</dt><dd><CountUp value={daySpan} /></dd></div>
          {!data.pieces && wordings > 0 && <div><dt className="mono">Different headlines</dt><dd><CountUp value={wordings} /></dd></div>}
        </dl>
        <PaperBar papers={papers} legend />
      </header>

      <div className="event-body">
        <div className="event-main">
          {data.pieces ? <Timeline articles={data.articles} pieces={data.pieces} /> : <Developed articles={data.articles} />}
          <WhyTogether why={data.why} size={data.size} />

          <section>
            <h2>All <em>{data.size}</em> articles</h2>
            <div className="pills" role="tablist" aria-label="Filter by paper">
              <button role="tab" aria-selected={tab === "all"} onClick={() => setTab("all")}>All <b>{data.size}</b></button>
              {Object.entries(papers).sort((a, b) => b[1] - a[1]).map(([o, n]) => (
                <button key={o} role="tab" aria-selected={tab === o} onClick={() => setTab(o)}>
                  <i style={{ background: paper(o).color }} />{paper(o).name} <b>{n}</b>
                </button>
              ))}
            </div>
            {shown.map(({ a, k, copies }) => (
              <ArticleRow key={a._id} article={{ ...a, event: null }} note={hoursAfter(data.first, a.published)}>
                {copies.length > 0 && (
                  <div className="copies">
                    <button className="fold" aria-expanded={!!open[k]} onClick={() => setOpen({ ...open, [k]: !open[k] })}>
                      <span aria-hidden="true">{open[k] ? "−" : "+"}</span> {copies.length} more with almost the same headline
                    </button>
                    {open[k] && (
                      <ul>
                        {copies.map((c) => (
                          <li key={c._id}><span className="mono">{paper(c.owner).name}</span> <a href={c._id} target="_blank" rel="noopener noreferrer">{c.title}</a></li>
                        ))}
                      </ul>
                    )}
                  </div>
                )}
              </ArticleRow>
            ))}
          </section>
        </div>

        <aside className="event-side card">
          <p className="kicker mono">Coverage details</p>
          <dl className="rows">
            <dt className="mono">Articles</dt><dd>{data.size}</dd>
            <dt className="mono">Separate papers</dt><dd>{owners}</dd>
            <dt className="mono">Different headlines</dt><dd>{wordings ?? "–"}</dd>
            <dt className="mono">First report</dt><dd>{dateTimeOf(data.first)}</dd>
            <dt className="mono">Last report</dt><dd>{dateTimeOf(data.last)}</dd>
          </dl>
          {owners === 1 && <p className="notice">Only one paper has reported this so far.</p>}
          <p className="fine">
            Articles are grouped into stories automatically. The grouping is still being tested, so an article here may belong to
            a related story. Every headline links to the original.
          </p>
          <Link className="arrow" to={`/search?q=${encodeURIComponent(data.title.split(" ").slice(0, 3).join(" "))}`}>Search related articles →</Link>
        </aside>
      </div>
    </article>
  );
}
