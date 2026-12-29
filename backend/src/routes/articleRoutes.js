const express = require('express')
const router = express.Router()
const {
  getAllArticles,
  searchArticles,
  getCalendar,
  getStats,
} = require('../controllers/articleController')

// GET ALL ARTICLES
router.get('/', getAllArticles)

// SEARCH ARTICLES
router.get('/search', searchArticles)

// NUMBER OF ARTICLES ON EACH DAY OF A MONTH
router.get('/calendar/:month', getCalendar)

// COUNTS
router.get('/stats', getStats)

module.exports = router
