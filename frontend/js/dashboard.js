/* ============================================================
   SoundMind — Dashboard JS
   ============================================================ */

document.addEventListener("DOMContentLoaded", async () => {
  const user = requireAuth();
  if (!user) return;

  // Set user info
  document.getElementById("welcome-name").textContent = user.full_name || user.username;
  document.getElementById("sidebar-name").textContent = user.full_name || user.username;
  document.getElementById("sidebar-avatar").textContent =
    (user.full_name || user.username || "U")[0].toUpperCase();

  // Load all sections in parallel
  await Promise.all([
    loadFavSet(),
    loadTrending(),
    loadRecommended(),
    loadRecentSongs(),
    loadFavorites(),
    loadStats(),
  ]);
});

// ─── Trending ───
async function loadTrending() {
  const grid = document.getElementById("trending-grid");
  grid.innerHTML = `<div style="grid-column:1/-1;text-align:center;padding:40px;color:var(--text-muted);"><div class="spinner" style="margin:0 auto 12px;"></div><p>Loading…</p></div>`;

  try {
    const data = await apiCall("/music/trending");
    if (data.success && data.songs.length > 0) {
      grid.innerHTML = data.songs.map(s => buildSongCard(s)).join("");
    } else {
      grid.innerHTML = emptyState("🎵", "No trending songs found. Check your YouTube API key.");
    }
  } catch {
    grid.innerHTML = emptyState("⚠️", "Failed to load. Is the backend running?");
  }
}

// ─── Recommended ───
async function loadRecommended(mood = "happy") {
  const grid = document.getElementById("recommended-grid");
  grid.innerHTML = `<div style="grid-column:1/-1;text-align:center;padding:40px;color:var(--text-muted);"><div class="spinner" style="margin:0 auto 12px;"></div></div>`;

  try {
    const data = await apiCall(`/music/recommendations?mood=${mood}`);
    if (data.success && data.songs.length > 0) {
      grid.innerHTML = data.songs.map(s => buildSongCard(s)).join("");
    } else {
      grid.innerHTML = emptyState("🎵", "No recommendations found.");
    }
  } catch {
    grid.innerHTML = emptyState("⚠️", "Failed to load recommendations.");
  }
}

// ─── Recent Songs ───
async function loadRecentSongs() {
  const grid = document.getElementById("recent-grid");

  try {
    const data = await apiCall("/user/recent-songs");
    if (data.success && data.songs.length > 0) {
      grid.innerHTML = `<div class="song-grid">${data.songs.map(s => buildSongCard(s, { showFav: false })).join("")}</div>`;
      document.getElementById("stat-recent").textContent = data.songs.length;
    } else {
      grid.innerHTML = emptyState("🕐", "No recently played songs. Start listening!");
      document.getElementById("stat-recent").textContent = "0";
    }
  } catch {
    grid.innerHTML = emptyState("⚠️", "Failed to load recent songs.");
  }
}

// ─── Favorites ───
async function loadFavorites() {
  const grid = document.getElementById("favorites-grid");

  try {
    const data = await apiCall("/user/favorites");
    if (data.success && data.favorites.length > 0) {
      grid.innerHTML = `<div class="song-grid">${data.favorites.slice(0, 8).map(s => buildSongCard(s)).join("")}</div>`;
      document.getElementById("stat-favs").textContent = data.favorites.length;
    } else {
      grid.innerHTML = emptyState("❤️", "No favorites yet. Heart songs you love!");
      document.getElementById("stat-favs").textContent = "0";
    }
  } catch {
    grid.innerHTML = emptyState("⚠️", "Failed to load favorites.");
  }
}

// ─── Stats ───
async function loadStats() {
  try {
    const data = await apiCall("/chat/history");
    if (data.success) {
      document.getElementById("stat-chats").textContent = data.history.length;
    }
  } catch {
    document.getElementById("stat-chats").textContent = "0";
  }
}

// ─── Search ───
async function doSearch() {
  const q = document.getElementById("search-input").value.trim();
  if (!q) return;

  const section = document.getElementById("search-results-section");
  const grid = document.getElementById("search-results");
  section.style.display = "block";
  grid.innerHTML = `<div style="grid-column:1/-1;text-align:center;padding:32px;color:var(--text-muted);"><div class="spinner" style="margin:0 auto 10px;"></div><p>Searching…</p></div>`;

  try {
    const data = await apiCall(`/music/search?q=${encodeURIComponent(q)}`);
    if (data.success && data.songs.length > 0) {
      grid.innerHTML = data.songs.map(s => buildSongCard(s)).join("");
    } else {
      grid.innerHTML = emptyState("🔍", "No results found for that query.");
    }
  } catch {
    grid.innerHTML = emptyState("⚠️", "Search failed.");
  }

  section.scrollIntoView({ behavior: "smooth", block: "start" });
}

function clearSearch() {
  document.getElementById("search-input").value = "";
  document.getElementById("search-results-section").style.display = "none";
}

// ─── Mood quick-search ───
function searchMood(mood) {
  loadRecommended(mood);
  document.getElementById("recommended-section").scrollIntoView({ behavior: "smooth" });
}

// ─── Scroll helper ───
function scrollToSection(id) {
  const el = document.getElementById(id);
  if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
}

// ─── Empty state helper ───
function emptyState(icon, msg) {
  return `<div style="grid-column:1/-1;" class="empty-state"><div class="empty-icon">${icon}</div><p>${msg}</p></div>`;
}
