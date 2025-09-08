const express = require("express");
const bodyParser = require("body-parser");
const cors = require("cors");
const path = require("path");      // Add path here

const app = express();             // Initialize app BEFORE using it

const PORT = 3000;

// Serve static files from public directory
app.use(express.static(path.join(__dirname, "../public")));  // Now app is defined

app.use(cors());
app.use(bodyParser.json());

// Your API routes, etc.
const routes = require("./routes");
app.use("/api", routes);

app.get("/", (req, res) => {
  res.sendFile(path.join(__dirname, "../public/index.html"));
});

app.listen(PORT, () => {
  console.log(`🚀 Server running at http://localhost:${PORT}`);
});
