const User = require('../models/User')
const Event = require('../models/Event')
const bcrypt = require('bcryptjs')

// returnDocument: 'after' is the new name of {new: true}: send back the changed user
// runValidators: true checks the rules of the schema also when updating

// ---------- For every logged-in user (own account) ----------

// GET MY PROFILE
const getProfile = async (req, res) => {
  try {
    const user = await User.findById(req.user.id).select('-password')
    if (!user) {
      return res.status(404).json({message: 'User not found'})
    }
    res.status(200).json(user)
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

// UPDATE MY NAME OR MY TAGS
const updateProfile = async (req, res) => {
  try {
    const {name, topics, areas} = req.body
    if (topics?.length === 0 || areas?.length === 0) {
      return res.status(400).json({message: 'Choose at least one topic and one area'})
    }

    const user = await User.findByIdAndUpdate(
      req.user.id,
      {name, topics, areas},
      {returnDocument: 'after', runValidators: true},
    ).select('-password')
    if (!user) {
      return res.status(404).json({message: 'User not found'})
    }
    res.status(200).json(user)
  } catch (err) {
    res.status(400).json({message: err.message})
  }
}

// CHANGE MY PASSWORD
const changePassword = async (req, res) => {
  try {
    const {currentPassword, newPassword} = req.body
    if (!currentPassword || !newPassword || newPassword.length < 8) {
      return res.status(400).json({message: 'New password must have at least 8 characters'})
    }

    const user = await User.findById(req.user.id)
    if (!user) {
      return res.status(404).json({message: 'User not found'})
    }

    const isPasswordValid = await bcrypt.compare(currentPassword, user.password)
    if (!isPasswordValid) {
      return res.status(400).json({message: 'Current password is wrong'})
    }

    user.password = await bcrypt.hash(newPassword, 10)
    await user.save()
    res.status(200).json({message: 'Password changed successfully'})
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

// DELETE MY ACCOUNT
const deleteProfile = async (req, res) => {
  try {
    const user = await User.findByIdAndDelete(req.user.id)
    if (!user) {
      return res.status(404).json({message: 'User not found'})
    }
    res.status(200).json({message: 'Account deleted successfully'})
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

// ---------- Saved events ----------

// GET MY SAVED EVENTS
const getSavedEvents = async (req, res) => {
  try {
    const user = await User.findById(req.user.id)
    if (!user) {
      return res.status(404).json({message: 'User not found'})
    }
    const events = await Event.find({_id: {$in: user.savedEvents}})
      .select('-bundles -pieces -why')
      .sort({last: -1})
    res.status(200).json({count: events.length, events})
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

// SAVE AN EVENT
const saveEvent = async (req, res) => {
  try {
    const event = await Event.findById(req.params.eventId)
    if (!event) {
      return res.status(404).json({message: 'Event not found'})
    }

    // $addToSet adds the id to the list, but never twice
    const user = await User.findByIdAndUpdate(
      req.user.id,
      {$addToSet: {savedEvents: req.params.eventId}},
      {returnDocument: 'after'},
    )
    if (!user) {
      return res.status(404).json({message: 'User not found'})
    }
    res.status(200).json({savedEvents: user.savedEvents})
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

// REMOVE A SAVED EVENT
const removeSavedEvent = async (req, res) => {
  try {
    // $pull takes the id out of the list
    const user = await User.findByIdAndUpdate(
      req.user.id,
      {$pull: {savedEvents: req.params.eventId}},
      {returnDocument: 'after'},
    )
    if (!user) {
      return res.status(404).json({message: 'User not found'})
    }
    res.status(200).json({savedEvents: user.savedEvents})
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

// ---------- Only for admins ----------

// GET ALL USERS
const getAllUsers = async (req, res) => {
  try {
    const users = await User.find().select('-password')
    res.status(200).json({
      count: users.length,
      users,
    })
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

// GET USER BY ID
const getUserById = async (req, res) => {
  try {
    const user = await User.findById(req.params.id).select('-password')
    if (!user) {
      return res.status(404).json({message: 'User not found'})
    }
    res.status(200).json(user)
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

// UPDATE USER
const updateUser = async (req, res) => {
  try {
    const {name, role, isActive} = req.body
    const user = await User.findByIdAndUpdate(
      req.params.id,
      {name, role, isActive},
      {returnDocument: 'after', runValidators: true},
    ).select('-password')
    if (!user) {
      return res.status(404).json({message: 'User not found'})
    }
    res.status(200).json(user)
  } catch (err) {
    res.status(400).json({message: err.message})
  }
}

// DELETE USER
const deleteUser = async (req, res) => {
  try {
    const user = await User.findByIdAndDelete(req.params.id)
    if (!user) {
      return res.status(404).json({message: 'User not found'})
    }
    res.status(200).json({message: 'User deleted successfully'})
  } catch (err) {
    res.status(500).json({message: err.message})
  }
}

module.exports = {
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
}
