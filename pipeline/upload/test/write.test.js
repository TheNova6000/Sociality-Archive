// The write step, with the database calls replaced, so nothing is really written.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const Article = require("../models/Article");
const Event = require("../models/Event");
const Stat = require("../models/Stat");
const { importRecords } = require("../services/importer");

function fake(Model, saved) {
  Model.createIndexes = async () => {};
  Model.countDocuments = async () => saved.size;
  Model.collection.find = () => [...saved.values()];
  Model.bulkWrite = async (steps) => steps.forEach(({ replaceOne: r }) => saved.set(r.filter._id, r.replacement));
  Model.deleteMany = async ({ _id }) => _id.$in.forEach((id) => saved.delete(id));
}

test("the import adds, replaces and removes, and a second run sends nothing", async () => {
  const articles = new Map([["old", { _id: "old", title: "a" }], ["gone", { _id: "gone" }]]);
  const events = new Map();
  let stats;
  fake(Article, articles);
  fake(Event, events);
  Stat.replaceOne = async (_, value) => { stats = value; };
  const records = { articles: [{ _id: "old", title: "b" }, { _id: "new", title: "c" }], events: [{ _id: "e", size: 2 }], stats: { events: 1 } };
  assert.deepEqual(await importRecords(records), { sent: 3, removed: 1 });
  assert.deepEqual([...articles.keys()].sort(), ["new", "old"]);
  assert.equal(articles.get("old").title, "b");
  assert.deepEqual(stats, { events: 1 });
  assert.deepEqual(await importRecords(records), { sent: 0, removed: 0 });
});
