def init_scratchpad():
    """
    Initialize empty scratchpad
    """
    return {
        "goal": "",
        "key_facts": [],
        "previous_actions": [],
        "next_intent": ""
    }


def clean_list(items):
    """
    Remove duplicates while preserving order
    """
    seen = set()
    cleaned = []

    for item in items:
        if item and item not in seen:
            seen.add(item)
            cleaned.append(item)

    return cleaned


def clean_actions(actions):
    """
    Remove useless or noisy actions
    """
    filtered = []

    for action in actions:
        if not action:
            continue

        lower = action.lower()

        # ❌ remove useless patterns
        if "understood" in lower:
            continue
        if "user query" in lower:
            continue

        filtered.append(action)

    return clean_list(filtered)


def compress_scratchpad(old_sp, new_sp):
    """
    Merge + compress scratchpad (ANTI-DEGRADATION LOGIC)
    """

    # ✅ Goal (prefer new, fallback to old)
    goal = new_sp.get("goal") or old_sp.get("goal")

    # ✅ Key facts (limit to last 5 unique)
    key_facts = clean_list(
        old_sp.get("key_facts", []) + new_sp.get("key_facts", [])
    )[-5:]

    # ✅ Actions (clean + limit)
    previous_actions = clean_actions(
        old_sp.get("previous_actions", []) + new_sp.get("previous_actions", [])
    )[-5:]

    # ✅ Next intent (always take latest)
    next_intent = new_sp.get("next_intent", "")

    return {
        "goal": goal,
        "key_facts": key_facts,
        "previous_actions": previous_actions,
        "next_intent": next_intent
    }