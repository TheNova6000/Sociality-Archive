const express = require('express')
const router = express.Router()
const {authenticateToken} = require('../middlewares/authenticateToken')
const {authorizeRoles} = require('../middlewares/roleAuthorization')

const {
  getProfile,
  updateProfile,
  changePassword,
  deleteProfile,
  getSavedEvents,
  saveEvent,
  removeSavedEvent,
  getAllUsers,
  getUserById,
  updateUser,
  deleteUser,
} = require('../controllers/userController')

// MY ACCOUNT: every logged-in user
router.get('/profile', authenticateToken, getProfile)
router.put('/profile', authenticateToken, updateProfile)
router.put('/change-password', authenticateToken, changePassword)
router.delete('/profile', authenticateToken, deleteProfile)


// SAVED EVENTS: every logged-in user
router.get('/saved', authenticateToken, getSavedEvents)
router.post('/saved/:eventId', authenticateToken, saveEvent)
router.delete('/saved/:eventId', authenticateToken, removeSavedEvent)

// ALL USERS: only admins
router.get('/', authenticateToken, authorizeRoles(['admin']), getAllUsers)
router.get('/:id', authenticateToken, authorizeRoles(['admin']), getUserById)
router.put('/:id', authenticateToken, authorizeRoles(['admin']), updateUser)
router.delete('/:id', authenticateToken, authorizeRoles(['admin']), deleteUser)

module.exports = router
