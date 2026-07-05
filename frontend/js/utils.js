/* ============================================================
   SoundMind — Shared Utilities
   ============================================================ */

const API_BASE = "http://127.0.0.1:8000/api";

// ─── Session helpers ───
function getSession() {
  try { return JSON.parse(sessionStorage.getItem("sm_user") || "null"); }
  catch { return null; }
}
function setSession(data) { sessionStorage.setItem("sm_user", JSON.stringify(data)); }
function clearSession() { sessionStorage.removeItem("sm_user"); }

function requireAuth(redirectTo = "login.html") {
  const user = getSession();
  if (!user) { window.location.href = redirectTo; return null; }
  return user;
}

function requireAdmin() {
  const user = getSession();
  if (!user || user.role !== "admin") { window.location.href = "login.html"; return null; }
  return user;
}

// ─── API helper ───
async function apiCall(endpoint, options = {}) {
  const defaults = { credentials: "include", headers: { "Content-Type": "application/json" } };
  const resp = await fetch(`${API_BASE}${endpoint}`, { ...defaults, ...options });
  return resp.json();
}

// ─── Alert helper ───
function showAlert(selector, type, message) {
  const el = document.querySelector(selector);
  if (!el) return;
  el.className = `alert alert-${type} show`;
  el.innerHTML = `<span>${type === "success" ? "✓" : "✕"}</span> ${message}`;
  setTimeout(() => el.classList.remove("show"), 4000);
}

function escHtml(str) {
  if (!str) return "";
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

// ─── Song card builder ───
function buildSongCard(song, opts = {}) {
  const { showFav = true } = opts;
  const thumb = song.thumbnail
    ? `<img class="song-thumb" src="${song.thumbnail}" alt="${escHtml(song.title)}" loading="lazy">`
    : `<div class="song-thumb-placeholder">🎵</div>`;

  return `
    <div class="song-card" data-video-id="${song.video_id}">
      <div class="song-thumb-wrap" style="position:relative;">
        ${thumb}
        <div class="song-overlay">
          <button class="play-btn" onclick="playSong(${JSON.stringify(song).replace(/"/g, '&quot;')})">▶</button>
          ${showFav ? `<button class="fav-btn" onclick="toggleFav(event, ${JSON.stringify(song).replace(/"/g, '&quot;')})">♥</button>` : ''}
        </div>
      </div>
      <div class="song-info">
        <div class="song-title">${escHtml(song.title)}</div>
        <div class="song-channel">${escHtml(song.channel)}</div>
      </div>
    </div>`;
}

function buildSmallSongCard(song) {
  const id = "song-" + Math.random().toString(36).substr(2, 9);

  const thumb = song.thumbnail
    ? `<img src="${song.thumbnail}" style="width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:6px;" loading="lazy">`
    : `<div style="width:100%;aspect-ratio:16/9;background:var(--bg-surface);border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:24px;">🎵</div>`;

  setTimeout(() => {
    const el = document.getElementById(id);
    if (el) {
      el.addEventListener("click", () => {
        console.log("Chatbot song clicked:", song);
        playSong(song);
      });
    }
  }, 0);

  return `
    <div id="${id}" style="background:var(--bg-surface);border:1px solid var(--border);border-radius:8px;overflow:hidden;cursor:pointer;">
      ${thumb}
      <div style="padding:8px;">
        <div style="font-size:11px;font-weight:600;line-height:1.4;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;">
          ${escHtml(song.title)}
        </div>
        <div style="font-size:10px;color:var(--text-muted);margin-top:2px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;">
          ${escHtml(song.channel)}
        </div>
      </div>
    </div>`;
}

// ─── YouTube IFrame Player API ───
let ytPlayer = null;
let ytReady = false;
let pendingVideoId = null;
let currentSong = null;
let isPlaying = false;

// Called automatically by YouTube IFrame API script
function onYouTubeIframeAPIReady() {
  ytPlayer = new YT.Player("yt-hidden-player", {
    height: "1",
    width: "1",
    playerVars: {
      autoplay: 0,
      controls: 0,
      disablekb: 1,
      fs: 0,
      rel: 0,
      modestbranding: 1
    },
    events: {
      onReady: () => {
        ytReady = true;
        if (pendingVideoId) {
          ytPlayer.loadVideoById(pendingVideoId);
          pendingVideoId = null;
        }
      },
      onStateChange: (e) => {
        if (e.data === YT.PlayerState.PLAYING) {
          isPlaying = true;
          updateBarState(true);
        } else if (e.data === YT.PlayerState.PAUSED || e.data === YT.PlayerState.ENDED) {
          isPlaying = false;
          updateBarState(false);
        }
      },
      onError: (event) => {
        console.log("🚨 YouTube player error code:", event.data);
        isPlaying = false;
        updateBarState(false);

        if (event.data === 150 || event.data === 101) {
        alert("This song cannot be played inside the website. Please try another song.");
  }
      },
    },
  });
}

function playSong(song) {
  currentSong = song;
  showMusicBar(song);

  if (ytReady && ytPlayer) {
    ytPlayer.loadVideoById(song.video_id);
  } else {
    pendingVideoId = song.video_id;
  }

  // Record play in backend
  apiCall("/music/play", {
    method: "POST",
    body: JSON.stringify({
      title: song.title,
      channel: song.channel,
      thumbnail: song.thumbnail,
      video_id: song.video_id,
      mood: song.mood || "",
    }),
  }).catch(() => {});
}

function pauseSong() {
  if (ytReady && ytPlayer) ytPlayer.pauseVideo();
}

function resumeSong() {
  if (ytReady && ytPlayer) ytPlayer.playVideo();
}

function stopSong() {
  if (ytReady && ytPlayer) ytPlayer.stopVideo();
  isPlaying = false;
  hideMusicBar();
}

// ─── Music Bar UI ───
function showMusicBar(song) {
  const bar = document.getElementById("music-bar");
  if (!bar) return;
  document.getElementById("bar-thumb").src = song.thumbnail || "";
  document.getElementById("bar-thumb").style.display = song.thumbnail ? "block" : "none";
  document.getElementById("bar-title").textContent = song.title || "";
  document.getElementById("bar-channel").textContent = song.channel || "";
  bar.classList.add("visible");
  updateBarState(true);
}

function hideMusicBar() {
  const bar = document.getElementById("music-bar");
  if (bar) bar.classList.remove("visible");
  currentSong = null;
}

function updateBarState(playing) {
  const btn = document.getElementById("bar-play-pause");
  if (btn) btn.textContent = playing ? "⏸" : "▶";
}

function barTogglePlay() {
  if (isPlaying) pauseSong();
  else resumeSong();
}

// ─── Favorites ───
let favSet = new Set();

async function loadFavSet() {
  try {
    const data = await apiCall("/user/favorites");
    if (data.success) favSet = new Set(data.favorites.map(f => f.video_id));
  } catch {}
}

async function toggleFav(evt, song) {
  if (evt) evt.stopPropagation();
  const btn = evt ? evt.currentTarget : null;
  if (favSet.has(song.video_id)) {
    await apiCall("/user/favorites/remove", { method: "DELETE", body: JSON.stringify({ video_id: song.video_id }) });
    favSet.delete(song.video_id);
    if (btn) { btn.classList.remove("active"); btn.title = "Add to favorites"; }
  } else {
    await apiCall("/user/favorites/add", { method: "POST", body: JSON.stringify(song) });
    favSet.add(song.video_id);
    if (btn) { btn.classList.add("active"); btn.title = "Remove from favorites"; }
  }
}

// ─── Sidebar active state ───
function setActiveNav(id) {
  document.querySelectorAll(".nav-item").forEach(el => el.classList.remove("active"));
  const el = document.getElementById(id);
  if (el) el.classList.add("active");
}

// ─── Logout ───
async function logout() {
  try { await apiCall("/auth/logout", { method: "POST" }); } catch {}
  if (ytPlayer) ytPlayer.stopVideo();
  clearSession();
  window.location.href = "index.html";
}
