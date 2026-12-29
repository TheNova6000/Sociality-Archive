import { useSearchParams } from "react-router";
import ArticleRow from "../components/ArticleRow.jsx";
import { useData } from "../useData.js";

export default function Search() {
  const [params] = useSearchParams();
  const q = (params.get("q") || "").trim();
  const { loading, error, data } = useData(q ? `/articles/search?q=${encodeURIComponent(q)}` : null);
  return (
    <div className="narrow">
      <h1 className="page-title">Search</h1>
      {!q && <p className="state">Type words in the search box at the top.</p>}
      {loading && q && <p className="state">Searching…</p>}
      {error && <p className="state error">{error}</p>}
      {data && <p className="meta">{data.total} article{data.total === 1 ? "" : "s"} match “{q}”{data.total > data.articles.length ? `; the newest ${data.articles.length} are shown` : ""}.</p>}
      {data && !data.articles.length && <p className="state">Nothing found. Try fewer or different words.</p>}
      {data?.articles.map((a) => <ArticleRow key={a._id} article={a} />)}
    </div>
  );
}
