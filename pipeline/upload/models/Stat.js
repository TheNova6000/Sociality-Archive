// SCHEMA: the archive's counts (collection "stats").
// There is one document, with _id "latest": collected, set_aside, searchable, events.
const mongoose = require("../mongoose");

const statSchema = new mongoose.Schema(
  { _id: String },
  { collection: "stats", strict: false, versionKey: false, autoIndex: false, autoCreate: false },
);

module.exports = mongoose.model("Stat", statSchema);
