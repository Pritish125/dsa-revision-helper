import streamlit as st
import pandas as pd
from datetime import date

from data_manager import DataManager
from gemini_helper import GeminiHelper
from profile_fetcher import (
    fetch_leetcode_stats,
    fetch_leetcode_solved_list,
    fetch_lc_problem_tags,
)

st.set_page_config(page_title="DSA Tracker", page_icon="🧠", layout="wide",
                   initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Inter:wght@400;500;600;700&display=swap');

:root{
  --bg:      #1e1e1e;
  --sidebar: #1a1a1a;
  --surf:    #2d2d2d;
  --surf2:   #3a3a3a;
  --border:  #3d3d3d;
  --accent:  #569cd6;
  --green:   #4ec9b0;
  --yellow:  #dcdcaa;
  --red:     #f44747;
  --text:    #d4d4d4;
  --muted:   #9d9d9d;
  --mono:    'JetBrains Mono', monospace;
  --sans:    'Inter', sans-serif;
}

/* ── Kill white bar at top ── */
[data-testid="stAppViewContainer"] > div:first-child { display: none !important; }
[data-testid="stHeader"] { display: none !important; height: 0 !important; }
#stDecoration { display: none !important; }
.stAppHeader { display: none !important; }
header[data-testid="stHeader"] { display: none !important; }

/* ── Base ── */
*, *::before, *::after { box-sizing: border-box; margin: 0; }

html, body { background: #1e1e1e !important; }

[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="block-container"],
.main, section.main {
  background: #1e1e1e !important;
  color: #d4d4d4 !important;
  font-family: var(--sans) !important;
  font-size: 15px !important;
  padding-top: 0 !important;
}

[data-testid="block-container"] {
  padding-top: 2rem !important;
}

/* ── Sidebar — always visible, no collapse ── */
[data-testid="stSidebar"] {
  background: #1a1a1a !important;
  border-right: 1px solid #2a2a2a !important;
  min-width: 240px !important;
  max-width: 240px !important;
}
[data-testid="stSidebar"] > div { padding: 0 !important; }
[data-testid="stSidebar"] * { color: #d4d4d4 !important; font-family: var(--sans) !important; }

/* Hide collapse arrow button */
[data-testid="stSidebarCollapseButton"],
[data-testid="collapsedControl"],
button[kind="header"] { display: none !important; }

/* Hide default radio widget entirely */
[data-testid="stSidebar"] .stRadio { display: none !important; }
[data-testid="stSidebar"] .stButton > button {
  background: transparent !important;
  border: none !important;
  color: #9d9d9d !important;
  font-size: 14px !important;
  font-weight: 500 !important;
  text-align: left !important;
  padding: 10px 20px !important;
  border-radius: 0 !important;
  border-left: 3px solid transparent !important;
  width: 100% !important;
  transition: all .15s !important;
  box-shadow: none !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
  background: #252525 !important;
  color: #d4d4d4 !important;
  border-left-color: #3a3a3a !important;
}

/* ── All text globally ── */
p, span, div, label, li, td, th {
  color: #d4d4d4 !important;
  font-size: 14px;
}
h1 { font-size: 1.8rem !important; color: #d4d4d4 !important; font-weight: 700 !important; margin-bottom: .5rem !important; }
h2 { font-size: 1.5rem !important; color: #d4d4d4 !important; font-weight: 700 !important; }
h3 { font-size: 1.2rem !important; color: #d4d4d4 !important; font-weight: 600 !important; }
[data-testid="stMarkdownContainer"] p { font-size: 15px !important; line-height: 1.6; }
.stCaption, [data-testid="stCaptionContainer"] * { color: #9d9d9d !important; font-size: 13px !important; }

/* ── Inputs ── */
.stTextInput input, .stTextArea textarea, .stNumberInput input,
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea {
  background: #2d2d2d !important; border: 1px solid #454545 !important;
  color: #d4d4d4 !important; border-radius: 4px !important;
  font-family: var(--sans) !important; font-size: 14px !important; padding: 8px 12px !important;
}
.stTextInput input:focus, [data-baseweb="input"] input:focus {
  border-color: #569cd6 !important; outline: none !important;
  box-shadow: 0 0 0 1px #569cd6 !important;
}
.stTextInput label, .stTextArea label, .stNumberInput label,
.stSelectbox label, .stSlider label, .stCheckbox label,
[data-testid="stWidgetLabel"] * { color: #9d9d9d !important; font-size: 13px !important; }

/* ── Selectbox ── */
[data-baseweb="select"] > div {
  background: #2d2d2d !important; border: 1px solid #454545 !important;
  color: #d4d4d4 !important; border-radius: 4px !important;
}
[data-baseweb="select"] span, [data-baseweb="select"] div { color: #d4d4d4 !important; background: #2d2d2d !important; }
[data-baseweb="menu"] { background: #2d2d2d !important; border: 1px solid #454545 !important; }
[data-baseweb="menu"] li { color: #d4d4d4 !important; font-size: 14px !important; }
[data-baseweb="menu"] li:hover { background: #3a3a3a !important; }

/* ── Buttons ── */
.stButton > button {
  background: #2d2d2d !important; border: 1px solid #454545 !important;
  color: #d4d4d4 !important; border-radius: 4px !important;
  font-family: var(--sans) !important; font-weight: 500 !important;
  font-size: 14px !important; padding: 8px 16px !important;
  transition: all .15s !important;
}
.stButton > button:hover { background: #569cd6 !important; border-color: #569cd6 !important; color: #1e1e1e !important; }
[data-testid="stBaseButton-primary"] { background: #569cd6 !important; color: #1e1e1e !important; border-color: #569cd6 !important; font-weight: 600 !important; }

/* ── Metrics ── */
[data-testid="metric-container"] {
  background: #2d2d2d; border: 1px solid #3d3d3d; border-radius: 6px; padding: 16px 20px;
}
[data-testid="stMetricLabel"] * { color: #9d9d9d !important; font-size: 12px !important; text-transform: uppercase; letter-spacing: .07em; }
[data-testid="stMetricValue"] * { color: #569cd6 !important; font-family: var(--mono) !important; font-size: 1.8rem !important; font-weight: 700 !important; }

/* ── Tabs ── */
[data-baseweb="tab-list"] { background: transparent !important; border-bottom: 1px solid #3d3d3d; }
[data-baseweb="tab"] { background: transparent !important; color: #9d9d9d !important; font-size: 14px !important; font-weight: 500 !important; padding: 10px 20px !important; border: none !important; }
[aria-selected="true"] { color: #569cd6 !important; border-bottom: 2px solid #569cd6 !important; font-weight: 600 !important; }

/* ── Dataframe ── */
[data-testid="stDataFrame"] { border: 1px solid #3d3d3d; border-radius: 6px; overflow: hidden; }
[data-testid="stDataFrame"] * { color: #d4d4d4 !important; background: #2d2d2d !important; font-size: 13px !important; }
[data-testid="stDataFrame"] th { color: #9d9d9d !important; background: #252525 !important; font-size: 11px !important; text-transform: uppercase; letter-spacing: .06em; }

/* ── Diff split cards ── */
.diff-card {
  background: #2d2d2d;
  border: 1px solid #3d3d3d;
  border-radius: 6px;
  padding: 14px 16px;
  text-align: center;
  flex: 1;
}
.diff-card .diff-label { font-size: 11px; text-transform: uppercase; letter-spacing: .08em; color: #9d9d9d; margin-bottom: 6px; }
.diff-card .diff-num { font-family: 'JetBrains Mono', monospace; font-size: 1.6rem; font-weight: 700; }
.diff-easy   .diff-num { color: #4ec9b0; }
.diff-medium .diff-num { color: #dcdcaa; }
.diff-hard   .diff-num { color: #f44747; }

/* ── Alerts ── */
[data-testid="stAlert"] { background: #2d2d2d !important; border: 1px solid #3d3d3d !important; border-radius: 4px !important; }
[data-testid="stAlert"] * { color: #d4d4d4 !important; font-size: 14px !important; }

/* ── Badges ── */
.badge { display: inline-block; font-family: var(--mono); font-size: 11px; padding: 2px 8px; border-radius: 3px; font-weight: 600; }
.badge-easy   { background: #1a3a2a; color: #4ec9b0; }
.badge-medium { background: #3a3000; color: #dcdcaa; }
.badge-hard   { background: #3a1a1a; color: #f44747; }
.badge-topic  { background: #1a2a3a; color: #569cd6; }

.section-title {
  font-size: 11px; text-transform: uppercase; letter-spacing: .12em;
  color: #9d9d9d; margin: 18px 0 10px; font-weight: 600;
}

a.problem-link { color: #569cd6 !important; text-decoration: none; font-size: 14px !important; }
a.problem-link:hover { text-decoration: underline; color: #79b9e7 !important; }

/* ── Form ── */
[data-testid="stForm"] { background: #2d2d2d; border: 1px solid #3d3d3d; border-radius: 6px; padding: 20px; }

/* ── Divider ── */
hr { border: none; border-top: 1px solid #3d3d3d; margin: 16px 0; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #1e1e1e; }
::-webkit-scrollbar-thumb { background: #3a3a3a; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #569cd6; }

/* ── Hide chrome + sidebar toggle ── */
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
/* Hide the hamburger/arrow that collapses sidebar */
[data-testid="stSidebarCollapseButton"] { display: none !important; }
[data-testid="collapsedControl"] { display: none !important; }
/* Keep sidebar always shown */
[data-testid="stSidebar"][aria-expanded="false"] {
  display: flex !important;
  width: 240px !important;
  transform: none !important;
  visibility: visible !important;
}

/* ── Spinner ── */
[data-testid="stSpinner"] * { color: #569cd6 !important; }

/* ── Expander ── */
[data-testid="stExpander"] { background: #2d2d2d !important; border: 1px solid #3d3d3d !important; border-radius: 6px !important; }
[data-testid="stExpander"] summary * { color: #d4d4d4 !important; font-size: 14px !important; }
</style>
""", unsafe_allow_html=True)

# ── Init ─────────────────────────────────────────────────────
@st.cache_resource
def get_dm():
    return DataManager()

dm = get_dm()

PAGES = ["Dashboard", "Todo Board", "AI Suggestions", "Profile", "Settings"]
NAV   = {
    "Dashboard":      ("📊", "Dashboard"),
    "Todo Board":     ("✅", "Todo Board"),
    "AI Suggestions": ("🤖", "AI Suggestions"),
    "Profile":        ("👤", "LC Profile"),
    "Settings":       ("⚙️", "Settings"),
}

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

def badge(text, kind="topic"):
    return f'<span class="badge badge-{kind.lower()}">{text}</span>'

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:24px 20px 16px">
      <div style="font-family:'JetBrains Mono',monospace;font-size:1.15rem;font-weight:700;color:#569cd6;letter-spacing:.02em">🧠 DSA Tracker</div>
      <div style="font-size:11px;color:#555;margin-top:3px;letter-spacing:.08em;text-transform:uppercase">track · practice · improve</div>
    </div>
    """, unsafe_allow_html=True)

    # Custom nav buttons — inject per-button active style via unique CSS id
    for p in PAGES:
        icon, label = NAV[p]
        is_active = st.session_state.page == p
        btn_key = f"nav_{p}"
        # Inject scoped style for this button's active state
        if is_active:
            st.markdown(f"""
            <style>
            div[data-testid="stSidebar"] div[data-testid="stButton-{btn_key}"] button {{
                background: #252525 !important;
                color: #569cd6 !important;
                border-left: 3px solid #569cd6 !important;
                font-weight: 600 !important;
            }}
            </style>""", unsafe_allow_html=True)
        if st.button(f"{icon}  {label}", key=btn_key, use_container_width=True):
            st.session_state.page = p
            st.rerun()

    st.markdown('<div style="margin:0 20px;border-top:1px solid #2e2e2e;padding-top:16px;margin-top:12px"></div>',
                unsafe_allow_html=True)

    stats = dm.get_stats()
    lc    = dm.get_settings().get("leetcode_data") or {}
    easy  = lc.get("easySolved", 0)
    med   = lc.get("mediumSolved", 0)
    hard  = lc.get("hardSolved", 0)

    st.markdown(f"""
    <div style="padding:0 20px 20px">
      <div style="font-size:11px;color:#555;text-transform:uppercase;letter-spacing:.08em;margin-bottom:4px">Total Solved</div>
      <div style="font-family:'JetBrains Mono',monospace;font-size:2rem;color:#569cd6;font-weight:700;line-height:1">{stats["total"]}</div>
      <div style="display:flex;gap:14px;margin-top:10px">
        <div><div style="font-size:10px;color:#555">EASY</div><div style="font-family:'JetBrains Mono',monospace;color:#4ec9b0;font-size:13px;font-weight:600">{easy}</div></div>
        <div><div style="font-size:10px;color:#555">MED</div><div style="font-family:'JetBrains Mono',monospace;color:#dcdcaa;font-size:13px;font-weight:600">{med}</div></div>
        <div><div style="font-size:10px;color:#555">HARD</div><div style="font-family:'JetBrains Mono',monospace;color:#f44747;font-size:13px;font-weight:600">{hard}</div></div>
      </div>
      <div style="margin-top:10px;font-size:12px;color:#666">
        🔥 <span style="color:#dcdcaa">{stats["streak"]}d streak</span>
        &nbsp;·&nbsp;
        <span style="color:#ce9178">{stats["todo_pending"]} pending</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

# Also keep a hidden radio so session_state.page works as navigation key
page = st.session_state.page

# ════════════════════════════════════════════════════════════
#  DASHBOARD
# ════════════════════════════════════════════════════════════
if page == "Dashboard":
    st.markdown("## 📊 Dashboard")

    s  = dm.get_stats()
    lc = dm.get_settings().get("leetcode_data") or {}

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Solved", s["total"])
    c2.metric("Done Today",   s["done_today"])
    c3.metric("Streak",       f"{s['streak']}d 🔥")
    c4.metric("Pending",      s["todo_pending"])

    st.divider()

    # Difficulty split as custom cards
    st.markdown('<div class="section-title">LeetCode Difficulty Split</div>', unsafe_allow_html=True)
    if lc.get("totalSolved"):
        e, m, h = lc.get("easySolved", 0), lc.get("mediumSolved", 0), lc.get("hardSolved", 0)
        total   = lc.get("totalSolved", 1)
        dc1, dc2, dc3, dc4 = st.columns(4)
        with dc1:
            st.markdown(f'<div class="diff-card diff-easy"><div class="diff-label">Easy</div><div class="diff-num">{e}</div></div>', unsafe_allow_html=True)
        with dc2:
            st.markdown(f'<div class="diff-card diff-medium"><div class="diff-label">Medium</div><div class="diff-num">{m}</div></div>', unsafe_allow_html=True)
        with dc3:
            st.markdown(f'<div class="diff-card diff-hard"><div class="diff-label">Hard</div><div class="diff-num">{h}</div></div>', unsafe_allow_html=True)
        with dc4:
            st.markdown(f'<div class="diff-card"><div class="diff-label">Total</div><div class="diff-num" style="color:#569cd6">{total}</div></div>', unsafe_allow_html=True)
    else:
        st.caption("Sync your LeetCode profile to see the difficulty split.")

    st.divider()
    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown('<div class="section-title">Activity – Last 30 Days</div>', unsafe_allow_html=True)
        activity = dm.get_activity_data(30)
        if any(a["count"] > 0 for a in activity):
            df_act = pd.DataFrame(activity).set_index("date")
            st.bar_chart(df_act["count"], color="#569cd6", height=180)
        else:
            st.caption("No activity yet. Complete tasks from the Todo Board.")

    with col2:
        st.markdown('<div class="section-title">Topic Coverage</div>', unsafe_allow_html=True)
        td = dm.get_topic_distribution()
        if td:
            df_t = pd.DataFrame(list(td.items()), columns=["Topic", "Solved"])
            df_t = df_t.sort_values("Solved", ascending=False).head(8)
            st.dataframe(df_t, hide_index=True, width='stretch')
        else:
            st.caption("Sync LeetCode profile to see topic coverage.")

    st.divider()
    st.markdown('<div class="section-title">Recent Solved</div>', unsafe_allow_html=True)
    lc_solved = dm.get_lc_solved()
    if lc_solved:
        cols = st.columns(2)
        for i, p in enumerate(lc_solved[:10]):
            with cols[i % 2]:
                st.markdown(
                    f'<div style="padding:6px 0;border-bottom:1px solid #2e2e2e">'
                    f'<a href="{p.get("url","#")}" target="_blank" class="problem-link">{p.get("title","")}</a>'
                    f'</div>', unsafe_allow_html=True)
    else:
        st.caption("Sync your LeetCode profile to see solved problems.")

# ════════════════════════════════════════════════════════════
#  TODO BOARD
# ════════════════════════════════════════════════════════════
elif page == "Todo Board":
    st.markdown("## ✅ Todo Board")
    st.caption("AI-suggested problems land here. Click ○ to mark done, or re-sync your LC profile to auto-detect.")

    tasks   = dm.get_todo_tasks()
    pending = [t for t in tasks if not t.get("done")]
    done    = [t for t in tasks if t.get("done")]

    col_h1, col_h2 = st.columns([5, 1])
    with col_h1:
        st.markdown(f'<div class="section-title">Pending ({len(pending)})</div>', unsafe_allow_html=True)
    with col_h2:
        if done and st.button("Clear Done", width='stretch'):
            dm.clear_done_tasks()
            st.rerun()

    if not pending:
        st.info("🎉 No pending tasks. Go to **AI Suggestions** to generate today's problems.")
    else:
        for t in pending:
            diff  = t.get("difficulty", "Medium")
            topic = t.get("topic", "")
            url   = t.get("url", "#")
            title = t.get("title", "")
            added = t.get("added_date", "")

            cb, ci, cd = st.columns([0.4, 9, 0.5])
            with cb:
                if st.button("○", key=f"done_{title}", help="Mark done"):
                    dm.mark_todo_done(title)
                    st.rerun()
            with ci:
                st.markdown(
                    f'{badge(diff, diff.lower())} {badge(topic)} '
                    f'<a href="{url}" target="_blank" class="problem-link" '
                    f'style="font-size:15px;font-weight:600;margin-left:4px">{title}</a>'
                    f'<span style="color:#555;font-size:12px;margin-left:8px">{added}</span>',
                    unsafe_allow_html=True)
            with cd:
                if st.button("✕", key=f"del_{title}", help="Remove"):
                    dm.delete_todo_task(title)
                    st.rerun()

    if done:
        st.markdown(f'<div class="section-title" style="margin-top:28px">Completed ({len(done)})</div>',
                    unsafe_allow_html=True)
        for t in done[:20]:
            diff = t.get("difficulty", "Medium")
            auto = " 🔄" if t.get("auto_marked") else ""
            url  = t.get("url", "#")
            cu, ci2 = st.columns([0.4, 9.6])
            with cu:
                if st.button("✓", key=f"undone_{t['title']}", help="Mark pending"):
                    dm.mark_todo_undone(t["title"])
                    st.rerun()
            with ci2:
                st.markdown(
                    f'<div style="opacity:.45;font-size:14px">'
                    f'{badge(diff, diff.lower())} '
                    f'<a href="{url}" target="_blank" style="text-decoration:line-through;color:#666;font-size:14px">{t.get("title","")}</a>'
                    f'<span style="color:#555;font-size:12px;margin-left:6px">{t.get("done_date","")}{auto}</span>'
                    f'</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════
#  AI SUGGESTIONS
# ════════════════════════════════════════════════════════════
elif page == "AI Suggestions":
    st.markdown("## 🤖 AI Suggestions")

    settings = dm.get_settings()
    api_key  = settings.get("gemini_api_key", "")

    if not api_key:
        st.warning("⚠️ Add your **Gemini API key** in **Settings** first.  \n"
                   "Get one free at [aistudio.google.com](https://aistudio.google.com/app/apikey)")
        st.stop()

    gemini = GeminiHelper(api_key)

    with st.expander("⚙️ Options", expanded=True):
        c1, c2 = st.columns(2)
        with c1:
            count = st.slider("How many problems?", 3, 10, 5)
        with c2:
            add_to_todo = st.checkbox("Add to Todo Board automatically", value=True)

    if st.button("🚀  Generate Today's Problems", width='stretch', type="primary"):
        with st.spinner("Gemini is analysing your profile..."):
            lc_solved  = dm.get_lc_solved()
            lc_meta    = settings.get("leetcode_data") or {}
            topic_dist = dm.get_topic_distribution()
            weak       = dm.get_weak_topics()

            suggestions = gemini.get_suggestions(
                lc_solved=lc_solved, gfg_solved=[], lc_meta=lc_meta, gfg_meta={},
                topic_dist=topic_dist, weak_topics=weak, count=count,
                preferred_platform="LeetCode",
            )

        if not suggestions:
            err = getattr(gemini, "last_error", "Unknown error")
            st.error(f"Could not generate suggestions. Error: {err}")
        else:
            if add_to_todo:
                dm.add_todo_tasks(suggestions)
                st.success(f"✅ {len(suggestions)} problems added to your **Todo Board**!")
            else:
                st.success(f"✅ {len(suggestions)} suggestions generated.")

            st.divider()
            for i, s in enumerate(suggestions, 1):
                diff   = s.get("difficulty", "Medium")
                topic  = s.get("topic", "")
                url    = s.get("url", "#")
                title  = s.get("title", "")
                reason = s.get("reason", "")
                tags   = s.get("tags", [])

                st.markdown(
                    f'<div style="padding:14px 16px;background:#2d2d2d;border:1px solid #3d3d3d;'
                    f'border-left:3px solid #569cd6;border-radius:4px;margin-bottom:10px">'
                    f'<div style="display:flex;align-items:center;gap:8px;margin-bottom:6px">'
                    f'<span style="font-family:\'JetBrains Mono\',monospace;color:#555;font-size:11px">#{i:02d}</span>'
                    f'{badge(diff, diff.lower())} {badge(topic)}'
                    f'<a href="{url}" target="_blank" class="problem-link" style="font-size:15px;font-weight:600;margin-left:4px">{title}</a>'
                    f'</div>'
                    f'<div style="color:#9d9d9d;font-size:13px;margin-bottom:6px">{reason}</div>'
                    f'<div>' + "".join(f'{badge(tg)} ' for tg in tags) + f'</div></div>',
                    unsafe_allow_html=True)

    st.divider()
    st.markdown('<div class="section-title">Ask Gemini a DSA Question</div>', unsafe_allow_html=True)
    q = st.text_input("question", placeholder="e.g. Explain sliding window with an example",
                      label_visibility="collapsed")
    if st.button("Ask", key="ask_btn") and q.strip():
        with st.spinner("Thinking..."):
            ans = gemini.ask_dsa_question(q)
        st.markdown(ans)

# ════════════════════════════════════════════════════════════
#  PROFILE
# ════════════════════════════════════════════════════════════
elif page == "Profile":
    st.markdown("## 👤 LeetCode Profile")
    st.caption("Sync your profile to personalise AI suggestions and auto-detect solved problems.")

    if "lc_msg" not in st.session_state:
        st.session_state.lc_msg = None

    settings = dm.get_settings()
    lc_user  = st.text_input("LeetCode username", value=settings.get("leetcode_username", ""),
                              placeholder="e.g. tourist")

    col_a, col_b = st.columns(2)
    with col_a:
        sync_stats = st.button("Sync Stats Only", width='stretch')
    with col_b:
        full_sync  = st.button("Full Sync  (stats + solved list)", width='stretch', type="primary")

    if sync_stats or full_sync:
        if not lc_user.strip():
            st.session_state.lc_msg = ("error", "Enter your LeetCode username first.")
        else:
            with st.spinner("Fetching LeetCode stats..."):
                meta = fetch_leetcode_stats(lc_user.strip())
            if "error" in meta:
                st.session_state.lc_msg = ("error", f"LeetCode fetch failed: {meta['error']}")
            else:
                solved_list = []
                if full_sync:
                    with st.spinner("Fetching solved list..."):
                        solved_list = fetch_leetcode_solved_list(lc_user.strip())
                        for p in solved_list[:30]:
                            tags, diff = fetch_lc_problem_tags(p.get("slug", ""))
                            p["tags"] = tags
                            p["difficulty"] = diff
                dm.save_lc_solved(solved_list, meta)
                dm.update_settings({"leetcode_username": lc_user.strip()})
                st.session_state.lc_msg = ("success",
                    f"✅ Synced!  Total: {meta.get('totalSolved',0)}  •  "
                    f"Easy: {meta.get('easySolved',0)}  •  "
                    f"Medium: {meta.get('mediumSolved',0)}  •  "
                    f"Hard: {meta.get('hardSolved',0)}"
                    + (f"  •  {len(solved_list)} recent problems fetched" if solved_list else "")
                )

    if st.session_state.lc_msg:
        kind, text = st.session_state.lc_msg
        (st.success if kind == "success" else st.error)(text)

    lc = dm.get_settings().get("leetcode_data") or {}
    if lc.get("totalSolved"):
        last = dm.get_settings().get("last_lc_sync", "")
        st.caption(f"Last synced: {last[:16] if last else '—'}")

        # Difficulty cards
        e, m, h = lc.get("easySolved",0), lc.get("mediumSolved",0), lc.get("hardSolved",0)
        p1, p2, p3, p4 = st.columns(4)
        with p1: st.markdown(f'<div class="diff-card diff-easy"><div class="diff-label">Easy</div><div class="diff-num">{e}</div></div>', unsafe_allow_html=True)
        with p2: st.markdown(f'<div class="diff-card diff-medium"><div class="diff-label">Medium</div><div class="diff-num">{m}</div></div>', unsafe_allow_html=True)
        with p3: st.markdown(f'<div class="diff-card diff-hard"><div class="diff-label">Hard</div><div class="diff-num">{h}</div></div>', unsafe_allow_html=True)
        with p4: st.markdown(f'<div class="diff-card"><div class="diff-label">Total</div><div class="diff-num" style="color:#569cd6">{lc.get("totalSolved",0)}</div></div>', unsafe_allow_html=True)

        if lc.get("ranking"):
            st.caption(f"Global Ranking: #{lc['ranking']}")
        solved = dm.get_lc_solved()
        if solved:
            st.markdown(f'<div class="section-title">Recent solved ({len(solved)} fetched)</div>',
                        unsafe_allow_html=True)
            rows = [{"Title": p["title"], "URL": p.get("url",""),
                     "Tags": ", ".join(p.get("tags",[]))} for p in solved]
            st.dataframe(pd.DataFrame(rows), hide_index=True, width='stretch')

# ════════════════════════════════════════════════════════════
#  SETTINGS
# ════════════════════════════════════════════════════════════
elif page == "Settings":
    st.markdown("## ⚙️ Settings")

    settings = dm.get_settings()

    with st.form("settings_form"):
        st.markdown('<div class="section-title">API Keys</div>', unsafe_allow_html=True)
        gemini_key = st.text_input("Gemini API Key (free)",
                                    value=settings.get("gemini_api_key",""),
                                    type="password")
        st.caption("🔗 [Get free Gemini API key →](https://aistudio.google.com/app/apikey)")

        st.markdown('<div class="section-title" style="margin-top:20px">Preferences</div>',
                    unsafe_allow_html=True)
        daily_goal = st.number_input("Daily problem goal", 1, 20,
                                      value=settings.get("daily_goal", 3))

        if st.form_submit_button("💾  Save Settings", width='stretch', type="primary"):
            dm.update_settings({"gemini_api_key": gemini_key, "daily_goal": daily_goal})
            st.success("✅ Settings saved!")

    st.divider()
    st.markdown('<div class="section-title">Data Export</div>', unsafe_allow_html=True)
    tasks = dm.get_todo_tasks()
    if tasks:
        st.download_button("📥  Export Todo Tasks (CSV)",
                           pd.DataFrame(tasks).to_csv(index=False),
                           "dsa_tasks.csv", "text/csv", width='stretch')
    lc_s = dm.get_lc_solved()
    if lc_s:
        st.download_button("📥  Export LeetCode Solved (CSV)",
                           pd.DataFrame(lc_s).to_csv(index=False),
                           "lc_solved.csv", "text/csv", width='stretch')