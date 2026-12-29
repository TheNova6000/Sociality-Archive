const Article = require('../models/Article')
const Event = require('../models/Event')

// GET ALL ARTICLES (newest first, 20 on a page)
const getAllArticles = async (req, res) => {
  try {
    const {topic, state} = req.query
    const page = Number(req.query.page) || 1
    const limit = 20

    const filter = {}
    if (topic) {
      filter.topic = topic
    }
    if (state) {
      filter.state = state
    }

    const total = await Article.countDocuments(filter)
    const articles = await Article.find(filter)
      .sort({published: -1, _id: 1})
      .skip((page - 1) * limit)
      .limit(limit)

    res.status(200).json({total, page, articles})
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

// SEARCH ARTICLES (case-insensitive)
// Example: /api/articles/search?q=hyderabad metro
const searchArticles = async (req, res) => {
  try {
    const {q = ''} = req.query

    // Remove special characters like + and *, because they have a meaning in $regex
    const text = q.replace(/[^\p{L}\p{N} ]/gu, ' ').trim()
    if (!text) {
      return res.status(400).json({message: 'Type something to search'})
    }
    const words = text.split(/\s+/)

    // The title must contain every word. $options: 'i' ignores capital letters
    const filter = {
      $and: words.map(word => ({title: {$regex: word, $options: 'i'}})),
    }

    const total = await Article.countDocuments(filter)
    const articles = await Article.find(filter).sort({published: -1}).limit(20)

    res.status(200).json({total, articles})
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

// CALENDAR: number of articles on each day of a month
// Example: /api/articles/calendar/2026-12
const getCalendar = async (req, res) => {
  try {
    const {month} = req.params
    const start = new Date(`${month}-01T00:00:00+05:30`)
    if (isNaN(start)) {
      return res.status(400).json({message: 'Month must look like 2026-12'})
    }
    const end = new Date(start.getTime() + 32 * 24 * 60 * 60 * 1000) // a little into the next month

    const articles = await Article.find({
      published: {$gte: start.toISOString().slice(0, 19), $lt: end.toISOString().slice(0, 19)},
    }).select('published -_id') // only the time; without the long links it is much faster

    const days = {}
    articles.forEach(article => {
      // UTC time + 5 hours 30 minutes = time in India
      const indianTime = new Date(new Date(article.published).getTime() + 330 * 60 * 1000)
      const day = indianTime.toISOString().slice(0, 10)
      if (day.startsWith(month)) {
        days[day] = (days[day] || 0) + 1
      }
    })

    res.status(200).json({month, days})
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

// COUNTS for the home page
const getStats = async (req, res) => {
  try {
    const articles = await Article.countDocuments()
    const events = await Event.countDocuments()
    res.status(200).json({articles, events})
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

module.exports = {getAllArticles, searchArticles, getCalendar, getStats}
