import { Link } from "react-router";

export default function NotFound() {
  return <div className="panel"><h1>Page not found</h1><p>There's nothing at this address. <Link to="/">Go to today's news</Link>.</p></div>;
}
