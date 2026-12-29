const mongoose = require('mongoose')

const userSchema = new mongoose.Schema({
  name: {
    type: String,
    required: true,
    minlength: 3,
  },
  email: {
    type: String,
    required: true,
    unique: true,
    lowercase: true,
    trim: true,
  },
  // The hashed password, never the real one
  password: {
    type: String,
    required: true,
  },
  role: {
    type: String,
    enum: ['user', 'admin'],
    default: 'user',
  },
  isActive: {
    type: Boolean,
    default: true,
  },
  // The tags the user follows, for "Your Feed"
  topics: {
    type: [String],
  },
  areas: {
    type: [String],
    enum: ['national', 'international'],
  },
  // The _id of each saved event
  savedEvents: {
    type: [String],
    ref: 'Event',
  },
  createdAt: {
    type: Date,
    default: Date.now,
  },
})

module.exports = mongoose.model('User', userSchema)
