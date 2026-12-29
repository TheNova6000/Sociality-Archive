// TURNS THE RESULT OF THE PYTHON ANALYSIS INTO DATABASE RECORDS. Used only by pipeline/upload/import.js.
// The analysis writes three files into data/:
//   events.json       the stories with their articles
//   search.tsv        every article: date, title, excerpt
//   search-urls.json  line n is the link of article n in search.tsv
const { createHash } = require("node:crypto");
const fs = require("node:fs");
const path = require("node:path");
const { classify, storyLabels } = require("../utils/topics");

// A story's id: the first 12 letters of a SHA-256 hash. A link would be awkward inside a web address.
const idOf = (url) => createHash("sha256").update(url).digest("hex").slice(0, 12);

function readRecords(folder) {
  const read = (name) => fs.readFileSync(path.join(folder, name), "utf8");
  const analysis = JSON.parse(read("events.json"));
  const links = JSON.parse(read("search-urls.json"));
  const lines = read("search.tsv").split("\n").slice(0, -1); // the last piece is empty
  if (lines.length !== links.length) throw new Error("search.tsv and search-urls.json don't match: export them again");

  // Step 1: every article, not yet in a story. A Map finds an article by its link at once.
  const articles = new Map();
  lines.forEach((line, n) => {
    const [published, title, excerpt] = line.split("\t");
    const url = links[n];
    articles.set(url, { _id: url, title, excerpt, published: published || null, event: null,
                        ...classify({ url, title, excerpt }) });
  });

  // Step 2: the stories. Their articles replace the ones of step 1 and now carry `event` and `place`.
  const events = analysis.events.map(({ id, articles: members, ...rest }) => {
    const _id = idOf(id);
    const labelled = members.map((a) => ({ ...a, ...classify(a) }));
    labelled.forEach(({ url, ...a }, place) => articles.set(url, { _id: url, ...a, event: _id, place }));

    // How many articles each paper's owner has: the coloured bar on every story.
    const papers = {};
    for (const a of members) papers[a.owner] = (papers[a.owner] || 0) + 1;

    // How many bundles (messages) more than one article reports. null for small stories, which have no bundles.
    const news = rest.pieces ? Math.max(1, rest.pieces.filter((p) => p.articles.length > 1).length) : null;

    return { _id, ...rest, size: members.length, news, papers, ...storyLabels(labelled) };
  });

  const stats = { _id: "latest", collected: analysis.collected, set_aside: analysis.set_aside,
                  searchable: links.length, events: events.length };
  return { events, articles: [...articles.values()], stats };
}

module.exports = { readRecords, idOf };
