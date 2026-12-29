import { paper } from "../papers.js";

// Who covered a story: a bar split by paper, with the shares written out (Ground News puts words on its bars too).
// `most`: show only so many papers one by one; all others become one pale piece at the end.
export default function PaperBar({ papers = {}, legend = false, caption = true, most = Infinity }) {
  const entries = Object.entries(papers).sort((a, b) => b[1] - a[1]);
  const total = entries.reduce((s, [, n]) => s + n, 0) || 1;
  const pct = (n) => Math.round((100 * n) / total);
  const single = entries.length > most + 1 ? entries.slice(0, most) : entries;
  const others = entries.slice(single.length);
  const rest = others.reduce((s, [, n]) => s + n, 0);
  const words = entries.slice(0, 2).map(([o, n]) => `${paper(o).name} ${pct(n)}%`).join(" · ")
    + (entries.length > 2 ? ` · +${entries.length - 2} more` : "");
  return (
    <div className="paperbar-wrap">
      <div className="paperbar" role="img" aria-label={entries.map(([o, n]) => `${paper(o).name}: ${n} of ${total}`).join(", ")}>
        {single.map(([owner, n]) => (
          <span key={owner} style={{ flexGrow: n, background: paper(owner).color }} title={`${paper(owner).name}: ${n}`} />
        ))}
        {rest > 0 && <span className="others" style={{ flexGrow: rest }} title={`${others.length} more papers: ${rest}`} />}
      </div>
      {caption && !legend && <p className="bar-words mono">{words}</p>}
      {legend && (
        <ul className="legend">
          {entries.map(([owner, n]) => (
            <li key={owner}><i style={{ background: paper(owner).color }} />{paper(owner).name}<b>{n}</b></li>
          ))}
        </ul>
      )}
    </div>
  );
}
