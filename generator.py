import os
import json
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


def get_api_key():
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key
    try:
        import streamlit as st
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        raise RuntimeError("GEMINI_API_KEY not found. Add it to .env or Streamlit Secrets.")


client = genai.Client(api_key=get_api_key())

MODELS = ["gemini-3.5-flash-lite", "gemini-2.5-flash", "gemini-2.5-flash-lite"]

def build_prompt(goal, level, weeks, hours):
    return f"""You are an expert learning coach.
Create a {weeks}-week learning roadmap.

Goal: {goal}
Current level: {level}
Time available: {hours} hours per week

Rules:
- Start from the user's current level, not from zero.
- Each week builds on the previous one.
- Each week needs a small practice task and a clear milestone.
- Suggest free resources (docs, YouTube, courses).

Return ONLY JSON in this format:
{{
  "goal": "...",
  "weeks": [
    {{
      "week": 1,
      "title": "...",
      "topics": ["...", "..."],
      "resources": ["...", "..."],
      "practice_task": "...",
      "milestone": "..."
    }}
  ]
}}"""

def generate_roadmap(goal, level, weeks=8, hours=6):
    prompt = build_prompt(goal, level, weeks, hours)
    last_error = None

    for model in MODELS:
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json"
                    ),
                )
                return json.loads(response.text)
            except Exception as e:
                last_error = e
                if "503" in str(e) or "429" in str(e):
                    time.sleep(2 * (attempt + 1))   # wait 2s, 4s, 6s
                    continue
                raise   # other errors: stop and show them

    raise RuntimeError(f"All models are busy, try again later. Last error: {last_error}")


if __name__ == "__main__":
    plan = generate_roadmap("Become a data analyst", "beginner", weeks=6)
    print(json.dumps(plan, indent=2))