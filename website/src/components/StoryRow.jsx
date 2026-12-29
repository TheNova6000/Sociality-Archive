import { Link } from "react-router";
import { timeOf } from "../days.js";
import { Reveal } from "../motion.jsx";
import { plural, wordsBeyond } from "../papers.js";
import PaperBar from "./PaperBar.jsx";
import SaveButton from "./SaveButton.jsx";

const PLACES = { national: "India", international: "World" };

// One story in a day: headline, who covered it, how much. The lead story is set large.
export default function StoryRow({ event, lead = false }) {
  const owners = event.support?.owners ?? Object.keys(event.papers || {}).length;
  const about = wordsBeyond(event.about, event.title);
  const labels = [event.topic !== "general" && event.topic, event.state || PLACES[event.area]].filter(Boolean);
  return (
    <Reveal as="article" className={`story${lead ? " lead" : ""}`}>
      <p className="labels">
        {lead && <strong>Most covered</strong>}
        {labels.map((label) => <span key={label}>{label}</span>)}
      </p>
      <h3><Link to={`/events/${event._id}`}>{event.title}</Link></h3>
      {about.length > 0 && <p className="about">Also about {about.join(", ")}</p>}
      <p className="count">
        <b>{plural(event.size, "article")}</b> from {plural(owners, "paper")}
        {event.news ? <>, <b>{plural(event.news, "bundle")}</b></> : null}
        <time dateTime={event.last}>Updated {timeOf(event.last)}</time>
      </p>
      <PaperBar papers={event.papers} caption={false} most={6} />
      <SaveButton id={event._id} />
    </Reveal>
  );
}
