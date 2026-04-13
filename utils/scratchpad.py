def init_scratchpad():
    return {
        "goal": "",
        "key_facts": [],
        "previous_actions": [],
        "next_intent": "",
        "status": "in_progress"
    }


def normalize_fact(fact):
    if isinstance(fact, dict):
        return fact
    return {"fact": str(fact), "importance": 0.5}


def merge_facts(old_facts, new_facts, max_items=5):
    unique = {}

    for f in old_facts + new_facts:
        f = normalize_fact(f)
        key = f["fact"].lower()
        if key not in unique or f["importance"] > unique[key]["importance"]:
            unique[key] = f

    return sorted(unique.values(), key=lambda x: x["importance"], reverse=True)[:max_items]


def clean_actions(actions, max_items=5):
    seen, result = set(), []

    for a in actions:
        if not a:
            continue
        a = str(a).strip().lower().replace(" ", "_")
        if a not in seen:
            seen.add(a)
            result.append(a)

    return result[-max_items:]


def compress_scratchpad(old_sp, new_sp):
    return {
        "goal": new_sp.get("goal") or old_sp.get("goal"),
        "key_facts": merge_facts(old_sp.get("key_facts", []), new_sp.get("key_facts", [])),
        "previous_actions": clean_actions(old_sp.get("previous_actions", []) + new_sp.get("previous_actions", [])),
        "next_intent": new_sp.get("next_intent", "generate_steps"),
        "status": new_sp.get("status", "in_progress")
    }