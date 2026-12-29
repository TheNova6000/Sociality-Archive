import { api } from "./api.js";

// News changes about once a day, so an answer is kept for 10 minutes and not asked for again.
// It is kept in memory and in sessionStorage, so it also survives a page reload (until the tab is closed).
// Only news goes through here. Accounts always ask the server.
const FRESH = 10 * 60 * 1000;
const PREFIX = "news:";
const memory = new Map(); // path -> { time, data }
const running = new Map(); // path -> the request that is on its way

function read(path) {
  if (!memory.has(path)) {
    try {
      const saved = JSON.parse(sessionStorage.getItem(PREFIX + path));
      if (saved) memory.set(path, saved);
    } catch { /* unreadable: ask the server */ }
  }
  return memory.get(path);
}

function save(path, data) {
  const entry = { time: Date.now(), data };
  memory.set(path, entry);
  try {
    sessionStorage.setItem(PREFIX + path, JSON.stringify(entry));
  } catch { // the storage is full: make room, memory still has everything
    Object.keys(sessionStorage).filter((k) => k.startsWith(PREFIX)).forEach((k) => sessionStorage.removeItem(k));
  }
}

// The saved answer if it is still fresh, else null.
export function cached(path) {
  const entry = path && read(path);
  return entry && Date.now() - entry.time < FRESH ? entry.data : null;
}

export function getNews(path) {
  const data = cached(path);
  if (data) return Promise.resolve(data);
  if (running.has(path)) return running.get(path); // two parts of the page want the same: ask once
  const request = api(path)
    .then((answer) => { save(path, answer); return answer; })
    .catch((error) => {
      const old = read(path);
      if (old && !(error.status < 500)) return old.data; // server or internet is down: older news is better than none
      throw error;
    })
    .finally(() => running.delete(path));
  running.set(path, request);
  return request;
}
