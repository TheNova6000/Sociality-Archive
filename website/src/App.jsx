import { Navigate, Route, Routes, useLocation } from "react-router";
import Layout from "./components/Layout.jsx";
import { useAuth } from "./auth.jsx";
import Account from "./pages/Account.jsx";
import Calendar from "./pages/Calendar.jsx";
import Day from "./pages/Day.jsx";
import Feed from "./pages/Feed.jsx";
import Home from "./pages/Home.jsx";
import Event from "./pages/Event.jsx";
import { Login, Register } from "./pages/Login.jsx";
import NotFound from "./pages/NotFound.jsx";
import Search from "./pages/Search.jsx";

// Pages that need an account send visitors to the login page, then back here afterwards.
function SignedIn({ children }) {
  const { user, ready } = useAuth();
  const here = useLocation();
  if (!ready) return <p className="state">Loading…</p>;
  if (!user) return <Navigate to={`/login?next=${encodeURIComponent(here.pathname)}`} replace />;
  return children;
}

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Home />} />
        <Route path="day/:day" element={<Day />} />
        <Route path="calendar" element={<Calendar />} />
        <Route path="search" element={<Search />} />
        <Route path="events/:id" element={<Event />} />
        <Route path="login" element={<Login />} />
        <Route path="register" element={<Register />} />
        <Route path="feed" element={<SignedIn><Feed /></SignedIn>} />
        <Route path="account" element={<SignedIn><Account /></SignedIn>} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  );
}
