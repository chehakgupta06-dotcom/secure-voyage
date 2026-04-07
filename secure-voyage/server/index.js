const express = require('express');
const cors = require('cors');
require("dotenv").config();
const mongoose = require('mongoose');
console.log("SERVER INDEX.JS IS RUNNING");
const app = express();
const port = process.env.PORT || 5000;
app.use(cors({
  origin: "http://localhost:3000"
}));
app.use(express.json());

// MongoDB connection (replace with your MongoDB URI)
mongoose.connect(process.env.MONGO_URL)
.then(() => {
  console.log("MongoDB Atlas Connected Successfully");
})
.catch((err) => {
  console.log("MongoDB Connection Error:", err);
});

const connection = mongoose.connection;
connection.once('open', () => {
  console.log('MongoDB database connection established successfully');
});

// Location Schema
const locationSchema = new mongoose.Schema({
  coordinates: {
    lat: Number,
    lng: Number
  },
  weather: Number,
  crimeRate: Number,
  recentIncidents: Number,
  possibleAssistance: Number,
  pollution: Number
});

const Location = mongoose.model("Location", locationSchema);

// Routes
app.get('/api/locations', async (req, res) => {
  try {
    const locations = await Location.find();
    res.json(locations);
  } catch (error) {
    res.status(400).json('Error: ' + error);
  }
});
app.get("/debug-db", (req, res) => {
  res.send("Debug route working");
});
app.get("/where-am-i", (req, res) => {
  res.json({
    dbName: mongoose.connection.name,
    host: mongoose.connection.host
  });
});
app.post('/api/locations', async (req, res) => {
  try {
    const newLocation = new Location(req.body);
    await newLocation.save();
    res.json('Location added!');
  } catch (error) {
    res.status(400).json('Error: ' + error);
  }
});
app.get("/test-route", (req, res) => {
  res.send("TEST ROUTE WORKING");
});
app.listen(port, () => {
  console.log(`Server is running on port: ${port}`);

});
