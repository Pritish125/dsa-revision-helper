import json
import os
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional

DATA_FILE = "dsa_data.json"

DEFAULT_DATA = {
    "problems": [],       # manually logged / AI suggested tasks
    "synced_lc": [],      # full solved list from LeetCode
    "synced_gfg": [],     # full solved list from GFG
    "todo_tasks": [],     # AI-suggested daily tasks (todo board)
    "settings": {
        "gemini_api_key": "",
        "daily_goal": 3,
        "preferred_platform": "Mixed",
        "leetcode_username": "",
        "gfg_username": "",
        "leetcode_data": None,
        "gfg_data": None,
        "last_lc_sync": None,
        "last_gfg_sync": None,
    }
}


class DataManager:
    def __init__(self, filepath: str = DATA_FILE):
        self.filepath = filepath
        self._data = self._load()

    def _load(self) -> dict:
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r") as f:
                    d = json.load(f)
                for key, val in DEFAULT_DATA.items():
                    if key not in d:
                        d[key] = val.copy() if isinstance(val, dict) else list(val)
                return d
            except Exception:
                pass
        return json.loads(json.dumps(DEFAULT_DATA))

    def _save(self):
        with open(self.filepath, "w") as f:
            json.dump(self._data, f, indent=2)

    # ── Settings ──────────────────────────────────────────────────────────────
    def get_settings(self) -> dict:
        return self._data.get("settings", {})

    def update_settings(self, updates: dict):
        self._data["settings"].update(updates)
        self._save()

    # ── Synced Problems ───────────────────────────────────────────────────────
    def save_lc_solved(self, problems: list, meta: dict):
        self._data["synced_lc"] = problems
        self._data["settings"]["leetcode_data"] = meta
        self._data["settings"]["last_lc_sync"] = datetime.now().isoformat()
        self._auto_mark_todo_done()
        self._save()

    def save_gfg_solved(self, problems: list, meta: dict):
        self._data["synced_gfg"] = problems
        self._data["settings"]["gfg_data"] = meta
        self._data["settings"]["last_gfg_sync"] = datetime.now().isoformat()
        self._auto_mark_todo_done()
        self._save()

    def get_lc_solved(self) -> list:
        return self._data.get("synced_lc", [])

    def get_gfg_solved(self) -> list:
        return self._data.get("synced_gfg", [])

    def get_all_solved_titles(self) -> set:
        titles = set()
        for p in self._data.get("synced_lc", []):
            titles.add(p.get("title", "").lower().strip())
        for p in self._data.get("synced_gfg", []):
            titles.add(p.get("title", "").lower().strip())
        return titles

    # ── Todo Tasks ────────────────────────────────────────────────────────────
    def get_todo_tasks(self) -> list:
        return self._data.get("todo_tasks", [])

    def add_todo_tasks(self, tasks: list):
        existing_titles = {t["title"].lower() for t in self._data.get("todo_tasks", [])}
        for t in tasks:
            if t["title"].lower() not in existing_titles:
                t["added_date"] = str(date.today())
                t["done"] = False
                self._data["todo_tasks"].append(t)
        self._auto_mark_todo_done()
        self._save()

    def mark_todo_done(self, title: str):
        for t in self._data["todo_tasks"]:
            if t["title"].lower() == title.lower():
                t["done"] = True
                t["done_date"] = str(date.today())
        self._save()

    def mark_todo_undone(self, title: str):
        for t in self._data["todo_tasks"]:
            if t["title"].lower() == title.lower():
                t["done"] = False
                t.pop("done_date", None)
        self._save()

    def delete_todo_task(self, title: str):
        self._data["todo_tasks"] = [
            t for t in self._data["todo_tasks"]
            if t["title"].lower() != title.lower()
        ]
        self._save()

    def clear_done_tasks(self):
        self._data["todo_tasks"] = [
            t for t in self._data["todo_tasks"] if not t.get("done")
        ]
        self._save()

    def _auto_mark_todo_done(self):
        solved = self.get_all_solved_titles()
        for t in self._data.get("todo_tasks", []):
            if t["title"].lower().strip() in solved and not t.get("done"):
                t["done"] = True
                t["done_date"] = str(date.today())
                t["auto_marked"] = True

    # ── Stats ─────────────────────────────────────────────────────────────────
    def get_stats(self) -> dict:
        lc_meta = self._data["settings"].get("leetcode_data") or {}
        gfg_meta = self._data["settings"].get("gfg_data") or {}

        lc_total = lc_meta.get("totalSolved", 0) or 0
        gfg_total = 0
        total = lc_total

        lc_easy   = lc_meta.get("easySolved",   0) or 0
        lc_med    = lc_meta.get("mediumSolved",  0) or 0
        lc_hard   = lc_meta.get("hardSolved",    0) or 0

        tasks = self._data.get("todo_tasks", [])
        done_today = sum(
            1 for t in tasks
            if t.get("done") and t.get("done_date") == str(date.today())
        )
        todo_pending = sum(1 for t in tasks if not t.get("done"))

        return {
            "total": total,
            "lc_total": lc_total,
            "gfg_total": gfg_total,
            "easy":   lc_easy,
            "medium": lc_med,
            "hard":   lc_hard,
            "done_today": done_today,
            "todo_pending": todo_pending,
            "streak": self._calc_streak(),
        }

    def _calc_streak(self) -> int:
        done_dates = set()
        for t in self._data.get("todo_tasks", []):
            if t.get("done") and t.get("done_date"):
                done_dates.add(t["done_date"])
        streak = 0
        check = date.today()
        while str(check) in done_dates:
            streak += 1
            check -= timedelta(days=1)
        return streak

    def get_topic_distribution(self) -> dict:
        dist: Dict[str, int] = {}
        for p in self._data.get("synced_lc", []):
            for tag in p.get("tags", []):
                dist[tag] = dist.get(tag, 0) + 1
        return dist

    def get_weak_topics(self, top_n: int = 5) -> list:
        dist = self.get_topic_distribution()
        if not dist:
            return []
        sorted_topics = sorted(dist.items(), key=lambda x: x[1])
        return [t[0] for t in sorted_topics[:top_n]]

    def get_activity_data(self, days: int = 30) -> list:
        activity: Dict[str, int] = {}
        for t in self._data.get("todo_tasks", []):
            if t.get("done") and t.get("done_date"):
                d = t["done_date"]
                activity[d] = activity.get(d, 0) + 1

        result = []
        for i in range(days):
            d = str(date.today() - timedelta(days=days - 1 - i))
            result.append({"date": d, "count": activity.get(d, 0)})
        return result