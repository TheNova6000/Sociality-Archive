const mongoose = require('mongoose')

const articleSchema = new mongoose.Schema({
  // The link of the article
  _id: {
    type: String,
  },
  title: {
    type: String,
    required: true,
  },
  excerpt: {
    type: String,
  },
  // UTC time, like 2026-12-20T13:43:42+00:00
  published: {
    type: String,
  },
  source: {
    type: String,
  },
  owner: {
    type: String,
  },
  type: {
    type: String,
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
  // The _id of its event, and its position inside the event
  event: {
    type: String,
    ref: 'Event',
  },
  place: {
    type: Number,
  },
})

module.exports = mongoose.model('Article', articleSchema)
