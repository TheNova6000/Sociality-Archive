// The import sends only what differs, and refuses to empty the database.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const { findChanges, checkRemovals } = require("../services/importer");

test("only new and changed records are sent; missing ones are removed", async () => {
  const saved = [{ _id: "same", b: 1, a: { y: 1, x: null } }, { _id: "changed", a: 1 }, { _id: "gone" }];
  const wanted = [{ _id: "same", a: { x: null, y: 1 }, b: 1, c: undefined }, { _id: "changed", a: 2 }, { _id: "new" }];
  const { send, gone } = await findChanges(wanted, saved);
  assert.deepEqual(send.map((r) => r._id), ["changed", "new"]);
  assert.deepEqual(gone, ["gone"]);
});

test("a large removal is refused", () => {
  assert.throws(() => checkRemovals("articles", 500, 1000));
  checkRemovals("events", 149, 20708);
});
