// LOADS THE PYTHON ANALYSIS INTO MONGODB ATLAS. Run it from the project folder with:  node pipeline/upload/import.js
// This is the only way news gets into the database. It changes the real database.
const path = require("node:path");
const { connect, disconnect, ROOT } = require("./config/db");
const Article = require("./models/Article");
const Event = require("./models/Event");
const { importRecords } = require("./services/importer");
const { readRecords } = require("./services/records");

const LIMIT_MB = 450; // the free plan holds 512 MB; stop while there is still room to clean up

async function main() {
  const records = readRecords(path.join(ROOT, "data"));
  await connect();
  try {
    const { dataSize, indexSize } = await Event.db.db.stats();
    const used = Math.round((dataSize + indexSize) / 2 ** 20); // bytes to MB
    if (used > LIMIT_MB) throw new Error(`the database is nearly full (${used} of 512 MB): nothing was changed`);

    const { sent, removed } = await importRecords(records);
    console.log(`sent ${sent}, removed ${removed}, all records checked; ${used} of 512 MB were used before`);
    console.log("saved", await Event.countDocuments(), "events and", await Article.countDocuments(), "articles");
  } finally {
    await disconnect(); // also when something failed
  }
}

main().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
