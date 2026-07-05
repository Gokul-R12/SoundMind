from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()

MOOD_KEYWORDS = {
    "happy": ["happy", "joy", "excited", "great", "amazing", "wonderful", "celebrate", "laugh", "fun", "cheerful", "fantastic", "awesome", "good mood", "elated"],
    "sad": ["sad", "cry", "crying", "tears", "depressed", "unhappy", "heartbroken", "miss", "lost", "grief", "sorrowful", "down", "blue", "miserable"],
    "stressed": ["stressed", "stress", "anxious", "anxiety", "worry", "worried", "tense", "pressure", "overwhelmed", "panic", "nervous", "hectic"],
    "calm": ["calm", "peaceful", "relax", "relaxed", "chill", "serene", "quiet", "gentle", "soft", "meditate", "tranquil", "at peace"],
    "energetic": ["energetic", "pumped", "energy", "hype", "hyped", "workout", "gym", "dance", "party", "run", "active", "fired up", "motivated"],
    "romantic": ["love", "romantic", "romance", "crush", "date", "heart", "affection", "relationship", "partner", "sweetheart", "infatuated", "smitten"],
    "lonely": ["lonely", "alone", "loneliness", "isolated", "nobody", "no one", "empty", "abandoned", "left out", "friendless", "solitude"],
    "nostalgic": ["nostalgic", "nostalgia", "memories", "remember", "old times", "childhood", "miss those days", "throwback", "past", "long ago", "reminisce"],
    "focused": ["focus", "study", "studying", "work", "concentrate", "productive", "exam", "deadline", "task", "coding", "reading", "deep work"],
    "angry": ["angry", "anger", "mad", "furious", "irritated", "frustrated", "rage", "annoyed", "upset", "hate", "resentful", "bitter"],
}

MOOD_QUERIES = {
    "happy": "happy tamil songs upbeat 2024",
    "sad": "sad tamil songs emotional melody",
    "stressed": "relaxing tamil songs stress relief",
    "calm": "peaceful tamil melody instrumental",
    "energetic": "tamil kuthu songs dance beats",
    "romantic": "romantic tamil songs love",
    "lonely": "emotional tamil songs loneliness",
    "nostalgic": "old classic tamil songs golden hits",
    "focused": "tamil instrumental study music concentration",
    "angry": "calming tamil songs soothing",
}

MOOD_REPLIES = {
    "happy": "Your happiness is contagious! 🌟 Here are some upbeat Tamil tracks to keep your vibe alive!",
    "sad": "I'm sorry you're feeling down. 💙 Let these soulful Tamil melodies be your comfort today.",
    "stressed": "Take a deep breath — you've got this! 🌿 Here are some relaxing Tamil tracks to ease your mind.",
    "calm": "What a beautiful state to be in. 🕊️ Let's keep that serenity going with these gentle Tamil melodies.",
    "energetic": "You're on fire! 🔥 Let's turn it up with some high-energy Tamil kuthu tracks!",
    "romantic": "Ah, love is in the air! 💕 Here are some beautiful Tamil love songs just for you.",
    "lonely": "You're not alone — music understands. 🤍 These emotional Tamil songs are with you.",
    "nostalgic": "Let's take a trip down memory lane. 🎶 Here are some classic Tamil golden hits for you.",
    "focused": "Locked in! 💻 Here's some Tamil instrumental music to keep you in the zone.",
    "angry": "It's okay to feel this way. 🌊 Let these calming Tamil songs help you breathe and reset.",
}


def detect_mood(text):
    """Detect mood from user text using keyword matching + VADER sentiment."""
    text_lower = text.lower()

    # First try keyword matching
    mood_scores = {}
    for mood, keywords in MOOD_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        if score > 0:
            mood_scores[mood] = score

    if mood_scores:
        return max(mood_scores, key=mood_scores.get)

    # Fallback to VADER sentiment
    scores = analyzer.polarity_scores(text)
    compound = scores["compound"]
    if compound >= 0.5:
        return "happy"
    elif compound >= 0.1:
        return "energetic"
    elif compound <= -0.5:
        return "sad"
    elif compound <= -0.1:
        return "stressed"
    else:
        return "calm"


def get_mood_query(mood):
    return MOOD_QUERIES.get(mood, "latest tamil songs 2024")


def get_mood_reply(mood):
    return MOOD_REPLIES.get(mood, "Here are some great Tamil songs for you! 🎵")
