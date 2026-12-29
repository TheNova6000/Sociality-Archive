// SCHEMA: one news article (collection "articles").
// Same collection as in backend/models, with the settings the import needs.
const mongoose = require("../mongoose");

const articleSchema = new mongoose.Schema(
  {
    _id: String, // the article's link, so the same article can't be saved twice
    title: String,
    excerpt: String,
    published: String, // UTC time as text, like 2026-12-20T13:43:42+00:00; null when the paper gave none
    source: String, // the paper
    owner: String, // the company that owns the paper
    type: String,
    topic: String, // like "sports", worked out by utils/topics.js
    area: String, // "state", "national" or "international"
    state: String, // like "Kerala"; null when the news is not about one state
    event: String, // the _id of its story; null when it belongs to none
    place: Number, // its position inside the story
  },
  {
    collection: "articles",
    strict: false, // keep fields the analysis adds later, even if they are not listed above
    strictQuery: false,
    versionKey: false, // no extra __v field
    autoIndex: false, // indexes are made on purpose, in services/importer.js
    autoCreate: false,
  },
);

// Indexes let MongoDB find records without reading the whole collection.
articleSchema.index({ event: 1, place: 1 }); // the articles of one story, in order
articleSchema.index({ published: -1 }); // the articles of one day, newest first

module.exports = mongoose.model("Article", articleSchema);
