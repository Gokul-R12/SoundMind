/* ============================================================
   SoundMind — Chatbot JS
   ============================================================ */

let userInitials = "U";
let isBotTyping = false;

document.addEventListener("DOMContentLoaded", async () => {
  const user = requireAuth();
  if (!user) return;

  userInitials = (user.full_name || user.username || "U")[0].toUpperCase();
  document.getElementById("sidebar-name").textContent = user.full_name || user.username;
  document.getElementById("sidebar-avatar").textContent = userInitials;

  await loadFavSet();

  // Show welcome bot message
  appendBotMessage(
    `Hey there! 👋 I'm <strong>MoodBot</strong>, your personal Tamil music companion.<br><br>
    Just tell me how you're feeling right now — in your own words — and I'll recommend the perfect Tamil songs for your mood! 🎵<br><br>
    <em>Try: "I'm feeling really happy today!" or "I'm stressed and need to relax."</em>`,
    null,
    []
  );
});

// ─── Key handler ───
function handleKey(e) {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
}

function autoResize(el) {
  el.style.height = "auto";
  el.style.height = Math.min(el.scrollHeight, 120) + "px";
}

// ─── Quick mood buttons ───
const moodMessages = {
  happy: "I'm feeling really happy and joyful today!",
  sad: "I'm feeling sad and a bit down.",
  energetic: "I'm super energetic and pumped up!",
  romantic: "I'm in a romantic mood.",
  calm: "I want something calm and peaceful.",
  stressed: "I'm feeling very stressed right now.",
  lonely: "I'm feeling lonely tonight.",
  nostalgic: "I'm feeling nostalgic, missing old times.",
  focused: "I need to focus and study.",
  angry: "I'm so angry and frustrated.",
};

function sendQuickMood(mood) {
  const input = document.getElementById("chat-input");
  input.value = moodMessages[mood] || `I'm feeling ${mood}`;
  sendMessage();
}

// ─── Send message ───
async function sendMessage() {
  if (isBotTyping) return;

  const input = document.getElementById("chat-input");
  const text = input.value.trim();
  if (!text) return;

  // Append user message
  appendUserMessage(text);
  input.value = "";
  input.style.height = "auto";

  // Show typing indicator
  isBotTyping = true;
  document.getElementById("send-btn").disabled = true;
  const typingId = appendTyping();

  try {
    const data = await apiCall("/chat/analyze", {
      method: "POST",
      body: JSON.stringify({ message: text }),
    });

    removeTyping(typingId);

    if (data.success) {
      appendBotMessage(data.reply, data.mood, data.songs || []);
    } else {
      appendBotMessage("Sorry, I had trouble understanding that. Please try again! 🙏", null, []);
    }
  } catch {
    removeTyping(typingId);
    appendBotMessage("I can't connect to the server right now. Please make sure the backend is running! ⚠️", null, []);
  } finally {
    isBotTyping = false;
    document.getElementById("send-btn").disabled = false;
    scrollToBottom();
  }
}

// ─── Append user message ───
function appendUserMessage(text) {
  const messages = document.getElementById("chat-messages");
  const row = document.createElement("div");
  row.className = "message-row user-row";
  row.innerHTML = `
    <div class="message-avatar user-msg-avatar">${escHtml(userInitials)}</div>
    <div class="message-bubble user-bubble">${escHtml(text)}</div>
  `;
  messages.appendChild(row);
  scrollToBottom();
}

// ─── Append bot message ───
function appendBotMessage(text, mood, songs) {
  const messages = document.getElementById("chat-messages");
  const row = document.createElement("div");
  row.className = "message-row";

  const moodBadge = mood
    ? `<span class="mood-badge mood-${mood}" style="margin-bottom:8px;display:inline-flex;">
        ${moodEmoji(mood)} ${mood}
       </span><br>`
    : "";

  const songCards = songs && songs.length > 0
    ? `<div class="message-songs">
        ${songs.map(s => buildSmallSongCard(s)).join("")}
       </div>`
    : "";

  row.innerHTML = `
    <div class="message-avatar bot-msg-avatar">🤖</div>
    <div class="message-bubble bot-bubble">
      ${moodBadge}
      <div>${text}</div>
      ${songCards}
    </div>
  `;
  messages.appendChild(row);
  scrollToBottom();
}

// ─── Typing indicator ───
function appendTyping() {
  const messages = document.getElementById("chat-messages");
  const id = "typing-" + Date.now();
  const row = document.createElement("div");
  row.className = "message-row";
  row.id = id;
  row.innerHTML = `
    <div class="message-avatar bot-msg-avatar">🤖</div>
    <div class="message-bubble bot-bubble">
      <div class="typing-dots">
        <span></span><span></span><span></span>
      </div>
    </div>
  `;
  messages.appendChild(row);
  scrollToBottom();
  return id;
}

function removeTyping(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

// ─── Scroll to bottom ───
function scrollToBottom() {
  const messages = document.getElementById("chat-messages");
  messages.scrollTop = messages.scrollHeight;
}

// ─── Clear chat ───
function clearChat() {
  const messages = document.getElementById("chat-messages");
  messages.innerHTML = "";
  appendBotMessage(
    "Chat cleared! 🧹 Tell me how you're feeling and I'll find the perfect Tamil songs for you.",
    null, []
  );
}

// ─── Mood emoji ───
function moodEmoji(mood) {
  const map = {
    happy: "😊", sad: "😢", stressed: "😰", calm: "🌿",
    energetic: "⚡", romantic: "💕", lonely: "🌙",
    nostalgic: "📻", focused: "🎯", angry: "🔥",
  };
  return map[mood] || "🎵";
}
