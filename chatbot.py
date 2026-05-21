"""
chatbot.py — Response generation engine.

Strategy:
  1. Try Anthropic API (if ANTHROPIC_API_KEY is set)
  2. Fall back to rule-based empathetic responses
"""

from __future__ import annotations
import os
import random
from nlp_engine import AnalysisResult

CRISIS_RESPONSE = """
I'm really concerned about what you've shared. Please know that you're not alone and help is available right now.

**Immediate Resources:**
- 🆘 **iCall (India):** 9152987821
- 🆘 **Vandrevala Foundation:** 1860-2662-345 (24/7)
- 🆘 **Crisis Text Line:** Text HOME to 741741
- 🆘 **International Association for Suicide Prevention:** https://www.iasp.info/resources/Crisis_Centres/

Your feelings are valid, and there are people trained to support you through this. Would you like to talk about what's been going on?
"""

# ── Rule-based responses by emotion ──────────────────────────────────────────
RESPONSES: dict[str, list[str]] = {
    "sadness": [
        "I hear you — feeling sad can be really heavy. It's okay to feel this way. Would you like to share more about what's been making you sad?",
        "Thank you for trusting me with this. Sadness is a natural part of being human. What's been on your mind lately?",
        "It sounds like you're going through a tough time. I'm here to listen. Can you tell me more about what's happening?",
        "I'm sorry you're feeling this way. Sometimes putting our feelings into words helps — what do you think is at the root of this sadness?",
    ],
    "anger": [
        "It sounds like something has really frustrated you. That's completely valid — anger often signals that something important to us has been threatened. What happened?",
        "I can sense the frustration in your words. Take a breath — I'm here. Would you like to talk through what's been making you feel this way?",
        "Anger can sometimes be a signal that our boundaries have been crossed. What do you think triggered this feeling?",
        "It's okay to feel angry. Let's slow down and unpack this together — what's the situation?",
    ],
    "fear": [
        "Feeling anxious or scared is really difficult. You're not alone in this. What's been worrying you most?",
        "I can hear that you're feeling frightened. Can you tell me more about what's causing this fear?",
        "Anxiety can feel overwhelming, but it's manageable. Let's talk through it — what feels most daunting right now?",
        "Fear is our mind trying to protect us, but sometimes it gets overwhelming. What specific situation is triggering this for you?",
    ],
    "joy": [
        "It's wonderful to hear that you're feeling good! What's been bringing you joy today?",
        "That's so great! Positive moments are worth celebrating. Tell me more about what's making you happy!",
        "I love hearing that! What's been going well for you lately?",
        "That positive energy is infectious! What's been the highlight of your day?",
    ],
    "neutral": [
        "How are you feeling overall today? Sometimes it helps to just check in with yourself.",
        "It sounds like things are steady. Is there anything particular on your mind you'd like to explore?",
        "I'm here for you. What would you like to talk about today?",
        "Sometimes just talking through everyday thoughts can be really helpful. What's been on your mind?",
    ],
    "surprise": [
        "Sounds like something unexpected happened! How are you feeling about it?",
        "Life can throw some real curveballs! How are you processing this?",
        "Unexpected things can be exciting or unsettling. Which way does this feel for you?",
    ],
    "disgust": [
        "It sounds like something has really bothered you on a deep level. Would you like to talk about what happened?",
        "That kind of reaction usually means something important to you was violated. What's going on?",
        "I understand — some things are genuinely hard to stomach. What's been troubling you?",
    ],
}

FOLLOW_UPS = [
    "How long have you been feeling this way?",
    "Have you been able to talk to anyone else about this?",
    "What does your support system look like right now?",
    "Is there anything that has helped you cope in the past?",
    "What would make you feel even just a little better right now?",
    "Have you been taking care of your basic needs — sleep, food, movement?",
    "Is there a small step you could take today to look after yourself?",
]

AFFIRMATIONS = [
    "Remember: it's okay to not be okay.",
    "You are stronger than you know.",
    "One step at a time — that's all you need.",
    "Reaching out takes courage. I'm proud of you for being here.",
    "Your feelings are valid, whatever they are.",
]


def _rule_based_response(analysis: AnalysisResult, history_len: int) -> str:
    if analysis.crisis_detected:
        return CRISIS_RESPONSE

    emotion = analysis.primary_emotion
    responses = RESPONSES.get(emotion, RESPONSES["neutral"])
    base = random.choice(responses)

    # Add follow-up question every few turns
    if history_len > 2 and history_len % 3 == 0:
        follow_up = random.choice(FOLLOW_UPS)
        base += f"\n\n*{follow_up}*"

    # Append affirmation occasionally
    if history_len > 1 and random.random() < 0.25:
        base += f"\n\n💚 *{random.choice(AFFIRMATIONS)}*"

    return base


def _anthropic_response(user_message: str, history: list[dict], analysis: AnalysisResult) -> str | None:
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        return None

    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)

        system_prompt = f"""You are Serenity, a compassionate AI mental health companion.
You provide emotional support, active listening, and evidence-based coping strategies.
You are NOT a replacement for professional therapy. If a user is in crisis, always provide crisis resources.

Current detected emotion: {analysis.primary_emotion}
Sentiment: {analysis.sentiment}
Mood score: {analysis.mood_score}/10
Crisis detected: {analysis.crisis_detected}

Guidelines:
- Be warm, empathetic, and non-judgmental
- Use reflective listening ("It sounds like...", "I hear that...")
- Ask one focused follow-up question at a time
- Suggest evidence-based strategies (CBT, mindfulness, journaling) when appropriate
- Keep responses concise (3–5 sentences) unless the user needs detailed support
- Always prioritize user safety — provide crisis resources if crisis_detected is True
"""

        messages = []
        for msg in history[-10:]:  # last 10 messages for context
            if msg["role"] in ("user", "assistant"):
                messages.append({"role": msg["role"], "content": msg["content"]})

        messages.append({"role": "user", "content": user_message})

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=500,
            system=system_prompt,
            messages=messages,
        )
        return response.content[0].text

    except Exception:
        return None


def generate_response(user_message: str, history: list[dict], analysis: AnalysisResult) -> str:
    # Try Anthropic API first
    api_response = _anthropic_response(user_message, history, analysis)
    if api_response:
        return api_response

    # Rule-based fallback
    return _rule_based_response(analysis, len(history))


def generate_journal_summary(content: str) -> str:
    """Generate a brief AI insight for a journal entry."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        return "Keep writing — self-reflection is a powerful tool for mental wellness. 💚"

    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=150,
            messages=[{
                "role": "user",
                "content": f"In 2-3 supportive sentences, provide a gentle insight about this journal entry. Be empathetic and encouraging:\n\n{content[:500]}"
            }]
        )
        return response.content[0].text
    except Exception:
        return "Your reflections show great self-awareness. Keep exploring your inner world. 💚"
