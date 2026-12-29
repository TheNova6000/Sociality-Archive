// Names and colours for the papers we collect. A paper we don't know yet still gets a readable name and a grey.
// Colours are theme variables (shades of blue, set in styles.css), so each theme picks shades that show on it.
const KNOWN = {
  telanganatoday: { name: "Telangana Today", color: "var(--p1)" },
  thehansindia: { name: "The Hans India", color: "var(--p2)" },
  thehindu: { name: "The Hindu", color: "var(--p3)" },
  newindianexpress: { name: "New Indian Express", color: "var(--p4)" },
  siasat: { name: "Siasat Daily", color: "var(--p5)" },
  timesofindia: { name: "Times of India", color: "var(--p6)" },
  telanganagov: { name: "Telangana Govt", color: "var(--p7)" },
};

// The other papers: names as in pipeline/collect/sources.json. They share one grey.
const NAMES = {
  pib: "Press Information Bureau",
  hindustantimes: "Hindustan Times",
  ndtv: "NDTV",
  indiatoday: "India Today",
  livemint: "Mint",
  businessstandard: "Business Standard",
  freepressjournal: "Free Press Journal",
  indianexpress: "The Indian Express",
  dnaindia: "DNA India",
  medianama: "MediaNama",
  inc42: "Inc42",
  yourstory: "YourStory",
  barandbench: "Bar & Bench",
  bollywoodhungama: "Bollywood Hungama",
  rbi: "Reserve Bank of India",
  ntvtelugu: "NTV Telugu",
  tv9telugu: "TV9 Telugu",
  "10tv": "10TV Telugu",
  ntnews: "Namasthe Telangana",
  v6velugu: "V6 Velugu",
  telugu360: "Telugu360",
  bbc: "BBC",
  aljazeera: "Al Jazeera",
  guardian: "The Guardian",
  dw: "DW",
  france24: "France 24",
  npr: "NPR",
  nytimes: "The New York Times",
  abcau: "ABC News Australia",
  skynews: "Sky News",
  cbc: "CBC",
  washingtonpost: "The Washington Post",
  independent: "The Independent",
  scmp: "South China Morning Post",
  japantimes: "The Japan Times",
  straitstimes: "The Straits Times",
  gulfnews: "Gulf News",
  khaleejtimes: "Khaleej Times",
  unnews: "UN News",
  nasa: "NASA",
  techcrunch: "TechCrunch",
  theverge: "The Verge",
  arstechnica: "Ars Technica",
  wired: "Wired",
  engadget: "Engadget",
  techreview: "MIT Technology Review",
  espncricinfo: "ESPNcricinfo",
  espn: "ESPN",
  skysports: "Sky Sports",
  sciencedaily: "ScienceDaily",
  variety: "Variety",
};

export const paper = (owner) => KNOWN[owner] || { name: NAMES[owner] || owner || "Unknown", color: "var(--faint)" };

export const paperOfUrl = (url) => {
  try {
    const host = new URL(url).hostname.replace(/^www\./, "");
    const key = Object.keys(KNOWN).find((k) => host.startsWith(k) || host.includes(k));
    if (key) return { key, ...KNOWN[key] };
    const label = host.split(".").find((part) => NAMES[part]);
    return { key: label || host, name: NAMES[label] || host, color: "var(--faint)" };
  } catch {
    return { key: "", name: "", color: "var(--faint)" };
  }
};

// The words a story is about that its headline does not say already. One word alone says too little.
export const wordsBeyond = (about, title) => {
  const extra = (about || []).filter((w) => !title.toLowerCase().includes(w.toLowerCase()));
  return extra.length > 1 ? extra : [];
};

export const plural = (n, word) => `${n} ${n === 1 ? word : word.endsWith("y") ? word.slice(0, -1) + "ies" : word + "s"}`;
