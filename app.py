import streamlit as st
from streamlit_autorefresh import st_autorefresh
from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
import feedparser
import time

# 1. Page Config & Professional UI
st.set_page_config(page_title="Satyarth-AI 2.0 | Autonomous", page_icon="🛡️", layout="wide")

st.markdown("""
    <style>
    .report-card { background-color: white; padding: 20px; border-radius: 15px; border-left: 10px solid #ff4b4b; box-shadow: 0px 8px 16px rgba(0,0,0,0.1); color: black; margin-bottom: 15px; }
    .live-indicator { color: #2ecc71; font-weight: bold; animation: blinker 1.5s linear infinite; }
    @keyframes blinker { 50% { opacity: 0; } }
    </style>
    """, unsafe_allow_html=True)

# 2. Autonomous Refresh (Har 10 minute mein scan karega)
st_autorefresh(interval=10 * 60 * 1000, key="sentinel_refresh")

# 3. LLM Setup (SambaNova - Llama 3.3)
if "SAMBANOVA_API_KEY" in st.secrets:
    my_llm = LLM(
        model="openai/Meta-Llama-3.3-70B-Instruct", 
        base_url="https://api.sambanova.ai/v1",
        api_key=st.secrets["SAMBANOVA_API_KEY"]
    )
else:
    st.error("Sir, please Secrets mein API Key add kijiye!")
    st.stop()

# 4. Discovery Engine: Fetch Viral News (RSS)
def fetch_viral_news():
    # Google News India Viral Feed
    url = "https://news.google.com/rss/search?q=viral+news+india&hl=en-IN&gl=IN&ceid=IN:en"
    feed = feedparser.parse(url)
    return [entry.title for entry in feed.entries[:3]] # Top 3 topics analyze karenge

# 5. Search Tool
@tool('search_tool')
def search_tool(query: str):
    """Search internet for latest facts."""
    return DuckDuckGoSearchRun().run(query)[:2000]

# --- Main Dashboard ---
st.title("🛡️ Satyarth-AI 2.0: Autonomous Sentinel")
st.markdown(f'Status: <span class="live-indicator">● LIVE MONITORING ACTIVE</span>', unsafe_allow_html=True)
st.write("---")

# Session State to store alerts
if "alerts" not in st.session_state:
    st.session_state.alerts = []

# Autonomous Investigation Logic
with st.sidebar:
    st.header("🔍 Sentinel Logs")
    if st.button("Manual Force Scan"):
        topics = fetch_viral_news()
        for topic in topics:
            with st.spinner(f"Analyzing: {topic[:30]}..."):
                # Agents setup
                scout = Agent(role='Detective', goal=f'Verify {topic}', tools=[search_tool], llm=my_llm, backstory="Expert checker.")
                analyst = Agent(role='Forensic Analyst', goal='Verdict', llm=my_llm, backstory="Journalist.")
                
                crew = Crew(agents=[scout, analyst], tasks=[Task(description=f'Check {topic}', agent=scout, expected_output="Facts"), Task(description='Verdict', agent=analyst, expected_output="Final report")], verbose=False)
                
                result = crew.kickoff()
                
                # Red Flag Logic
                flag = "✅ VERIFIED"
                if "fake" in result.raw.lower() or "misleading" in result.raw.lower() or "ai-generated" in result.raw.lower():
                    flag = "🚩 RED FLAG: ALERT"
                
                st.session_state.alerts.insert(0, {"time": time.strftime("%H:%M"), "topic": topic, "verdict": result.raw, "flag": flag})

# --- Display Dashboard ---
col1, col2 = st.columns([1, 1])

for i, alert in enumerate(st.session_state.alerts):
    with st.expander(f"{alert['flag']} | {alert['time']} - {alert['topic'][:50]}..."):
        st.markdown(f'<div class="report-card"><b>Topic:</b> {alert["topic"]}<br><br><b>Forensic Verdict:</b><br>{alert["verdict"]}</div>', unsafe_allow_html=True)
