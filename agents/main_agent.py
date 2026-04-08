import os
import json
from groq import Groq
from dotenv import load_dotenv
load_dotenv()

# Initialize Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Robust base directory (works from anywhere)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_file(relative_path):
    full_path = os.path.join(BASE_DIR, relative_path)
    with open(full_path, "r", encoding="utf-8") as f:
        return f.read()


def build_prompt(query, scratchpad, instructions, followups):
    return f"""
You are a strict JSON-only AI agent.

You MUST follow ALL instructions exactly.

### INSTRUCTIONS:
{instructions}

### FOLLOW-UP STRATEGY:
{followups}

### USER QUERY:
{query}

### CURRENT SCRATCHPAD:
{json.dumps(scratchpad)}

### RULES (VERY IMPORTANT):
- You MUST return ONLY valid JSON
- NO extra text before or after JSON
- NO explanations outside JSON
- If JSON is invalid → response is considered FAILURE
- Always update scratchpad properly
- Keep scratchpad concise (max 5 key_facts)

### OUTPUT FORMAT (STRICT):
{{
  "answer": "your response here",
  "scratchpad": {{
    "goal": "string",
    "key_facts": ["fact1", "fact2"],
    "previous_actions": ["step1"],
    "next_intent": "next step"
  }}
}}

ONLY OUTPUT JSON.
"""
def safe_parse_json(content):
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        # fallback: try to extract JSON block
        start = content.find("{")
        end = content.rfind("}") + 1
        try:
            return json.loads(content[start:end])
        except:
            raise ValueError(f"Invalid JSON output:\n{content}")

def get_client():
    api_key = os.getenv("GROQ_API_KEY")
    
    if not api_key:
        raise ValueError("❌ GROQ_API_KEY not set. Check your .env file.")
    
    return Groq(api_key=api_key)

def run_agent(query, scratchpad):
    import json

    instructions = load_file("config/instructions.txt")
    followups = load_file("config/followups.txt")

    client = get_client()

    for _ in range(2):  # retry once if JSON fails
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            temperature=0.2,
            messages=[
                {
                    "role": "system",
                    "content": f"""
You are a strict JSON-only AI Project Planning Agent.

You MUST follow all instructions strictly.

### INSTRUCTIONS:
{instructions}

### FOLLOW-UP STRATEGY:
{followups}

### STRICT RULES:
- Output ONLY valid JSON
- No extra text before or after JSON
- Do NOT behave like a generic chatbot
- Always use and update scratchpad
- Never repeat the same question if goal exists
- Always make progress in each step
"""
                },
                {
                    "role": "user",
                    "content": f"""
### USER QUERY:
{query}

### CURRENT SCRATCHPAD:
{json.dumps(scratchpad)}

### TASK:
- Understand the query
- Use scratchpad for context
- Update all fields correctly
- Keep scratchpad concise (max 5 key_facts)

### OUTPUT FORMAT (STRICT):
{{
  "answer": "your response",
  "scratchpad": {{
    "goal": "string",
    "key_facts": [],
    "previous_actions": [],
    "next_intent": "string"
  }}
}}

ONLY OUTPUT JSON.
"""
                }
            ]
        )

        content = response.choices[0].message.content

        try:
            parsed = safe_parse_json(content)

            # basic validation
            if "answer" in parsed and "scratchpad" in parsed:
                return parsed["answer"], parsed["scratchpad"]

        except Exception:
            continue  # retry

    raise ValueError("❌ Model failed to return valid JSON after retries")