/* ============================================================
   SoundMind — Admin JS
   ============================================================ */

document.addEventListener("DOMContentLoaded", async () => {
  const user = requireAdmin();
  if (!user) return;

  await Promise.all([loadAnalytics(), loadUsers(), loadActivity()]);
});

// ─── Analytics ───
async function loadAnalytics() {
  try {
    const data = await apiCall("/admin/analytics");
    if (data.success) {
      const a = data.analytics;
      document.getElementById("stat-users").textContent = a.total_users;
      document.getElementById("stat-plays").textContent = a.total_plays;
      document.getElementById("stat-chats").textContent = a.total_chats;
      document.getElementById("stat-favs").textContent = a.total_favorites;
    }
  } catch {}
}

// ─── Users ───
async function loadUsers() {
  const tbody = document.getElementById("users-tbody");
  try {
    const data = await apiCall("/admin/users");
    if (data.success && data.users.length > 0) {
      tbody.innerHTML = data.users.map((u, i) => `
        <tr>
          <td style="color:var(--text-muted);">${i + 1}</td>
          <td><strong>${escHtml(u.full_name || "—")}</strong></td>
          <td style="color:var(--accent-gold);">@${escHtml(u.username)}</td>
          <td style="color:var(--text-secondary);">${escHtml(u.email)}</td>
          <td>${escHtml(u.favorite_genre || "—")}</td>
          <td>${escHtml(u.preferred_language || "Tamil")}</td>
          <td><span class="badge ${u.role === 'admin' ? 'badge-admin' : 'badge-user'}">${u.role || "user"}</span></td>
          <td style="color:var(--text-muted);font-size:12px;">${fmtDate(u.created_at)}</td>
        </tr>
      `).join("");
    } else {
      tbody.innerHTML = `<tr><td colspan="8" style="text-align:center;padding:32px;color:var(--text-muted);">No users registered yet.</td></tr>`;
    }
  } catch {
    tbody.innerHTML = `<tr><td colspan="8" style="text-align:center;padding:32px;color:var(--accent-red);">Failed to load users.</td></tr>`;
  }
}

// ─── Activity ───
async function loadActivity() {
  const playsTbody = document.getElementById("plays-tbody");
  const chatsTbody = document.getElementById("chats-tbody");

  try {
    const data = await apiCall("/admin/recent-activity");
    if (data.success) {
      // Plays
      const plays = data.recent_plays || [];
      if (plays.length > 0) {
        playsTbody.innerHTML = plays.map((p, i) => `
          <tr>
            <td style="color:var(--text-muted);">${i + 1}</td>
            <td style="color:var(--accent-gold);">@${escHtml(p.username)}</td>
            <td style="max-width:240px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;">${escHtml(p.title)}</td>
            <td style="color:var(--text-secondary);">${escHtml(p.channel)}</td>
            <td>${p.mood ? `<span class="mood-badge mood-${p.mood}">${p.mood}</span>` : "—"}</td>
            <td style="color:var(--text-muted);font-size:12px;">${fmtDate(p.played_at)}</td>
          </tr>
        `).join("");
      } else {
        playsTbody.innerHTML = `<tr><td colspan="6" style="text-align:center;padding:32px;color:var(--text-muted);">No plays recorded yet.</td></tr>`;
      }

      // Chats
      const chats = data.recent_chats || [];
      if (chats.length > 0) {
        chatsTbody.innerHTML = chats.map((c, i) => `
          <tr>
            <td style="color:var(--text-muted);">${i + 1}</td>
            <td style="color:var(--accent-gold);">@${escHtml(c.username)}</td>
            <td style="max-width:260px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;color:var(--text-secondary);">${escHtml(c.user_message)}</td>
            <td>${c.detected_mood ? `<span class="mood-badge mood-${c.detected_mood}">${c.detected_mood}</span>` : "—"}</td>
            <td style="color:var(--text-muted);font-size:12px;">${fmtDate(c.created_at)}</td>
          </tr>
        `).join("");
      } else {
        chatsTbody.innerHTML = `<tr><td colspan="5" style="text-align:center;padding:32px;color:var(--text-muted);">No chatbot activity yet.</td></tr>`;
      }
    }
  } catch {
    playsTbody.innerHTML = `<tr><td colspan="6" style="text-align:center;padding:32px;color:var(--accent-red);">Failed to load activity.</td></tr>`;
  }
}

// ─── Tab switching ───
function showTab(name) {
  document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
  document.querySelectorAll(".admin-tab").forEach(t => t.classList.remove("active"));
  document.getElementById(`panel-${name}`).classList.add("active");
  document.getElementById(`tab-${name}`).classList.add("active");
}

// ─── Date formatter ───
function fmtDate(raw) {
  if (!raw) return "—";
  try {
    const d = new Date(raw);
    if (isNaN(d)) return raw.split("T")[0] || raw.substring(0, 10);
    return d.toLocaleDateString("en-IN", { day: "2-digit", month: "short", year: "numeric" });
  } catch { return "—"; }
}
