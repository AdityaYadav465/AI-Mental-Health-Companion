

import streamlit as st

st.set_page_config(
    page_title="Serenity — AI Mental Health Companion",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
h1, h2, h3 { font-family: 'DM Serif Display', serif; }

.stApp { background: #F7F5F0; }

.chat-bubble-user {
    background: #2D4A3E;
    color: #E8F5E3;
    padding: 12px 18px;
    border-radius: 18px 18px 4px 18px;
    margin: 8px 0 8px 60px;
    font-size: 15px;
    line-height: 1.6;
}
.chat-bubble-bot {
    background: #FFFFFF;
    color: #2D3748;
    padding: 12px 18px;
    border-radius: 18px 18px 18px 4px;
    margin: 8px 60px 8px 0;
    font-size: 15px;
    line-height: 1.6;
    border: 1px solid #E8E4DC;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}
.emotion-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 500;
    margin: 2px;
}
.metric-card {
    background: white;
    border-radius: 14px;
    padding: 16px 20px;
    border: 1px solid #E8E4DC;
    text-align: center;
}
.sidebar-section {
    background: #2D4A3E;
    color: white;
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 12px;
}
</style>
""", unsafe_allow_html=True)

# ── Page routing via sidebar ──────────────────────────────────────────────────
from modules import chat_page, dashboard_page, journal_page, about_page
import database as db

db.init_db()

st.sidebar.markdown("## 🌿 Serenity")
st.sidebar.markdown("*Your AI Mental Health Companion*")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigate",
    ["💬 Chat", "📊 Mood Dashboard", "📓 Journal", "ℹ️ About"],
    label_visibility="collapsed",
)

st.sidebar.divider()
st.sidebar.markdown("**Session Stats**")
stats = db.get_session_stats()
st.sidebar.metric("Total Sessions", stats["total_sessions"])
st.sidebar.metric("Avg Mood Score", f"{stats['avg_mood']:.1f}/10")
st.sidebar.metric("Dominant Emotion", stats["dominant_emotion"])

if page == "💬 Chat":
    chat_page.render()
elif page == "📊 Mood Dashboard":
    dashboard_page.render()
elif page == "📓 Journal":
    journal_page.render()
elif page == "ℹ️ About":
    about_page.render()
