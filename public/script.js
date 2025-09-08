const API_BASE = "/api";

// Helper selectors
const $ = (sel, el = document) => el.querySelector(sel);
const $$ = (sel, el = document) => Array.from(el.querySelectorAll(sel));
const createEl = (tag, cls) => {
  const el = document.createElement(tag);
  if (cls) el.className = cls;
  return el;
};

// Fetch JSON helper
async function getJSON(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const error = await res.json();
    throw new Error(error.error || "API error");
  }
  return res.json();
}

// Users
async function loadUsers() {
  try {
    const users = await getJSON(`${API_BASE}/users`);
    const usersList = $("#users");
    usersList.innerHTML = "";
    const postUserSelect = $("#postUserSelect");
    postUserSelect.innerHTML = "";

    users.forEach((user) => {
      const li = createEl("li");
      li.textContent = `${user.username} (${user.bio || "No bio"})`;
      usersList.appendChild(li);

      // Add to user select dropdown for posts
      const option = createEl("option");
      option.value = user.id;
      option.textContent = user.username;
      postUserSelect.appendChild(option);
    });
  } catch (e) {
    alert(e.message);
  }
}

async function createUser() {
  const username = $("#username").value.trim();
  const bio = $("#bio").value.trim();
  if (!username) return alert("Username required");
  try {
    await getJSON(`${API_BASE}/users`, {
      method: "POST",
      body: JSON.stringify({ username, bio }),
    });
    $("#username").value = "";
    $("#bio").value = "";
    await loadUsers();
  } catch (e) {
    alert("Error creating user: " + e.message);
  }
}

// Posts
async function loadPosts() {
  try {
    const posts = await getJSON(`${API_BASE}/posts`);
    const postsDiv = $("#posts");
    postsDiv.innerHTML = "";

    for (const post of posts) {
      const postDiv = createEl("div", "post");
      const contentP = createEl("p");
      contentP.textContent = post.content;
      postDiv.appendChild(contentP);

      const meta = createEl("div", "meta");
      meta.textContent = `Posted by ${post.username} on ${new Date(
        post.created_at
      ).toLocaleString()}`;
      postDiv.appendChild(meta);

      // Likes
      const likeBtn = createEl("button", "like-btn");
      likeBtn.innerHTML = '<i class="fas fa-thumbs-up"></i> Like';
      const likeCountSpan = createEl("span", "like-count");
      likeCountSpan.textContent = "Loading likes...";
      postDiv.appendChild(likeBtn);
      postDiv.appendChild(likeCountSpan);


      // Comments section
      const commentsSection = createEl("div", "comments-section");
      postDiv.appendChild(commentsSection);

      // Load likes count
      (async () => {
        const likeData = await getJSON(`${API_BASE}/posts/${post.id}/likes`);
        likeCountSpan.textContent = `${likeData.likeCount} Likes`;
      })();

      // Load comments
      async function loadComments() {
        commentsSection.innerHTML = "<strong>Comments:</strong><br>";
        const comments = await getJSON(
          `${API_BASE}/posts/${post.id}/comments`
        );
        comments.forEach((c) => {
          const cDiv = createEl("div", "comment");
          cDiv.textContent = `${c.username}: ${c.comment}`;
          commentsSection.appendChild(cDiv);
        });
        // Add new comment input
        const commentInput = createEl("input");
        commentInput.placeholder = "Write comment...";
        commentsSection.appendChild(commentInput);

        const commentBtn = createEl("button");
        commentBtn.textContent = "Add Comment";
        commentsSection.appendChild(commentBtn);

        commentBtn.onclick = async () => {
          const text = commentInput.value.trim();
          if (!text) return alert("Comment cannot be empty");
          const userId = parseInt($("#postUserSelect").value);
          if (!userId) return alert("Select a user to comment");
          try {
            await getJSON(`${API_BASE}/comments`, {
              method: "POST",
              body: JSON.stringify({
                post_id: post.id,
                user_id: userId,
                comment: text,
              }),
            });
            commentInput.value = "";
            await loadComments();
          } catch (e) {
            alert("Error adding comment: " + e.message);
          }
        };
      }
      await loadComments();

      // Like button click handler
      likeBtn.onclick = async () => {
        const userId = parseInt($("#postUserSelect").value);
        if (!userId) return alert("Select a user to like");
        try {
          await getJSON(`${API_BASE}/likes`, {
            method: "POST",
            body: JSON.stringify({ post_id: post.id, user_id: userId }),
          });
          // Update like count
          const likeData = await getJSON(
            `${API_BASE}/posts/${post.id}/likes`
          );
          likeCountSpan.textContent = `${likeData.likeCount} Likes`;
        } catch (e) {
          alert("Error liking post: " + e.message);
        }
      };

      postsDiv.appendChild(postDiv);
    }
  } catch (e) {
    alert(e.message);
  }
}

async function createPost() {
  const user_id = parseInt($("#postUserSelect").value);
  const content = $("#postContent").value.trim();
  if (!user_id) return alert("Select a user for the post");
  if (!content) return alert("Post content cannot be empty");
  try {
    await getJSON(`${API_BASE}/posts`, {
      method: "POST",
      body: JSON.stringify({ user_id, content }),
    });
    $("#postContent").value = "";
    await loadPosts();
  } catch (e) {
    alert("Error creating post: " + e.message);
  }
}

// Initialization
document.getElementById("createUserBtn").addEventListener("click", createUser);
document.getElementById("createPostBtn").addEventListener("click", createPost);

(async () => {
  await loadUsers();
  await loadPosts();
})();
