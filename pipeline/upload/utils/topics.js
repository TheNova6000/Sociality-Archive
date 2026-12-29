// LABELS: the topic (sports, politics, ...), the area (state, national, international) and the state
// of an article, worked out from its link and its words. Used by services/records.js during the import,
// which saves the labels in MongoDB. Only rules, no trained model, so every label can be explained:
//   1. the paper's own section in the link (/sports/, /world/, /states/telangana) wins;
//   2. otherwise the word lists below are counted in the headline and excerpt, and the most matches win.
// Limit: the rules were never tested against labels made by people.
const { stateOfSections, stateOfTitle } = require("./states");

const AREAS = ["state", "national", "international"];
const TOPICS = ["politics", "war", "crime", "accidents", "government", "business", "sports", "tech", "health",
                "education", "entertainment", "weather", "lifestyle", "general"];

// Telangana is this archive's home, so for it the excerpt counts too, not only the headline.
const HOME = "Telangana";
const HOME_PLACES = /\b(telangana|hyderabad|secunderabad|cyberabad|warangal|nizamabad|karimnagar|khammam|ghmc|hydraa|tgsrtc|hmwssb|brs|ktr|kcr|revanth)\b/i;
const STATE_HOSTS = ["telangana.gov.in"];

// Words that show news from another country.
const ABROAD = new RegExp(String.raw`\b(us|usa|u\.s\.|america|american|trump|washington|white house|uk|britain|london|china|chinese|` +
  String.raw`pakistan|pak|bangladesh|nepal|sri lanka|afghanistan|iran|iraq|israel|israeli|gaza|palestin\w*|hamas|hezbollah|lebanon|` +
  String.raw`syria|saudi|uae|dubai|sharjah|abu dhabi|qatar|russia|russian|ukraine|putin|europe|eu|france|germany|japan|korea|` +
  String.raw`canada|australia|africa|congo|nato|un|houthi\w*|yemen|taiwan|myanmar)\b`, "i");
const ABROAD_SECTIONS = new Set(["world", "international", "us", "uk", "middle-east", "europe", "asia", "africa", "americas", "nri"]);

// Link sections that name a topic. Checked in the order the link gives them.
const SECTION_TOPIC = {
  sports: "sports", sport: "sports", cricket: "sports", football: "sports", tennis: "sports", hockey: "sports",
  entertainment: "entertainment", cinema: "entertainment", movies: "entertainment", "movie-reviews": "entertainment",
  bollywood: "entertainment", tollywood: "entertainment", music: "entertainment", "tv-shows": "entertainment", "web-series": "entertainment",
  business: "business", economy: "business", markets: "business", money: "business", "personal-finance": "business", companies: "business",
  "sci-tech": "tech", technology: "tech", tech: "tech", gadgets: "tech", science: "tech", "gadgets-news": "tech",
  health: "health", education: "education", careers: "education",
  astrology: "lifestyle", "life-style": "lifestyle", lifestyle: "lifestyle", food: "lifestyle", travel: "lifestyle", fashion: "lifestyle",
};

// Words that point to a topic. "|" means "or", \w* means "any ending" (accident, accidents, accidental).
const WORDS = {
  war: String.raw`war(?! of words)|ceasefire\w*|(?<!trade )truce|missiles?|air ?strikes?|drone (?:attacks?|strikes?)|troops|shelling|` +
    String.raw`bombard\w*|invasion|frontline|suicide (?:blast|bomb\w*|attack\w*)|militants?|warplanes?|warships?|military action`,
  accidents: String.raw`accident\w*|crash\w*|collision|collided|mishap|overturn\w*|rammed|derail\w*|drown\w*|electrocut\w*|` +
    String.raw`blaze|fire breaks|fire broke|caught fire|explosion|blast|stampede|collaps\w*|landslide|capsiz\w*|run over|mine disaster`,
  crime: String.raw`murder\w*|stabb\w+|arrest\w*|nabbed|booked|police|theft|thie\w+|robb\w+|fraud\w*|scam\w*|cheat\w*|rape\w*|` +
    String.raw`molest\w*|assault\w*|kidnap\w*|abduct\w*|smuggl\w*|seiz\w+|drugs?|ganja|narcotic\w*|peddl\w+|cybercrime|cyber fraud|` +
    String.raw`extortion|bribe\w*|acb|accused|chargesheet|custody|remand|bail|convict\w*|sentenced|life imprisonment|racket`,
  politics: String.raw`prime minister|ex-pm|ex-prime minister|in exile|bjp|congress|brs|aimim|tdp|ysrcp|aap|mla|mlas|mlc|mp|mps|minister|cm|chief minister|assembly|parliament|` +
    String.raw`lok sabha|rajya sabha|election\w*|polls?|bypoll|by-election|opposition|ktr|kcr|revanth|modi|rahul gandhi|kharge|` +
    String.raw`campaign|voters?|legislature|legislative|speaker|cabinet|party|parties|adjournment|winter session`,
  government: String.raw`scheme|welfare|notification|press release|ministry|department|collector|ghmc|hmwssb|hydraa|tender|` +
    String.raw`policy|sanction\w*|allot\w*|guidelines|circular|advisory|pib|rbi|government orders?|g\.o\.|initiative`,
  business: String.raw`shares?|sensex|nifty|stocks?|markets?|ipo|profit|revenue|inflation|gdp|economy|economic|investment|investors?|` +
    String.raw`company|companies|firm|bank|banks|loan|loans|tariff\w*|exports?|imports?|rupee|crore deal|acquisition|startup\w*|fintech`,
  sports: String.raw`cricket|ipl|match|matches|tournament|cup|trophy|medal\w*|olympic\w*|khelo india|football|hockey|tennis|badminton|` +
    String.raw`kabaddi|chess|wickets?|innings|odi|t20i?|test match|athlete\w*|championship\w*|league|squad|captain|coach|batting|bowling|` +
    String.raw`wrestl\w*|boxing|snooker|billiards|grand slam|world cup`,
  tech: String.raw`ai|artificial intelligence|smartphone\w*|iphone|apple|google|microsoft|meta|openai|software|cyber ?security|` +
    String.raw`chips?|semiconductor\w*|isro|space|satellite\w*|rocket|nasa|spacex|robot\w*|quantum|5g|app|apps|data cent\w+|gadget\w*|cert-in`,
  health: String.raw`hospital\w*|health|doctors?|disease\w*|virus|fever|dengue|malaria|nipah|cancer|vaccin\w*|patients?|medical|` +
    String.raw`ivf|fertility|oocyte|ebola|measles|outbreak|surgery|aiims`,
  education: String.raw`schools?|colleges?|universit\w+|students?|exams?|results|admission\w*|teachers?|inter|ssc|jee|neet|eamcet|` +
    String.raw`iiit|iit|cbse|syllabus|scholarship\w*|campus|graduat\w+|convocation`,
  entertainment: String.raw`film\w*|movie\w*|actor|actress|trailer|teaser|box office|song|album|bigg boss|ott|netflix|tollywood|` +
    String.raw`bollywood|celebrit\w+|concert|singer|director|shooting|release date|web series`,
  weather: String.raw`rain\w*|weather|imd|temperatures?|cold wave|heatwave|monsoon|cyclone|floods?|winter|fog|snow\w*|earthquake|` +
    String.raw`tremors?|pollution|aqi|mercury|chill|drought`,
  lifestyle: String.raw`horoscope|astrology|zodiac|recipe|fashion|travel|getaways?|wellness|skincare`,
};
// \b = only whole words, g = count all matches, i = capital letters do not matter
const WORD_RULES = Object.entries(WORDS).map(([topic, w]) => [topic, new RegExp(String.raw`\b(?:${w})\b`, "gi")]);

// "https://x.com/sports/cricket/india-win-123.html" -> ["sports", "cricket"]. Long parts, numbers and page names are left out.
function sections(url) {
  try {
    return new URL(url).pathname.toLowerCase().split("/").filter((s) => s && s.length < 25 && !/\d{3,}|\.(ece|cms|html?)$/.test(s));
  } catch {
    return [];
  }
}

// "https://www.x.com/a" -> "x.com"
function hostOf(url) {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return "";
  }
}

// The topic of one article.
function topicOf(parts, title, excerpt) {
  const fromLink = parts.map((part) => SECTION_TOPIC[part]).find(Boolean);
  if (fromLink) return fromLink;
  let best = "general"; // when no word matches
  let bestScore = 0;
  for (const [topic, rule] of WORD_RULES) {
    // Headline words count twice: the headline says what the article is about.
    const score = 2 * (title.match(rule) || []).length + (excerpt.match(rule) || []).length;
    if (score > bestScore) [bestScore, best] = [score, topic];
  }
  return best;
}

// The state of one article, or null. The first rule that finds one wins.
function stateOf(parts, url, title, excerpt, topic) {
  const fromLink = stateOfSections(parts);
  if (fromLink) return fromLink;
  // Teams and film stars carry city names (Mumbai Indians), so for sports and films only the link decides.
  if (topic !== "sports" && topic !== "entertainment") {
    const fromTitle = stateOfTitle(title);
    if (fromTitle) return fromTitle;
    if (HOME_PLACES.test(excerpt) && !ABROAD.test(title)) return HOME;
  }
  return STATE_HOSTS.includes(hostOf(url)) ? HOME : null;
}

// All three labels of one article: { area, state, topic }
function classify({ url, title = "", excerpt = "" }) {
  const parts = sections(url);
  const topic = topicOf(parts, title, excerpt);

  // Order matters: a foreign section, then a state, then a foreign headline.
  if (parts.some((part) => ABROAD_SECTIONS.has(part))) return { area: "international", state: null, topic };
  const state = stateOf(parts, url, title, excerpt, topic);
  if (state) return { area: "state", state, topic };
  const abroad = ABROAD.test(title) && !/\bindian?s?\b/i.test(title); // "India beat Sri Lanka" is national
  return { area: abroad ? "international" : "national", state: null, topic };
}

// A story's label is the one most of its articles have. Fewer than a quarter is too few: one article in 43 must not name the story.
const ENOUGH = 0.25;

function majority(values, fallback) {
  const counts = {};
  for (const v of values) if (v !== fallback) counts[v] = (counts[v] || 0) + 1;
  const [best] = Object.entries(counts).sort((a, b) => b[1] - a[1]);
  return best && best[1] >= ENOUGH * values.length ? best[0] : fallback;
}

// The labels of a whole story, from the labels of its articles.
function storyLabels(members) {
  const topic = majority(members.map((a) => a.topic), "general");
  const area = majority(members.map((a) => a.area), "national");
  if (area !== "state") return { topic, area, state: null };

  // The state must be named by more than half of the articles that name one.
  // A story spread over several states belongs to the whole country.
  const named = members.filter((a) => a.state);
  const counts = {};
  for (const a of named) counts[a.state] = (counts[a.state] || 0) + 1;
  const [state, n] = Object.entries(counts).sort((a, b) => b[1] - a[1])[0];
  return n > named.length / 2 ? { topic, area, state } : { topic, area: "national", state: null };
}

module.exports = { AREAS, TOPICS, classify, storyLabels };
