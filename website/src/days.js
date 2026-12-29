// Dates are stored in UTC and shown in Indian time.
const ZONE = "Asia/Kolkata";

export const todayInIndia = () => new Intl.DateTimeFormat("en-CA", { timeZone: ZONE }).format(new Date());

export function shiftDay(day, by) {
  const d = new Date(`${day}T12:00:00Z`);
  d.setUTCDate(d.getUTCDate() + by);
  return d.toISOString().slice(0, 10);
}

export const longDay = (day) =>
  new Date(`${day}T12:00:00Z`).toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

export const timeOf = (published) =>
  published ? new Date(published).toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit", timeZone: ZONE }) : "";

export const dateTimeOf = (published) =>
  published ? new Date(published).toLocaleString("en-IN", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", timeZone: ZONE }) : "";

export const isDay = (value) => /^\d{4}-\d{2}-\d{2}$/.test(value || "") && !isNaN(new Date(`${value}T00:00:00Z`));

// Which Indian day a stored time falls on, like "2026-12-20".
export const indianDay = (published) => new Intl.DateTimeFormat("en-CA", { timeZone: ZONE }).format(new Date(published));

export const shortDay = (day) =>
  new Date(`${day}T12:00:00Z`).toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short", timeZone: "UTC" });
