// The rules in src/utils/topics.js on headlines whose answer is plain.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const { classify, storyLabels } = require("../utils/topics");

const cases = [
  ["https://telanganatoday.com/11-indians-die-in-sharjah-bus-crash", "11 Indians die in Sharjah bus crash", "national", "accidents"],
  ["https://timesofindia.indiatimes.com/sports/cricket/news/x/articleshow/1.cms", "India beat Sri Lanka", "national", "sports"],
  ["https://timesofindia.indiatimes.com/world/us/x/articleshow/2.cms", "Senate passes bill", "international", "general"],
  ["https://siasat.com/man-held-for-ganja-smuggling-123", "Man arrested for ganja smuggling in Hyderabad", "state", "crime"],
  ["https://newindianexpress.com/nation/2026/Dec/22/x", "BJP and Congress spar in Parliament over election", "national", "politics"],
  ["https://telanganatoday.com/vance-heckled-at-conservative-gathering", "Vance heckled at conservative gathering, US", "international", "general"],
  ["https://example.com/w", "Russia and Ukraine accuse each other of violating Christmas ceasefire", "international", "war"],
  ["https://example.com/t", "US, China agree to extend their trade truce for 6 months, markets rise", "international", "business"],
  ["https://example.com/x", "Rains lash coastal districts, IMD warns of cyclone", "national", "weather"],
];

test("plain headlines get the plain answer", () => {
  for (const [url, title, area, topic] of cases) {
    const { state, ...found } = classify({ url, title });
    assert.deepEqual(found, { area, topic }, title);
  }
});

test("a story takes the label most of its articles have", () => {
  assert.deepEqual(storyLabels([{ topic: "crime", area: "state", state: "Kerala" }, { topic: "crime", area: "national" }, { topic: "general", area: "national" }]),
                   { topic: "crime", area: "state", state: "Kerala" });
  const one = [{ topic: "crime", area: "international" }, ...Array(42).fill({ topic: "general", area: "international" })];
  assert.equal(storyLabels(one).topic, "general"); // one article in 43 must not name the story
  assert.deepEqual(storyLabels([{ topic: "general", area: "national" }]), { topic: "general", area: "national", state: null });
});

test("the state comes from the link, then the headline", () => {
  const state = (url, title, excerpt) => classify({ url, title, excerpt }).state;
  assert.equal(state("https://timesofindia.indiatimes.com/city/kanpur/x/articleshow/1.cms", "Man held"), "Uttar Pradesh");
  assert.equal(state("https://newindianexpress.com/states/kerala/2026/x", "Rush at shrine"), "Kerala");
  assert.equal(state("https://hindustantimes.com/cities/delhi-news/x", "Fog"), "Delhi");
  assert.equal(state("https://a.com/x", "Chennai police arrest three"), "Tamil Nadu");
  assert.equal(state("https://a.com/x", "New Delhi summons envoy"), null); // the government, not the city
  assert.equal(state("https://a.com/x", "Pakistan: blast in Punjab kills 4"), null);
  assert.equal(state("https://a.com/sports/cricket/x", "Mumbai Indians win the match"), null);
  assert.equal(state("https://a.com/x", "Minister opens park", "The park in Warangal cost 3 crore."), "Telangana");
});

test("a story in several states is national news", () => {
  const a = (state) => ({ topic: "weather", area: "state", state });
  assert.deepEqual(storyLabels([a("Punjab"), a("Haryana"), a("Delhi")]), { topic: "weather", area: "national", state: null });
  assert.equal(storyLabels([a("Punjab"), a("Punjab"), a("Delhi")]).state, "Punjab");
});
