
from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import Optional

# ── Dataclass for analysis results ───────────────────────────────────────────
@dataclass
class AnalysisResult:
    sentiment: str          # "positive" | "negative" | "neutral"
    sentiment_score: float  # 0.0–1.0 confidence
    primary_emotion: str    # e.g. "sadness", "joy", "anger" …
    emotion_scores: dict    # {emotion: score}
    mood_score: float       # 1–10 scale
    crisis_detected: bool   # True if self-harm keywords found
    crisis_keywords: list[str] = field(default_factory=list)


# ── Crisis keyword detection ──────────────────────────────────────────────────
CRISIS_KEYWORDS = [
    "suicide", "suicidal", "kill myself", "end my life", "want to die",
    "self harm", "self-harm", "cutting myself", "hurt myself", "no reason to live",
    "hopeless", "worthless", "can't go on", "give up on life",
]

def check_crisis(text: str) -> tuple[bool, list[str]]:
    lower = text.lower()
    found = [kw for kw in CRISIS_KEYWORDS if kw in lower]
    return bool(found), found


# ── Emotion → mood score mapping ─────────────────────────────────────────────
EMOTION_MOOD = {
    "joy":      9.0,
    "surprise": 6.5,
    "neutral":  5.5,
    "fear":     3.5,
    "disgust":  3.0,
    "anger":    2.5,
    "sadness":  2.0,
}

EMOTION_COLORS = {
    "joy":      "#4CAF50",
    "surprise": "#FF9800",
    "neutral":  "#9E9E9E",
    "fear":     "#9C27B0",
    "disgust":  "#795548",
    "anger":    "#F44336",
    "sadness":  "#2196F3",
}


# ── Transformer-based analyser (lazy-loaded) ──────────────────────────────────
_emotion_pipeline = None
_sentiment_pipeline = None

def _load_pipelines():
    global _emotion_pipeline, _sentiment_pipeline
    try:
        from transformers import pipeline
        _emotion_pipeline = pipeline(
            "text-classification",
            model="j-hartmann/emotion-english-distilroberta-base",
            return_all_scores=True,
            truncation=True,
        )
        _sentiment_pipeline = pipeline(
            "sentiment-analysis",
            model="distilbert-base-uncased-finetuned-sst-2-english",
            truncation=True,
        )
        return True
    except Exception:
        return False


# ── VADER fallback ────────────────────────────────────────────────────────────
def _vader_sentiment(text: str) -> tuple[str, float]:
    try:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        sia = SentimentIntensityAnalyzer()
        scores = sia.polarity_scores(text)
        compound = scores["compound"]
        if compound >= 0.05:
            return "positive", compound
        elif compound <= -0.05:
            return "negative", abs(compound)
        else:
            return "neutral", 0.5
    except Exception:
        return _rule_sentiment(text)


def _rule_sentiment(text: str) -> tuple[str, float]:
    """Ultra-simple keyword sentiment when nothing else is available."""
    pos_words = {"happy", "good", "great", "love", "wonderful", "joy", "excited", "hopeful", "thankful"}
    neg_words = {"sad", "bad", "terrible", "hate", "awful", "depressed", "anxious", "scared", "angry", "worried"}
    lower = set(text.lower().split())
    pos = len(lower & pos_words)
    neg = len(lower & neg_words)
    if pos > neg:
        return "positive", 0.7
    elif neg > pos:
        return "negative", 0.7
    return "neutral", 0.5


def _rule_emotion(text: str) -> dict:
    """Keyword-based emotion scoring fallback."""
    rules = {
        "joy":      ["happy", "joy", "excited", "great", "wonderful", "love", "amazing", "glad", "cheerful"],
        "sadness":  ["sad", "cry", "depressed", "lonely", "miss", "grief", "hopeless", "heartbroken"],
        "anger":    ["angry", "furious", "hate", "rage", "annoyed", "frustrated", "mad"],
        "fear":     ["scared", "afraid", "anxious", "worried", "nervous", "terrified", "panic"],
        "surprise": ["wow", "surprised", "unexpected", "shocked", "unbelievable"],
        "disgust":  ["disgusting", "gross", "awful", "horrible", "nasty"],
        "neutral":  [],
    }
    lower = text.lower()
    scores = {}
    for emotion, keywords in rules.items():
        scores[emotion] = sum(1 for kw in keywords if kw in lower)
    total = sum(scores.values()) or 1
    scores = {e: s / total for e, s in scores.items()}
    if max(scores.values()) == 0:
        scores["neutral"] = 1.0
    return scores


# ── Public API ────────────────────────────────────────────────────────────────
_pipelines_loaded: Optional[bool] = None

def analyse(text: str) -> AnalysisResult:
    global _pipelines_loaded

    # Crisis check
    crisis, crisis_kws = check_crisis(text)

    # Try to load pipelines once
    if _pipelines_loaded is None:
        _pipelines_loaded = _load_pipelines()

    # ── Transformer path ──────────────────────────────────────────────────────
    if _pipelines_loaded and _emotion_pipeline and _sentiment_pipeline:
        try:
            em_out = _emotion_pipeline(text[:512])[0]
            emotion_scores = {item["label"].lower(): round(item["score"], 4) for item in em_out}
            primary_emotion = max(emotion_scores, key=emotion_scores.get)

            sent_out = _sentiment_pipeline(text[:512])[0]
            sentiment = sent_out["label"].lower()  # "positive" / "negative"
            sentiment_score = round(sent_out["score"], 4)

            mood_score = _blend_mood(primary_emotion, emotion_scores, sentiment, sentiment_score)

            return AnalysisResult(
                sentiment=sentiment,
                sentiment_score=sentiment_score,
                primary_emotion=primary_emotion,
                emotion_scores=emotion_scores,
                mood_score=mood_score,
                crisis_detected=crisis,
                crisis_keywords=crisis_kws,
            )
        except Exception:
            pass  # fall through to rule-based

    # ── Rule-based fallback ───────────────────────────────────────────────────
    sentiment, sentiment_score = _vader_sentiment(text)
    emotion_scores = _rule_emotion(text)
    primary_emotion = max(emotion_scores, key=emotion_scores.get)
    mood_score = _blend_mood(primary_emotion, emotion_scores, sentiment, sentiment_score)

    return AnalysisResult(
        sentiment=sentiment,
        sentiment_score=sentiment_score,
        primary_emotion=primary_emotion,
        emotion_scores=emotion_scores,
        mood_score=mood_score,
        crisis_detected=crisis,
        crisis_keywords=crisis_kws,
    )


def _blend_mood(primary_emotion, emotion_scores, sentiment, sentiment_score) -> float:
    """Blend emotion-based mood with sentiment polarity → 1–10 score."""
    base = EMOTION_MOOD.get(primary_emotion, 5.0)
    # Sentiment nudge: +1 for positive, -1 for negative
    if sentiment == "positive":
        nudge = sentiment_score * 1.5
    elif sentiment == "negative":
        nudge = -sentiment_score * 1.5
    else:
        nudge = 0.0
    score = base + nudge
    return round(max(1.0, min(10.0, score)), 2)


def emotion_color(emotion: str) -> str:
    return EMOTION_COLORS.get(emotion, "#9E9E9E")
