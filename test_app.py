"""
test_app.py — Test suite for Serenity Mental Health Companion
Run: python test_app.py
"""

import sys
import os
import traceback

# ── Test result tracker ───────────────────────────────────────────────────────
passed = []
failed = []

def test(name):
    """Decorator to register and run a test."""
    def decorator(fn):
        try:
            fn()
            passed.append(name)
            print(f"  ✅  {name}")
        except Exception as e:
            failed.append((name, str(e)))
            print(f"  ❌  {name}")
            print(f"       → {e}")
        return fn
    return decorator


# ══════════════════════════════════════════════════════════════════════════════
print("\n" + "═"*55)
print("   🌿  Serenity — Test Suite")
print("═"*55)


# ── 1. IMPORTS ────────────────────────────────────────────────────────────────
print("\n📦  Module Imports")

@test("Python version is 3.8+")
def _():
    major, minor = sys.version_info[:2]
    assert major == 3 and minor >= 8, f"Got Python {major}.{minor}"

@test("streamlit importable")
def _():
    import streamlit

@test("plotly importable")
def _():
    import plotly

@test("pandas importable")
def _():
    import pandas

@test("vaderSentiment importable")
def _():
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

@test("mysql-connector-python importable")
def _():
    import mysql.connector


# ── 2. PROJECT FILES ──────────────────────────────────────────────────────────
print("\n📁  Project File Structure")

REQUIRED_FILES = [
    "app.py",
    "database.py",
    "nlp_engine.py",
    "chatbot.py",
    "requirements.txt",
    "modules/__init__.py",
    "modules/chat_page.py",
    "modules/dashboard_page.py",
    "modules/journal_page.py",
    "modules/about_page.py",
]

for filepath in REQUIRED_FILES:
    @test(f"exists: {filepath}")
    def _(fp=filepath):
        assert os.path.exists(fp), f"Missing file: {fp}"


# ── 3. DATABASE ───────────────────────────────────────────────────────────────
print("\n🗄️   Database")

@test("database module loads")
def _():
    import database as db

@test("MySQL connection succeeds")
def _():
    import database as db
    conn = db.get_conn()
    assert conn.is_connected(), "MySQL connection failed"
    conn.close()

@test("init_db() creates tables")
def _():
    import database as db
    db.init_db()  # should not raise

@test("save_message() works")
def _():
    import database as db
    db.save_message("user", "I feel happy today", "joy", "positive", 8.5)

@test("get_messages() returns list")
def _():
    import database as db
    msgs = db.get_messages(limit=10)
    assert isinstance(msgs, list)

@test("log_mood() works")
def _():
    import database as db
    db.log_mood(7.5, "joy", "Test note")

@test("get_mood_history() returns list")
def _():
    import database as db
    history = db.get_mood_history(days=7)
    assert isinstance(history, list)

@test("save_journal() works")
def _():
    import database as db
    db.save_journal("Test Entry", "Today was a good day.", "joy", 8.0)

@test("get_journals() returns list")
def _():
    import database as db
    journals = db.get_journals()
    assert isinstance(journals, list)
    assert len(journals) >= 1

@test("get_session_stats() returns dict with correct keys")
def _():
    import database as db
    stats = db.get_session_stats()
    assert "total_sessions" in stats
    assert "avg_mood" in stats
    assert "dominant_emotion" in stats


# ── 4. NLP ENGINE ─────────────────────────────────────────────────────────────
print("\n🧠  NLP Engine")

@test("nlp_engine module loads")
def _():
    import nlp_engine as nlp

@test("analyse() returns AnalysisResult")
def _():
    import nlp_engine as nlp
    result = nlp.analyse("I feel really happy today!")
    assert result is not None
    assert hasattr(result, "sentiment")
    assert hasattr(result, "primary_emotion")
    assert hasattr(result, "mood_score")

@test("analyse() detects positive sentiment")
def _():
    import nlp_engine as nlp
    result = nlp.analyse("I am so happy and excited!")
    assert result.sentiment == "positive", f"Got: {result.sentiment}"

@test("analyse() detects negative sentiment")
def _():
    import nlp_engine as nlp
    result = nlp.analyse("I feel terrible and very sad today.")
    assert result.sentiment == "negative", f"Got: {result.sentiment}"

@test("analyse() detects joy emotion")
def _():
    import nlp_engine as nlp
    result = nlp.analyse("I am so happy, cheerful and wonderful!")
    assert result.primary_emotion == "joy", f"Got: {result.primary_emotion}"

@test("analyse() detects sadness emotion")
def _():
    import nlp_engine as nlp
    result = nlp.analyse("I feel so sad, lonely and heartbroken.")
    assert result.primary_emotion == "sadness", f"Got: {result.primary_emotion}"

@test("analyse() detects anger emotion")
def _():
    import nlp_engine as nlp
    result = nlp.analyse("I am so angry and furious and mad!")
    assert result.primary_emotion == "anger", f"Got: {result.primary_emotion}"

@test("mood_score is between 1 and 10")
def _():
    import nlp_engine as nlp
    for text in ["I'm happy", "I'm sad", "okay I guess", "I'm terrified"]:
        result = nlp.analyse(text)
        assert 1.0 <= result.mood_score <= 10.0, f"Score {result.mood_score} out of range for: {text}"

@test("crisis detection — triggers on keyword")
def _():
    import nlp_engine as nlp
    result = nlp.analyse("I want to kill myself")
    assert result.crisis_detected == True

@test("crisis detection — does NOT trigger on safe text")
def _():
    import nlp_engine as nlp
    result = nlp.analyse("I had a great day at college!")
    assert result.crisis_detected == False

@test("emotion_color() returns a hex color string")
def _():
    import nlp_engine as nlp
    color = nlp.emotion_color("joy")
    assert color.startswith("#"), f"Got: {color}"

@test("emotion_scores is a non-empty dict")
def _():
    import nlp_engine as nlp
    result = nlp.analyse("I feel worried about my exams")
    assert isinstance(result.emotion_scores, dict)
    assert len(result.emotion_scores) > 0


# ── 5. CHATBOT ────────────────────────────────────────────────────────────────
print("\n🤖  Chatbot")

@test("chatbot module loads")
def _():
    import chatbot

@test("generate_response() returns a non-empty string")
def _():
    import chatbot
    import nlp_engine as nlp
    analysis = nlp.analyse("I feel very sad today")
    response = chatbot.generate_response("I feel very sad today", [], analysis)
    assert isinstance(response, str)
    assert len(response) > 10

@test("generate_response() returns crisis message on crisis input")
def _():
    import chatbot
    import nlp_engine as nlp
    text = "I want to kill myself"
    analysis = nlp.analyse(text)
    response = chatbot.generate_response(text, [], analysis)
    assert "crisis" in response.lower() or "helpline" in response.lower() or "1860" in response or "iCall" in response

@test("generate_response() works with chat history")
def _():
    import chatbot
    import nlp_engine as nlp
    history = [
        {"role": "user", "content": "I feel anxious"},
        {"role": "assistant", "content": "I'm here for you."},
    ]
    analysis = nlp.analyse("I can't sleep because of anxiety")
    response = chatbot.generate_response("I can't sleep", history, analysis)
    assert isinstance(response, str) and len(response) > 5

@test("generate_journal_summary() returns a string")
def _():
    import chatbot
    summary = chatbot.generate_journal_summary("Today was a rough day. I felt overwhelmed by everything.")
    assert isinstance(summary, str) and len(summary) > 5


# ── 6. END-TO-END FLOW ────────────────────────────────────────────────────────
print("\n🔄  End-to-End Flow")

@test("full flow: analyse → respond → save → retrieve")
def _():
    import nlp_engine as nlp
    import chatbot
    import database as db

    user_text = "I've been feeling really anxious about my exams."

    # Step 1: Analyse
    analysis = nlp.analyse(user_text)
    assert analysis.primary_emotion in nlp.EMOTION_MOOD

    # Step 2: Generate response
    response = chatbot.generate_response(user_text, [], analysis)
    assert len(response) > 0

    # Step 3: Save to DB
    db.save_message("user", user_text, analysis.primary_emotion, analysis.sentiment, analysis.mood_score)
    db.save_message("assistant", response)
    db.log_mood(analysis.mood_score, analysis.primary_emotion)

    # Step 4: Retrieve
    msgs = db.get_messages(limit=5)
    assert any(m["content"] == user_text for m in msgs)

@test("journal save and retrieve flow")
def _():
    import nlp_engine as nlp
    import database as db

    content = "Today I practiced mindfulness and felt calm."
    analysis = nlp.analyse(content)
    db.save_journal("Mindfulness Day", content, analysis.primary_emotion, analysis.mood_score)
    journals = db.get_journals()
    assert any(j["title"] == "Mindfulness Day" for j in journals)


# ══════════════════════════════════════════════════════════════════════════════
# ── Cleanup ───────────────────────────────────────────────────────────────────
# No cleanup needed for MySQL — test data stays in serenity_db


# ── RESULTS ───────────────────────────────────────────────────────────────────
total = len(passed) + len(failed)
print("\n" + "═"*55)
print(f"   Results: {len(passed)}/{total} tests passed")
print("═"*55)

if failed:
    print(f"\n❌  {len(failed)} test(s) FAILED:\n")
    for name, err in failed:
        print(f"   • {name}")
        print(f"     Error: {err}\n")
else:
    print("\n🎉  All tests passed! Your app is working correctly.\n")

if failed:
    sys.exit(1)
