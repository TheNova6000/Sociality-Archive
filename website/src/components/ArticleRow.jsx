import { Link } from "react-router";
import { dateTimeOf } from "../days.js";
import { Reveal } from "../motion.jsx";
import { paper, paperOfUrl } from "../papers.js";

// One article: which paper and when (small capitals), the headline linking to the original.
export default function ArticleRow({ article, note, children }) {
  const p = article.owner ? paper(article.owner) : paperOfUrl(article._id);
  return (
    <Reveal as="article" className="row">
      <p className="row-source mono">
        <i style={{ background: p.color }} />{p.name}
        {article.type && article.type !== "newspaper" && <span className="tag">{article.type}</span>}
        <span>{dateTimeOf(article.published)}</span>
        {note && <span>· {note}</span>}
      </p>
      <h3><a href={article._id} target="_blank" rel="noopener noreferrer">{article.title}</a></h3>
      {article.event && <Link className="arrow" to={`/events/${article.event}`}>See the whole story →</Link>}
      {children}
    </Reveal>
  );
}
