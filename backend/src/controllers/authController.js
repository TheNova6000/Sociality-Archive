const User = require('../models/User')
const bcrypt = require('bcryptjs')
const jwt = require('jsonwebtoken')

// REGISTER
const registerUser = async (req, res) => {
  try {
    const {name, email, password, topics, areas} = req.body

    if (!name || !email || !password) {
      return res.status(400).json({message: 'Name, email and password are required'})
    }
    if (password.length < 8) {
      return res.status(400).json({message: 'Password must have at least 8 characters'})
    }

    if (!topics?.length || !areas?.length) {
      return res.status(400).json({message: 'Choose at least one topic and one area'})
    }

    const existingUser = await User.findOne({email: String(email)})
    if (existingUser) {
      return res.status(400).json({message: 'Email already registered'})
    }

    const hashedPassword = await bcrypt.hash(password, 10)
    const user = new User({
      name,
      email,
      password: hashedPassword,
      topics,
      areas,
    })
    await user.save()

    res.status(201).json({message: 'User registered successfully'})
  } catch (err) {
    res.status(400).json({message: err.message})
  }
}

// LOGIN
const loginUser = async (req, res) => {
  try {
    const {email, password} = req.body

    if (!email || !password) {
      return res.status(400).json({message: 'Email and password are required'})
    }

    const user = await User.findOne({email: String(email)})
    if (!user) {
      return res.status(400).json({message: 'Invalid credentials'})
    }

    const isPasswordValid = await bcrypt.compare(password, user.password)
    if (!isPasswordValid) {
      return res.status(400).json({message: 'Invalid credentials'})
    }

    if (!user.isActive) {
      return res.status(403).json({message: 'This account is not active'})
    }

    const token = jwt.sign(
      {id: user._id, role: user.role},
      process.env.JWT_SECRET,
      {expiresIn: '1h'},
    )
    res.status(200).json({token})
  } catch (err) {
    res.status(500).json({message: 'Error logging in'})
  }
}

module.exports = {registerUser, loginUser}
