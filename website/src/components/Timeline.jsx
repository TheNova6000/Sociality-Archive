import { useMemo } from "react";
import { indianDay, shortDay, timeOf } from "../days.js";
import { Reveal, useLineDraw } from "../motion.jsx";
import { paper, plural } from "../papers.js";

// The headline, with the words this story had not used before set in the accent colour.
function Headline({ text, fresh }) {
  const isNew = new Set(fresh);
  return text.split(/([\p{L}\p{N}_’'.-]+)/u).map((part, k) => (isNew.has(part) ? <mark key={k}>{part}</mark> : part));
}

function Links({ articles }) {
  return (
    <ul>
      {articles.map((a) => (
        <li key={a._id}>
          <span className="mono">{paper(a.owner).name} · {shortDay(indianDay(a.published))}, {timeOf(a.published)}</span>
          <a href={a._id} target="_blank" rel="noopener noreferrer">{a.title}</a>
        </li>
      ))}
    </ul>
  );
}

const SHOWN = 3; // details shown at once; the rest opens with a click

// Details of a bundle: the first few, the rest behind a click.
function Details({ parts, articles }) {
  const line = (part) => (
    <li key={part.title}>
      <a href={articles[part.title]._id} target="_blank" rel="noopener noreferrer">{articles[part.title].title}</a>
      {part.articles.length > 1 && <span> {plural(part.articles.length, "article")}</span>}
    </li>
  );
  return (
    <>
      {parts.length > 0 && <ul className="details">{parts.slice(0, SHOWN).map(line)}</ul>}
      {parts.length > SHOWN && (
        <details><summary>{plural(parts.length - SHOWN, "more detail")}</summary><ul className="details">{parts.slice(SHOWN).map(line)}</ul></details>
      )}
    </>
  );
}

// One bundle: its message, the details of its first day, and every article. Later details stand on their own day.
function Bundle({ piece, details, articles }) {
  const last = piece.articles[piece.articles.length - 1];
  const days = indianDay(articles[last].published) !== indianDay(piece.since) ? ` until ${shortDay(indianDay(articles[last].published))}` : "";
  return (
    <div className="piece">
      <h3><Headline text={articles[piece.title].title} fresh={piece.fresh} /></h3>
      <p className="count"><b>{plural(piece.articles.length, "article")}</b> from {timeOf(piece.since)}{days}</p>
      <Details parts={details} articles={articles} />
      <details>
        <summary>All {piece.articles.length} articles</summary>
        <Links articles={piece.articles.map((k) => articles[k])} />
      </details>
    </div>
  );
}

// What was new on each day. A bundle stands on the day it was first reported, with everyone who repeated it later.
export default function Timeline({ articles, pieces }) {
  const { list, line } = useLineDraw();
  const days = useMemo(() => {
    const byDay = new Map();
    for (const a of articles) {
      const d = indianDay(a.published);
      if (!byDay.has(d)) byDay.set(d, { count: 0, bundles: [], later: [], single: [] });
      byDay.get(d).count += 1;
    }
    for (const p of pieces) {
      const day = byDay.get(indianDay(p.since));
      if (p.articles.length === 1) {
        day.single.push(articles[p.title]);
        continue;
      }
      const first = [];
      for (const part of p.parts.slice(1)) {
        const d = indianDay(articles[part.articles[0]].published);
        if (d === indianDay(p.since)) first.push(part);
        else byDay.get(d).later.push(part);
      }
      day.bundles.push({ piece: p, details: first });
    }
    return [...byDay.entries()].sort(([a], [b]) => (a < b ? -1 : 1));
  }, [articles, pieces]);

  return (
    <section className="developed news">
      <h2>What was <em>new</em>, day by day</h2>
      <p className="fine">
        Reports of the same message are put together by comparing words, so some will be in the wrong place.
        Words this story had not used before are <mark>coloured</mark>.
      </p>
      <ol className="tl" ref={list}>
        <span className="tl-line" ref={line} aria-hidden="true" />
        {days.map(([d, day]) => (
          <Reveal as="li" key={d} className={day.bundles.length + day.later.length ? undefined : "quiet"}>
            <time className="mono" dateTime={d}>{shortDay(d)} · {plural(day.count, "article")}</time>
            {day.bundles.length + day.later.length + day.single.length === 0 && <p className="nothing">More reports of what was already known.</p>}
            {day.bundles.map(({ piece, details }) => <Bundle key={piece.title} piece={piece} details={details} articles={articles} />)}
            {day.later.length > 0 && (
              <div className="later">
                <p>New details</p>
                <Details parts={day.later} articles={articles} />
              </div>
            )}
            {day.single.length > 0 && (
              <div className="singly">
                <p>Reported once</p>
                <Links articles={day.single} />
              </div>
            )}
          </Reveal>
        ))}
      </ol>
    </section>
  );
}
