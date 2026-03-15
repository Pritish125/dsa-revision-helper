import requests
from typing import Optional

LEETCODE_GRAPHQL = "https://leetcode.com/graphql"

# ── LeetCode ──────────────────────────────────────────────────────────────────

def fetch_leetcode_stats(username: str) -> dict:
    """Fetch total stats (easy/medium/hard counts + ranking)."""
    query = """
    query getUserProfile($username: String!) {
      matchedUser(username: $username) {
        username
        profile { ranking }
        submitStats: submitStatsGlobal {
          acSubmissionNum {
            difficulty
            count
          }
        }
      }
    }
    """
    try:
        resp = requests.post(
            LEETCODE_GRAPHQL,
            json={"query": query, "variables": {"username": username}},
            headers={"Content-Type": "application/json", "Referer": "https://leetcode.com"},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        user = data.get("data", {}).get("matchedUser")
        if not user:
            return {"error": "User not found"}

        stats = {s["difficulty"]: s["count"] for s in user["submitStats"]["acSubmissionNum"]}
        return {
            "username": user["username"],
            "ranking": user["profile"].get("ranking", "N/A"),
            "totalSolved":  stats.get("All", 0),
            "easySolved":   stats.get("Easy", 0),
            "mediumSolved": stats.get("Medium", 0),
            "hardSolved":   stats.get("Hard", 0),
        }
    except Exception as e:
        return {"error": str(e)}


def fetch_leetcode_solved_list(username: str) -> list:
    """Fetch the list of all solved problems with tags via GraphQL."""
    query = """
    query userSolvedProblems($username: String!, $limit: Int!, $skip: Int!) {
      matchedUser(username: $username) {
        problemsSolvedBeatsStats { difficulty percentage }
        profile { reputation }
        submissionCalendar
      }
      recentAcSubmissionList(username: $username, limit: $limit) {
        id
        title
        titleSlug
        timestamp
      }
    }
    """
    # LeetCode doesn't expose full solved list publicly via simple GraphQL,
    # so we use a known public endpoint workaround
    try:
        # Use the public profile solved API
        url = f"https://leetcode-stats-api.herokuapp.com/{username}"
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            d = resp.json()
            if d.get("status") == "success":
                return []   # This API doesn't return individual problems
        # Fallback: scrape recent AC submissions
        return _fetch_lc_recent_ac(username)
    except Exception:
        return []


def _fetch_lc_recent_ac(username: str, limit: int = 20) -> list:
    query = """
    query recentAcSubmissions($username: String!, $limit: Int!) {
      recentAcSubmissionList(username: $username, limit: $limit) {
        title
        titleSlug
        timestamp
      }
    }
    """
    try:
        resp = requests.post(
            LEETCODE_GRAPHQL,
            json={"query": query, "variables": {"username": username, "limit": limit}},
            headers={"Content-Type": "application/json", "Referer": "https://leetcode.com"},
            timeout=10,
        )
        resp.raise_for_status()
        submissions = resp.json().get("data", {}).get("recentAcSubmissionList", [])
        problems = []
        for s in submissions:
            problems.append({
                "title": s["title"],
                "slug": s["titleSlug"],
                "url": f"https://leetcode.com/problems/{s['titleSlug']}/",
                "platform": "LeetCode",
                "tags": [],
            })
        return problems
    except Exception:
        return []


def fetch_lc_problem_tags(slug: str) -> list:
    """Fetch topic tags for a specific LC problem."""
    query = """
    query getTopicTags($titleSlug: String!) {
      question(titleSlug: $titleSlug) {
        topicTags { name }
        difficulty
      }
    }
    """
    try:
        resp = requests.post(
            LEETCODE_GRAPHQL,
            json={"query": query, "variables": {"titleSlug": slug}},
            headers={"Content-Type": "application/json", "Referer": "https://leetcode.com"},
            timeout=8,
        )
        data = resp.json().get("data", {}).get("question", {})
        tags = [t["name"] for t in data.get("topicTags", [])]
        difficulty = data.get("difficulty", "")
        return tags, difficulty
    except Exception:
        return [], ""


# ── GFG ───────────────────────────────────────────────────────────────────────
# All third-party GFG APIs (napiyo, tashif, etc.) are unreliable — they are
# free Vercel/Render deployments that break whenever GFG updates their site.
# We scrape GFG directly instead: geeksforgeeks.org/user/<username>/
# GFG exposes stats in a <script id="__NEXT_DATA__"> JSON blob on the page.

import json as _json

def fetch_gfg_stats(username: str) -> dict:
    """Scrape GFG profile page and extract stats from __NEXT_DATA__ JSON."""
    url = f"https://www.geeksforgeeks.org/user/{username}/"
    try:
        resp = requests.get(
            url,
            timeout=15,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                              "AppleWebKit/537.36 (KHTML, like Gecko) "
                              "Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.5",
                "Accept-Encoding": "gzip, deflate, br",
                "Connection": "keep-alive",
            }
        )

        if resp.status_code == 404:
            return {"error": f"User '{username}' not found on GFG. Check spelling."}
        if resp.status_code != 200:
            return {"error": f"GFG returned HTTP {resp.status_code}"}

        html = resp.text

        # ── Method 1: extract from __NEXT_DATA__ JSON blob ──
        import re as _re
        match = _re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, _re.DOTALL)
        if match:
            try:
                data = _json.loads(match.group(1))
                # navigate to user info
                props = data.get("props", {}).get("pageProps", {})
                user_info = props.get("userInfo", props.get("userDetails", {}))

                if user_info:
                    solved_stats = user_info.get("solved_stats", {})
                    return {
                        "username":    username,
                        "totalSolved": int(user_info.get("total_problems_solved", 0) or 0),
                        "score":       user_info.get("score", "N/A"),
                        "streak":      user_info.get("current_streak", "N/A"),
                        "maxStreak":   user_info.get("max_streak", "N/A"),
                        "school":      int((solved_stats.get("school") or {}).get("count", 0)),
                        "basic":       int((solved_stats.get("basic")  or {}).get("count", 0)),
                        "easy":        int((solved_stats.get("easy")   or {}).get("count", 0)),
                        "medium":      int((solved_stats.get("medium") or {}).get("count", 0)),
                        "hard":        int((solved_stats.get("hard")   or {}).get("count", 0)),
                        "profileUrl":  url,
                    }
            except Exception:
                pass  # fall through to regex method

        # ── Method 2: regex fallback on raw HTML ──
        def find_num(patterns):
            for pat in patterns:
                m = _re.search(pat, html, _re.IGNORECASE)
                if m:
                    try: return int(m.group(1))
                    except: pass
            return 0

        total  = find_num([r'"total_problems_solved"\s*:\s*(\d+)', r'Problems Solved.*?(\d+)', r'totalProblemsSolved.*?(\d+)'])
        easy   = find_num([r'"easy"\s*:\s*\{[^}]*"count"\s*:\s*(\d+)', r'Easy.*?(\d+)'])
        medium = find_num([r'"medium"\s*:\s*\{[^}]*"count"\s*:\s*(\d+)', r'Medium.*?(\d+)'])
        hard   = find_num([r'"hard"\s*:\s*\{[^}]*"count"\s*:\s*(\d+)', r'Hard.*?(\d+)'])
        score  = find_num([r'"score"\s*:\s*(\d+)', r'Coding Score.*?(\d+)'])

        if total > 0 or easy > 0 or medium > 0:
            return {
                "username":    username,
                "totalSolved": total,
                "score":       score or "N/A",
                "streak":      "N/A",
                "maxStreak":   "N/A",
                "school":      0,
                "basic":       0,
                "easy":        easy,
                "medium":      medium,
                "hard":        hard,
                "profileUrl":  url,
            }

        return {"error": "Could not parse GFG profile. The page structure may have changed."}

    except requests.Timeout:
        return {"error": "Request timed out (15s). Check your internet connection."}
    except Exception as e:
        return {"error": str(e)}


def fetch_gfg_solved_list(username: str) -> list:
    """
    GFG does not expose individual solved problem titles publicly.
    Difficulty counts from fetch_gfg_stats() are used by Gemini for suggestions.
    """
    return []