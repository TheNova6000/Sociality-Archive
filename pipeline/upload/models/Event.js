// SCHEMA: one story, called "event" (collection "events").
// A story is a group of articles, often from several papers, about the same happening.
// Same collection as in backend/models, with the settings the import needs.
const mongoose = require("../mongoose");

const eventSchema = new mongoose.Schema(
  {
    _id: String, // 12 hex letters, made from the link of its first article
    first: String, // UTC time of its first report
    last: String, // UTC time of its newest report
    size: Number, // how many articles
    topic: String,
    area: String, // "state", "national" or "international"
    state: String, // like "Kerala"; null when the news is not about one state
  },
  {
    collection: "events",
    strict: false, // the analysis adds more: title, support, papers, pieces, timeline, why, ...
    strictQuery: false,
    versionKey: false,
    autoIndex: false,
    autoCreate: false,
  },
);

eventSchema.index({ last: -1 }); // newest stories first

module.exports = mongoose.model("Event", eventSchema);
