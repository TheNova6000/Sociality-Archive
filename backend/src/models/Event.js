const mongoose = require('mongoose')

// One event = one news story, made from one or more articles
const eventSchema = new mongoose.Schema({
  _id: {
    type: String,
  },
  title: {
    type: String,
    required: true,
  },
  // Time of the first and the newest article (UTC)
  first: {
    type: String,
  },
  last: {
    type: String,
  },
  // Number of articles
  size: {
    type: Number,
  },
  topic: {
    type: String,
  },
  area: {
    type: String,
    enum: ['state', 'national', 'international'],
  },
  state: {
    type: String,
  },
  // Number of articles from each paper, like {"The Hindu": 3}
  papers: {
    type: Object,
  },
  // Results of our Python program, shown on the story page
  support: {
    type: Object,
  },
  news: {
    type: Number,
  },
  about: {
    type: Object,
  },
  bundles: {
    type: Object,
  },
  pieces: {
    type: Object,
  },
  why: {
    type: Object,
  },
})

module.exports = mongoose.model('Event', eventSchema)
