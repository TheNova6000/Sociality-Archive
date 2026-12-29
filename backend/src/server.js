const path = require('path')
require('dotenv').config({path: path.join(__dirname, '../../.env'), quiet: true})
const dns = require('dns')
const express = require('express')
const mongoose = require('mongoose')

const authRoutes = require('./routes/authRoutes')
const userRoutes = require('./routes/userRoutes')
const eventRoutes = require('./routes/eventRoutes')
const articleRoutes = require('./routes/articleRoutes')

// Only for laptops that can't find the Atlas address: use the DNS servers from .env
if (process.env.DNS_SERVERS) {
  dns.setServers(process.env.DNS_SERVERS.split(','))
}

const app = express()
const PORT = process.env.PORT || 3000

// Built-in middleware: reads JSON from the request into req.body
app.use(express.json())

// Routes
app.use('/api/auth', authRoutes)
app.use('/api/users', userRoutes)
app.use('/api/events', eventRoutes)
app.use('/api/articles', articleRoutes)

// No route matched
app.use((req, res) => {
  res.status(404).json({message: 'Route not found'})
})

// Error handling middleware, for example when the JSON is broken
app.use((err, req, res, next) => {
  console.log(err.message)
  res.status(err.status || 500).json({message: 'Something went wrong'})
})

// Connect to MongoDB Atlas first, then start the server
mongoose
  .connect(process.env.MONGODB_URI, {dbName: process.env.MONGODB_DB})
  .then(() => {
    console.log('MongoDB connected')
    app.listen(PORT, () => {
      console.log(`Server running at http://localhost:${PORT}`)
    })
  })
  .catch(err => {
    console.log('MongoDB connection failed:', err.message)
  })
