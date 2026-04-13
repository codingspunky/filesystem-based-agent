import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_file(relative_path):
    with open(os.path.join(BASE_DIR, relative_path), "r", encoding="utf-8") as f:
        return f.read()


def get_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("❌ GROQ_API_KEY not set.")
    return Groq(api_key=api_key)


def build_prompt(query, scratchpad, instructions, followups):
    return f"""
You are a strict JSON-only AI Planning Agent.

{instructions}

{followups}

CURRENT STATE:
{json.dumps(scratchpad)}

USER INPUT:
{query}

RULES:
- Output ONLY JSON
- No explanation
- No extra text
- Always move forward
- Never repeat intent

FORMAT:
{{
  "answer": "text",
  "scratchpad": {{
    "goal": "string",
    "key_facts": [{{"fact": "string", "importance": 0.8}}],
    "previous_actions": ["action"],
    "next_intent": "ask_goal | ask_constraints | generate_steps | refine_solution | generate_code | finalize",
    "status": "in_progress | complete"
  }}
}}
"""


def extract_json(text):
    try:
        return json.loads(text)
    except:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1:
            return json.loads(text[start:end + 1])
        raise


def validate_response(parsed, old_sp):
    sp = parsed.get("scratchpad", {})

    # minimal safety defaults
    sp.setdefault("goal", old_sp.get("goal", ""))
    sp.setdefault("key_facts", [])
    sp.setdefault("previous_actions", [])
    sp.setdefault("next_intent", "generate_steps")
    sp.setdefault("status", "in_progress")

    # allowed intents
    allowed = [
        "ask_goal", "ask_constraints", "generate_steps",
        "refine_solution", "generate_code", "finalize"
    ]

    if sp["next_intent"] not in allowed:
        sp["next_intent"] = "generate_steps"

    # 🔥 minimal anti-loop (clean, no heavy logic)
    if sp["next_intent"] == old_sp.get("next_intent"):
        sp["next_intent"] = "generate_steps"

    parsed["scratchpad"] = sp
    parsed["answer"] = str(parsed.get("answer", ""))

    return True


def run_agent(query, scratchpad):
    instructions = load_file("config/instructions.txt")
    followups = load_file("config/followups.txt")

    client = get_client()
    prompt = build_prompt(query, scratchpad, instructions, followups)

    for _ in range(3):  # slightly safer retries
        try:
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                temperature=0.2,
                messages=[{"role": "system", "content": prompt}]
            )

            parsed = extract_json(response.choices[0].message.content)

            if validate_response(parsed, scratchpad):
                return parsed["answer"], parsed["scratchpad"]

        except Exception:
            continue

    # 🔥 never crash (important for stability)
    return "Continuing...", scratchpad