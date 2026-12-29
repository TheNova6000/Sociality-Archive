import { useEffect, useState } from "react";
import { cached, getNews } from "./cache.js";

const start = (path) => {
  const data = cached(path);
  return { loading: Boolean(path) && !data, error: null, data };
};

// Load news from the API, with the three states every page needs: loading, error, data.
// News that was loaded before is there at once, without "Loading…".
export function useData(path) {
  const [state, setState] = useState(() => start(path));
  useEffect(() => {
    setState((s) => { const next = start(path); return next.loading ? { ...next, data: s.data } : next; });
    if (!path || cached(path)) return;
    let current = true;
    getNews(path)
      .then((data) => current && setState({ loading: false, error: null, data }))
      .catch((error) => current && setState({ loading: false, error: error.message, data: null }));
    return () => { current = false; };
  }, [path]);
  return state;
}
