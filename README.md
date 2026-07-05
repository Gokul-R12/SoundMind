# 🎵 SoundMind — Mood-Based Tamil Music Platform

SoundMind is a premium, AI-powered Tamil music recommendation web app. Users log in, describe how they feel, and get real Tamil song recommendations from YouTube based on their mood.

---

## 📁 Project Structure

```
SoundMind/
├── backend/
│   ├── app.py                  # Flask entry point
│   ├── config.py               # Env config loader
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example            # Env variable template
│   ├── db/
│   │   └── database.py         # MongoDB collections
│   ├── routes/
│   │   ├── auth_routes.py      # Register / Login / Forgot password
│   │   ├── user_routes.py      # Profile / Favorites / Recent songs
│   │   ├── music_routes.py     # Trending / Search / Recommendations / Play
│   │   ├── chat_routes.py      # Chatbot analyze / history
│   │   └── admin_routes.py     # Admin users / analytics / activity
│   └── services/
│       ├── youtube_service.py  # YouTube Data API v3 integration
│       └── mood_service.py     # Mood detection (keywords + VADER)
│
└── frontend/
    ├── index.html              # Landing page
    ├── register.html           # Registration page
    ├── login.html              # Login + Admin login
    ├── forgot_password.html    # Password recovery
    ├── dashboard.html          # Main user dashboard
    ├── chatbot.html            # AI Chatbot page
    ├── admin.html              # Admin control panel
    ├── css/
    │   └── style.css           # Full premium dark theme
    └── js/
        ├── utils.js            # Shared helpers (API, player, auth)
        ├── dashboard.js        # Dashboard page logic
        ├── chatbot.js          # Chatbot page logic
        └── admin.js            # Admin panel logic
```

---

## ⚙️ Prerequisites

- **Python 3.9+**
- **MongoDB** (local or Atlas)
- **YouTube Data API v3 Key** (from Google Cloud Console)
- **VS Code** (recommended)
- A modern browser (Chrome, Edge, Firefox)

---

## 🚀 Setup & Run

### Step 1 — Clone / Open project in VS Code

```bash
cd SoundMind
code .
```

---

### Step 2 — Set up Python virtual environment

Open a new VS Code terminal (`Ctrl + ~`) and run:

```bash
cd backend
python -m venv venv
```

**Activate the virtual environment:**

- **Windows:**
  ```bash
  venv\Scripts\activate
  ```
- **Mac / Linux:**
  ```bash
  source venv/bin/activate
  ```

You should see `(venv)` in your terminal prompt.

---

### Step 3 — Install Python dependencies

```bash
pip install -r requirements.txt
```

This installs: Flask, Flask-CORS, PyMongo, python-dotenv, requests, Werkzeug, vaderSentiment.

---

### Step 4 — Create your `.env` file

```bash
cp .env.example .env
```

Now open `.env` and fill in your values:

```env
YOUTUBE_API_KEY=AIza...your_actual_key_here
MONGO_URI=mongodb://localhost:27017/soundmind_db
SECRET_KEY=pick_a_long_random_secret_string_here
```

> **Getting a YouTube API Key:**
> 1. Go to https://console.cloud.google.com/
> 2. Create a project → Enable "YouTube Data API v3"
> 3. Go to Credentials → Create API Key
> 4. Paste it in your `.env`

---

### Step 5 — Start MongoDB

**If using local MongoDB:**

- **Windows:** MongoDB should be running as a service. Or run:
  ```bash
  mongod
  ```
- **Mac (Homebrew):**
  ```bash
  brew services start mongodb-community
  ```
- **Linux:**
  ```bash
  sudo systemctl start mongod
  ```

**If using MongoDB Atlas (cloud):**
- Replace `MONGO_URI` in `.env` with your Atlas connection string.

---

### Step 6 — Run the Flask backend

Make sure you're in the `backend/` folder with venv activated:

```bash
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:8000
 * Debug mode: on
```

✅ Backend is now running at `http://localhost:8000`

---

### Step 7 — Open the frontend

The frontend is plain HTML/CSS/JS — **no build step needed**.

**Option A — Open directly in browser:**
- Navigate to `SoundMind/frontend/`
- Double-click `index.html` to open in browser

**Option B — Use VS Code Live Server (recommended):**
1. Install the "Live Server" VS Code extension
2. Right-click `frontend/index.html` → **Open with Live Server**
3. It opens at `http://127.0.0.1:5500`

---

## 🧪 Testing the App

### Test 1 — Registration
1. Open `index.html` → click **Get Started**
2. Fill in all fields including recovery questions
3. Click **Create Account**
4. ✅ Should show success and redirect to login

### Test 2 — Login
1. Enter your username and password
2. Click **Sign In**
3. ✅ Should redirect to `dashboard.html`

### Test 3 — Dashboard
1. Check that trending Tamil songs load (requires YouTube API key)
2. Click **▶** on any song card
3. ✅ Player modal opens with YouTube embed
4. Click **♥** to add to favorites

### Test 4 — AI Chatbot
1. From dashboard, click **Open AI Chatbot**
2. Type: `I'm feeling really happy today!`
3. Click send (or press Enter)
4. ✅ MoodBot detects "happy" mood and recommends Tamil songs
5. Click on a recommended song to play it

### Test 5 — Forgot Password
1. Go to `login.html` → click **Forgot password?**
2. Enter your username and the recovery answers you registered with
3. ✅ Should verify and let you set a new password

### Test 6 — Admin Login
1. Go to `login.html` → click **Admin Login** (bottom right)
2. Username: `admin` | Password: `Admin@123`
3. ✅ Should redirect to `admin.html`
4. View users, plays, and chatbot activity

---

## 🔧 Common Errors & Fixes

| Error | Fix |
|-------|-----|
| `No songs loading` | Your YouTube API key is missing or invalid. Check `.env` |
| `CORS error in browser` | Backend not running. Run `python app.py` |
| `pymongo.errors.ServerSelectionTimeoutError` | MongoDB not running. Start `mongod` |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` with venv active |
| `Session not persisting` | Use Live Server or a local HTTP server (not `file://`) |
| `Login fails immediately` | Make sure backend is at port 8000, check `API_BASE` in `utils.js` |
| `Chatbot returns no songs` | YouTube API quota may be exhausted (10,000 units/day free) |
| `Admin login fails` | Default is `admin` / `Admin@123` — exact case |

---

## 🌐 API Endpoints Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | User login |
| POST | `/api/auth/admin-login` | Admin login |
| POST | `/api/auth/logout` | Logout |
| POST | `/api/auth/forgot-password/verify` | Verify security answers |
| POST | `/api/auth/reset-password` | Reset password |
| GET | `/api/user/profile` | Get current user profile |
| GET | `/api/user/recent-songs` | Get recent played songs |
| GET | `/api/user/favorites` | Get favorites |
| POST | `/api/user/favorites/add` | Add to favorites |
| DELETE | `/api/user/favorites/remove` | Remove from favorites |
| GET | `/api/music/trending` | Trending Tamil songs |
| GET | `/api/music/search?q=...` | Search YouTube |
| GET | `/api/music/recommendations?mood=...` | Mood-based recs |
| POST | `/api/music/play` | Record a song play |
| POST | `/api/chat/analyze` | Analyze mood + get songs |
| GET | `/api/chat/history` | Get chat history |
| GET | `/api/admin/users` | List all users (admin) |
| GET | `/api/admin/analytics` | Platform stats (admin) |
| GET | `/api/admin/recent-activity` | Recent plays + chats (admin) |

---

## 🗄️ MongoDB Collections

- **users** — user accounts with hashed passwords + recovery fields
- **recent_songs** — every song played, per user
- **favorites** — user favorites
- **chat_history** — chatbot messages, detected moods, recommended songs

---

## ✅ Verification

This is a **100% fresh rebuild** of SoundMind:
- No code copied from any previous broken version
- All files written from scratch
- Clean folder structure — no duplicates
- Correct field naming throughout (`video_id`, not `videoId`)
- All fetch URLs match backend routes exactly
- YouTube embed uses `https://www.youtube.com/embed/VIDEO_ID`
- Environment variables used for all secrets
- Passwords stored as hashed values only
- Error handling in all async frontend calls

---

Built with ❤️ for Tamil music lovers.
