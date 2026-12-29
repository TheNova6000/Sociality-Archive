const Event = require('../models/Event')
const Article = require('../models/Article')

// GET ALL EVENTS (with filtering, sorting and pages)
// Example: /api/events?day=2026-12-24&kind=stories&topic=sports&page=2
const getAllEvents = async (req, res) => {
  try {
    const {day, kind, topic, area, state} = req.query
    const page = Number(req.query.page) || 1
    const limit = 10

    // Filtering: add only what the user asked for
    const filter = {}
    if (topic) {
      filter.topic = topic
    }
    if (state) {
      filter.state = state
    }
    if (area === 'national') {
      filter.area = {$in: ['national', 'state']} // news of a state is also news of India
    } else if (area) {
      filter.area = area
    }

    // One day in India: from 00:00 to 24:00, changed to UTC like in the database
    if (day) {
      const start = new Date(`${day}T00:00:00+05:30`)
      if (isNaN(start)) {
        return res.status(400).json({message: 'Day must look like 2026-12-24'})
      }
      const end = new Date(start.getTime() + 24 * 60 * 60 * 1000)
      filter.last = {
        $gte: start.toISOString().slice(0, 19),
        $lt: end.toISOString().slice(0, 19),
      }
    }

    // Sorting: newest first
    let sort = {last: -1, _id: 1}

    if (kind === 'singles') {
      filter.size = 1 // only one article
    }
    if (kind === 'stories' || kind === 'onepaper') {
      filter.size = {$gte: 2} // two or more articles
      sort = {'support.owners': -1, size: -1, last: -1, _id: 1} // most papers first
    }
    if (kind === 'onepaper') {
      filter['support.owners'] = 1 // all articles from the same paper
    }

    const total = await Event.countDocuments(filter)
    const events = await Event.find(filter)
      .select('-bundles -pieces -why') // long fields, only needed for one event
      .sort(sort)
      .skip((page - 1) * limit)
      .limit(limit)

    res.status(200).json({total, page, events})
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

// GET THE NEWEST EVENT
const getLatestEvent = async (req, res) => {
  try {
    const event = await Event.findOne().sort({last: -1})
    if (!event) {
      return res.status(404).json({message: 'Event not found'})
    }
    res.status(200).json(event)
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

// GET THE NAMES FOR THE FILTER BUTTONS
const getFilters = async (req, res) => {
  try {
    const topics = await Event.distinct('topic')
    const states = await Event.distinct('state', {area: 'state'})
    res.status(200).json({topics, states})
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

// GET EVENT BY ID, with all its articles
const getEventById = async (req, res) => {
  try {
    const event = await Event.findById(req.params.id)
    if (!event) {
      return res.status(404).json({message: 'Event not found'})
    }
    const articles = await Article.find({event: req.params.id}).sort({place: 1})
    res.status(200).json({event, articles})
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

module.exports = {getAllEvents, getLatestEvent, getFilters, getEventById}
