// COPIES THE RECORDS INTO MONGODB ATLAS. Used only by pipeline/upload/import.js.
// It sends only what is new or changed, removes what is gone, and then checks everything.
// Running it twice changes nothing the second time.
const Article = require("../models/Article");
const Event = require("../models/Event");
const Stat = require("../models/Stat");

// The same record always gives the same text, whatever the order of its fields. So two records can be compared.
function sorted(value) {
  if (Array.isArray(value)) return value.map(sorted);
  if (!value || typeof value !== "object") return value;
  return Object.fromEntries(Object.keys(value).sort().map((key) => [key, sorted(value[key])]));
}
const textOf = (record) => JSON.stringify(sorted(record));

// Compares the analysis with what is saved.
// send: new and changed records.   gone: ids that are saved but no longer in the analysis.
async function findChanges(records, saved) {
  const left = new Map(records.map((r) => [r._id, r])); // records we have not met in the database yet
  const send = [];
  const gone = [];
  for await (const old of saved) {
    const record = left.get(old._id);
    if (!record) gone.push(old._id);
    else if (textOf(record) !== textOf(old)) send.push(record);
    left.delete(old._id);
  }
  return { send: [...send, ...left.values()], gone };
}

// Stories are regrouped by every analysis, so a few always go. Many at once means a broken analysis.
function checkRemovals(name, gone, saved) {
  if (gone > 100 && gone > saved * 0.1) throw new Error(`would remove ${gone} of ${saved} ${name}: nothing was changed`);
}

const compare = (Model, records) => findChanges(records, Model.collection.find({}, { batchSize: 2000 }));

// Sends the changes in groups, because one request can't hold everything.
async function saveChanges(Model, { send, gone }) {
  for (let n = 0; n < send.length; n += 500) {
    const group = send.slice(n, n + 500);
    // upsert: replace the record if it exists, add it if it doesn't
    await Model.bulkWrite(
      group.map((r) => ({ replaceOne: { filter: { _id: r._id }, replacement: r, upsert: true } })),
      { ordered: false },
    );
  }
  for (let n = 0; n < gone.length; n += 1000) {
    await Model.deleteMany({ _id: { $in: gone.slice(n, n + 1000) } });
  }
}

async function importRecords({ events, articles, stats }) {
  if (!articles.length || !events.length) throw new Error("no articles or no events to import: nothing was changed");
  await Event.createIndexes();
  await Article.createIndexes();

  // 1. Compare, and stop before writing if too much would disappear.
  const [articleChanges, eventChanges] = await Promise.all([compare(Article, articles), compare(Event, events)]);
  checkRemovals("articles", articleChanges.gone.length, await Article.countDocuments());
  checkRemovals("events", eventChanges.gone.length, await Event.countDocuments());

  // 2. Write.
  await Promise.all([saveChanges(Article, articleChanges), saveChanges(Event, eventChanges)]);
  await Stat.replaceOne({ _id: "latest" }, stats, { upsert: true });

  // 3. Read everything back: nothing may differ now.
  const after = await Promise.all([compare(Article, articles), compare(Event, events)]);
  const wrong = after.reduce((sum, { send, gone }) => sum + send.length + gone.length, 0);
  if (wrong) throw new Error(`${wrong} records differ after the import: run it again`);

  return { sent: articleChanges.send.length + eventChanges.send.length,
           removed: articleChanges.gone.length + eventChanges.gone.length };
}

module.exports = { importRecords, findChanges, checkRemovals, compare };
