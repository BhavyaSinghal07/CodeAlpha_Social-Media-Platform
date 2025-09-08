const express = require("express");
const db = require("./database");
const router = express.Router();

// Create user
router.post("/users", (req, res) => {
  const { username, bio } = req.body;
  db.run(
    "INSERT INTO users (username, bio) VALUES (?, ?)",
    [username, bio],
    function (err) {
      if (err) return res.status(400).json({ error: err.message });
      res.json({ id: this.lastID, username, bio });
    }
  );
});

// Get all users
router.get("/users", (req, res) => {
  db.all("SELECT * FROM users", [], (err, rows) => {
    if (err) return res.status(500).json({ error: err.message });
    res.json(rows);
  });
});

// Get all posts with username
router.get("/posts", (req, res) => {
  db.all(
    "SELECT posts.id, posts.content, posts.user_id, posts.created_at, users.username FROM posts JOIN users ON posts.user_id = users.id ORDER BY posts.created_at DESC",
    [],
    (err, rows) => {
      if (err) return res.status(500).json({ error: err.message });
      res.json(rows);
    }
  );
});

// Create post
router.post("/posts", (req, res) => {
  const { user_id, content } = req.body;
  db.run(
    "INSERT INTO posts (user_id, content) VALUES (?, ?)",
    [user_id, content],
    function (err) {
      if (err) return res.status(400).json({ error: err.message });
      res.json({ id: this.lastID, user_id, content });
    }
  );
});

// Get comments for a post
router.get("/posts/:post_id/comments", (req, res) => {
  const post_id = req.params.post_id;
  db.all(
    `SELECT comments.id, comments.comment, comments.created_at, comments.user_id, users.username 
     FROM comments JOIN users ON comments.user_id = users.id WHERE comments.post_id = ? ORDER BY comments.created_at ASC`,
    [post_id],
    (err, rows) => {
      if (err) return res.status(500).json({ error: err.message });
      res.json(rows);
    }
  );
});

// Add comment
router.post("/comments", (req, res) => {
  const { post_id, user_id, comment } = req.body;
  db.run(
    "INSERT INTO comments (post_id, user_id, comment) VALUES (?, ?, ?)",
    [post_id, user_id, comment],
    function (err) {
      if (err) return res.status(400).json({ error: err.message });
      res.json({ id: this.lastID, post_id, user_id, comment });
    }
  );
});

// Like post - updated to prevent duplicate likes
router.post("/likes", (req, res) => {
  const { post_id, user_id } = req.body;

  // Check if user already liked the post
  db.get(
    "SELECT 1 FROM likes WHERE post_id = ? AND user_id = ?",
    [post_id, user_id],
    (err, row) => {
      if (err) return res.status(500).json({ error: err.message });
      if (row) {
        // Like already exists
        return res.status(400).json({ error: "User already liked this post" });
      }

      // Insert like if not already liked
      db.run(
        "INSERT INTO likes (post_id, user_id) VALUES (?, ?)",
        [post_id, user_id],
        function (err) {
          if (err) return res.status(400).json({ error: err.message });
          res.json({ post_id, user_id });
        }
      );
    }
  );
});


// Get count of likes for a post
router.get("/posts/:post_id/likes", (req, res) => {
  const post_id = req.params.post_id;
  db.get(
    "SELECT COUNT(*) AS likeCount FROM likes WHERE post_id = ?",
    [post_id],
    (err, row) => {
      if (err) return res.status(500).json({ error: err.message });
      res.json({ likeCount: row.likeCount });
    }
  );
});

// Follow user
router.post("/follow", (req, res) => {
  const { follower_id, following_id } = req.body;
  db.run(
    "INSERT INTO followers (follower_id, following_id) VALUES (?, ?)",
    [follower_id, following_id],
    function (err) {
      if (err) return res.status(400).json({ error: err.message });
      res.json({ follower_id, following_id });
    }
  );
});

// Get followers of a user
router.get("/users/:user_id/followers", (req, res) => {
  const user_id = req.params.user_id;
  db.all(
    `SELECT users.id, users.username FROM followers 
     JOIN users ON followers.follower_id = users.id WHERE followers.following_id = ?`,
    [user_id],
    (err, rows) => {
      if (err) return res.status(500).json({ error: err.message });
      res.json(rows);
    }
  );
});

// Get users followed by a user
router.get("/users/:user_id/following", (req, res) => {
  const user_id = req.params.user_id;
  db.all(
    `SELECT users.id, users.username FROM followers 
     JOIN users ON followers.following_id = users.id WHERE followers.follower_id = ?`,
    [user_id],
    (err, rows) => {
      if (err) return res.status(500).json({ error: err.message });
      res.json(rows);
    }
  );
});

module.exports = router;
