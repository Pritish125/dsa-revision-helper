import json
import requests
from typing import Optional

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"


class GeminiHelper:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.last_error = ""

    def _call(self, prompt: str, max_tokens: int = 8192) -> Optional[str]:
        try:
            resp = requests.post(
                f"{GEMINI_URL}?key={self.api_key}",
                json={
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"maxOutputTokens": max_tokens, "temperature": 0.7},
                },
                timeout=60,
            )
            self.last_error = f"HTTP {resp.status_code}"
            if not resp.ok:
                err = resp.json().get("error", {})
                self.last_error = f"HTTP {resp.status_code}: {err.get('message', resp.text[:300])}"
                return None
            
            data = resp.json()
            self.last_error = f"Raw response: {str(data)[:300]}"
            
            candidates = data.get("candidates", [])
            if not candidates:
                self.last_error = f"No candidates in response. Keys: {list(data.keys())}. Full: {str(data)[:300]}"
                return None
            
            parts = candidates[0].get("content", {}).get("parts", [])
            if not parts:
                self.last_error = f"No parts in candidate: {str(candidates[0])[:300]}"
                return None
            
            text = parts[0].get("text", "")
            self.last_error = ""  # clear on success
            return text
            
        except Exception as e:
            self.last_error = f"Exception: {str(e)}"
            return None

    def get_suggestions(
        self,
        lc_solved: list,
        gfg_solved: list,
        lc_meta: dict,
        gfg_meta: dict,
        topic_dist: dict,
        weak_topics: list,
        count: int = 5,
        preferred_platform: str = "Mixed",
    ) -> list:
        """Return a list of suggested DSA problems as dicts."""

        # Summarise what the user has solved
        lc_titles = [p.get("title", "") for p in lc_solved[:80]]
        gfg_titles = [p.get("title", "") for p in gfg_solved[:80]]

        lc_stats = f"Total={lc_meta.get('totalSolved',0)}, Easy={lc_meta.get('easySolved',0)}, Medium={lc_meta.get('mediumSolved',0)}, Hard={lc_meta.get('hardSolved',0)}" if lc_meta else "Not synced"
        gfg_stats = f"Total={gfg_meta.get('totalSolved',0)}, Easy={gfg_meta.get('easy',0)}, Medium={gfg_meta.get('medium',0)}, Hard={gfg_meta.get('hard',0)}" if gfg_meta else "Not synced"

        weak_str = ", ".join(weak_topics) if weak_topics else "Unknown (not enough data)"
        topic_str = json.dumps(dict(list(sorted(topic_dist.items(), key=lambda x: -x[1]))[:10])) if topic_dist else "{}"

        platform_instruction = {
            "LeetCode":      "Prefer LeetCode problems. Use https://leetcode.com/problems/<slug>/ as URL.",
            "GeeksforGeeks": "Prefer GFG problems. Use https://practice.geeksforgeeks.org/problems/<slug> as URL.",
            "Mixed":         "Mix LeetCode and GFG problems roughly 50/50.",
        }.get(preferred_platform, "Mix LeetCode and GFG.")

        prompt = f"""
You are a DSA (Data Structures & Algorithms) coach. Analyze the student's profile and suggest exactly {count} practice problems for today.

## Student Profile
**LeetCode stats:** {lc_stats}
**GFG stats:** {gfg_stats}
**Recently solved on LeetCode (latest first):** {lc_titles[:30]}
**Recently solved on GFG:** {gfg_titles[:30]}
**Topic frequency (most practiced):** {topic_str}
**Weak / underexplored topics:** {weak_str}

## Instructions
- Do NOT suggest problems the student has already solved.
- Mix: 2-3 revision/weak-topic problems + 2-3 new problems slightly above their level.
- {platform_instruction}
- For each problem include a real, working URL.
- Vary difficulty: don't make all problems Hard or all Easy.
- Focus on weak topics but also introduce new concepts.

## Response format
Respond ONLY with a valid JSON array. No markdown fences, no extra text, no trailing commas.
Return exactly {count} objects in this exact shape:
[{{"title":"Two Sum","platform":"LeetCode","difficulty":"Easy","topic":"Hashing","url":"https://leetcode.com/problems/two-sum/","reason":"Reinforces hash map pattern.","tags":["Array","Hash Table"]}}]
Keep "reason" under 15 words. Keep "tags" to max 3 items.
"""
        raw = self._call(prompt, max_tokens=8192)
        if not raw:
            return []
        try:
            clean = raw.strip()
            # Strip markdown fences
            if "```" in clean:
                clean = clean.split("```")[1]
                if clean.startswith("json"):
                    clean = clean[4:]
            clean = clean.strip()
            result = json.loads(clean)
            if isinstance(result, list):
                return result
            # sometimes Gemini wraps in {"problems": [...]}
            if isinstance(result, dict):
                for key in result:
                    if isinstance(result[key], list):
                        return result[key]
            self.last_error = f"Unexpected JSON shape: {clean[:200]}"
            return []
        except Exception as e:
            self.last_error = f"JSON parse error: {e}. Raw: {raw[:300]}"
            return []

    def ask_dsa_question(self, question: str) -> str:
        prompt = f"""You are an expert DSA tutor. Answer the following question clearly with examples where helpful.
Keep the answer concise but complete. Use markdown formatting.

Question: {question}"""
        return self._call(prompt, max_tokens=1500) or "Sorry, could not get a response. Check your API key."

    def explain_problem(self, title: str, url: str, topic: str) -> str:
        prompt = f"""Explain the DSA problem "{title}" ({url}).
Topic: {topic}

Provide:
1. Problem summary (2-3 sentences)
2. Key insight / approach
3. Time & space complexity
4. Common mistakes

Keep it brief and practical. Use markdown."""
        return self._call(prompt, max_tokens=800) or "Could not fetch explanation."