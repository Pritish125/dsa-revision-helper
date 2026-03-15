# 🧠 DSA Tracker

A personal desktop app to track your LeetCode progress, get AI-powered daily practice suggestions, and manage your DSA todo list — all in one place.

Built with Python, Streamlit, and Gemini 2.5 Flash.

---

## 📋 Requirements

- **Python 3.10 or higher** → https://python.org/downloads
  - ⚠️ During install, check **"Add Python to PATH"**
- **Internet connection** (for LeetCode sync and Gemini AI)

---

## ⚡ Installation

Open a terminal inside the DSA Tracker folder and run:

```
pip install streamlit requests pandas google-generativeai pywebview
```

---

## 🚀 Running the App

### Option A — In your browser (simplest)
```
streamlit run app.py
```
Opens at **http://localhost:8501**

### Option B — In a native desktop window
```
python desktop.py
```
Opens as a standalone window, no browser needed.

### Option C — Custom `dsa` command (run from anywhere)

Set this up once in an **admin terminal** (search `cmd` → Run as administrator):

```
echo @echo off > "C:\Windows\dsa.bat" && echo cd /d "YOUR_FOLDER_PATH" >> "C:\Windows\dsa.bat" && echo python desktop.py >> "C:\Windows\dsa.bat"
```

Replace `YOUR_FOLDER_PATH` with the actual path to this folder, e.g. `C:\Users\yourname\Desktop\DSA Tracker`

After that, just type `dsa` in any terminal to launch the app.

---

## 🔧 First-Time Setup (Inside the App)

### Step 1 — Add your Gemini API Key
1. Go to https://aistudio.google.com/app/apikey
2. Click **Create API Key** → copy it
3. In the app → **Settings** → paste the key → **Save Settings**

> The key is completely free. No credit card needed.

### Step 2 — Sync your LeetCode Profile
1. Go to **LC Profile** page
2. Enter your LeetCode username
3. Click **Full Sync** — fetches your stats and recent solved problems

### Step 3 — Generate Today's Problems
1. Go to **AI Suggestions**
2. Click **Generate Today's Problems**
3. Gemini analyses your profile and adds problems to your **Todo Board**

### Step 4 — Work Through Your Todo Board
1. Go to **Todo Board**
2. Click any problem title → opens on LeetCode in your browser
3. Solve it → come back → click **○** to mark it done
4. Or re-sync your LC profile and solved problems auto-mark ✅

---

## 📱 Pages Overview

| Page | What it does |
|---|---|
| 📊 **Dashboard** | Stats overview, activity chart, difficulty split, recent solved |
| ✅ **Todo Board** | Your daily problem list — pending and completed |
| 🤖 **AI Suggestions** | Gemini generates personalized problems based on your history |
| 👤 **LC Profile** | Sync your LeetCode stats and solved problem list |
| ⚙️ **Settings** | Gemini API key, daily goal, data export |

---

## 📁 File Structure

```
DSA Tracker/
├── app.py                 # Main UI (Streamlit)
├── data_manager.py        # Local data storage
├── gemini_helper.py       # Gemini AI integration
├── profile_fetcher.py     # LeetCode API
├── desktop.py             # Native window launcher
├── launch_desktop.bat     # Double-click launcher
├── make_icon.py           # Generates app icon
├── requirements.txt       # Python dependencies
├── assets/
│   └── icon.ico           # App icon
└── dsa_data.json          # Your data (auto-created on first run)
```

---

## 🔒 Privacy

All your data lives in `dsa_data.json` in this folder. Nothing is sent to any server except:
- **LeetCode API** — to fetch your public profile stats
- **Gemini API** — your solved problem list is sent to generate suggestions

No accounts, no cloud sync, no tracking.

---

## 🐛 Troubleshooting

| Problem | Fix |
|---|---|
| `python` not recognized | Reinstall Python and check "Add to PATH" |
| `streamlit` not found | Run `pip install streamlit` |
| App won't open in browser | Go to http://localhost:8501 manually |
| Port 8501 already in use | Run `streamlit run app.py --server.port 8502` |
| LeetCode sync fails | Rate-limited — wait 60 seconds and retry |
| Gemini gives no suggestions | Check API key in Settings — must be from aistudio.google.com |
| `dsa` command not found | Must run setup in **admin** terminal, then open a **new** terminal |
| Native window is blank | Streamlit takes ~4 seconds to boot — wait and it will load |

---

## 💡 Tips

- **Sync your profile weekly** to keep AI suggestions accurate
- Use **Sync Stats Only** for a quick update, **Full Sync** to refresh your solved list
- The **Ask Gemini** box on the AI Suggestions page works as a DSA tutor — ask anything
- `dsa_data.json` is your entire database — back it up to save your progress
- Export your todo list anytime via **Settings → Data Export**
