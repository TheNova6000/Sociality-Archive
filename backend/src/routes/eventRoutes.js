const express = require('express')
const router = express.Router()
const {
  getAllEvents,
  getLatestEvent,
  getFilters,
  getEventById,
} = require('../controllers/eventController')

// GET ALL EVENTS
router.get('/', getAllEvents)

// GET THE NEWEST EVENT
router.get('/latest', getLatestEvent)

// GET TOPICS AND STATES
router.get('/filters', getFilters)

// GET EVENT BY ID (last, or it would catch /latest and /filters)
router.get('/:id', getEventById)

module.exports = router
