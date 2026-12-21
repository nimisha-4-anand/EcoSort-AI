from .knowledge import CATEGORIES, WASTE_ITEMS


def waste_category_search(query: str) -> dict:
    normalized = query.lower()
    matches = [name for name in CATEGORIES if name.lower() in normalized or name.replace("_", " ").lower() in normalized]
    for item in WASTE_ITEMS.values():
        if normalized == item.name or normalized in item.aliases or item.name in normalized:
            matches.append(item.category)
            break
    matches = list(dict.fromkeys(matches))
    if not matches:
        return {"status": "NO_RESULT", "message": "No category matched this query.", "matches": []}
    return {
        "status": "SUCCESS",
        "matches": [
            {"category": name, **CATEGORIES[name]}
            for name in matches
        ],
    }

