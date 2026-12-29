// Compares every story and article in Atlas with the analysis. It only reads.
// Run it from the project folder with:  node pipeline/upload/check.js
const path = require("node:path");
const { connect, disconnect, ROOT } = require("./config/db");
const Article = require("./models/Article");
const Event = require("./models/Event");
const { compare } = require("./services/importer");
const { readRecords } = require("./services/records");

async function main() {
  const records = readRecords(path.join(ROOT, "data"));
  await connect();
  try {
    for (const [name, Model, wanted] of [["articles", Article, records.articles], ["events", Event, records.events]]) {
      const { send, gone } = await compare(Model, wanted);
      const wrong = send.length + gone.length;
      console.log(wrong ? `WRONG: ${wrong} ${name} differ` : `right: all ${wanted.length} ${name} are equal`);
      if (wrong) process.exitCode = 1;
    }
  } finally {
    await disconnect();
  }
}

main().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
