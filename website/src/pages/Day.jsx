import { Link, useParams } from "react-router";
import DaySection from "../components/DaySection.jsx";
import { isDay, longDay, shiftDay, todayInIndia } from "../days.js";

// One day on its own page, reached from the calendar or a day heading.
export default function Day() {
  const { day } = useParams();
  if (!isDay(day)) return <p className="state error">"{day}" isn't a date. Dates look like 2026-12-21.</p>;
  const today = todayInIndia();
  return (
    <>
      <nav className="pager mono" aria-label="Days">
        <Link to={`/day/${shiftDay(day, -1)}`}>← {longDay(shiftDay(day, -1)).split(",")[0]}</Link>
        <Link to="/calendar">Calendar</Link>
        {day < today ? <Link to={`/day/${shiftDay(day, 1)}`}>{longDay(shiftDay(day, 1)).split(",")[0]} →</Link> : <span />}
      </nav>
      <DaySection day={day} label={day === today ? "Today" : longDay(day).split(",")[0]} open={20} lead />
    </>
  );
}
