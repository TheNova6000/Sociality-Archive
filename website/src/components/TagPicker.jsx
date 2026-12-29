import { useData } from "../useData.js";

// The two kinds of tags. A story has one topic and one area.
export const AREAS = [["national", "India"], ["international", "World"]];
export const areaName = (area) => AREAS.find(([a]) => a === area)?.[1] ?? area;
export const titled = (word) => word[0].toUpperCase() + word.slice(1);

const flip = (list, value) => (list.includes(value) ? list.filter((v) => v !== value) : [...list, value]);

// Buttons for choosing topics and areas, used at sign-up and on the account page. onChange is the setter of useState.
export default function TagPicker({ topics, areas, onChange }) {
  const filters = useData("/events/filters");
  const chip = (key, label, on, click) => (
    <button type="button" key={key} className={`chip${on ? " on" : ""}`} aria-pressed={on} onClick={click}>{label}</button>
  );
  return (
    <div className="tagpicker">
      <p className="mono" id="pick-topics">What interests you?</p>
      <div className="chips" role="group" aria-labelledby="pick-topics">
        {filters.loading && <p className="state">Loading topics…</p>}
        {filters.error && <p className="state error">Couldn't load the topics: {filters.error}</p>}
        {(filters.data?.topics || []).map((t) => chip(t, titled(t), topics.includes(t), () => onChange((old) => ({ ...old, topics: flip(old.topics, t) }))))}
      </div>
      <p className="mono" id="pick-areas">From where?</p>
      <div className="chips" role="group" aria-labelledby="pick-areas">
        {AREAS.map(([a, label]) => chip(a, label, areas.includes(a), () => onChange((old) => ({ ...old, areas: flip(old.areas, a) }))))}
      </div>
    </div>
  );
}
