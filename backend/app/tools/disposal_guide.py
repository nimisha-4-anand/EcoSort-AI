from .knowledge import CATEGORIES, find_item


def disposal_guide(waste_item: str) -> dict:
    item = find_item(waste_item)
    if item is None:
        return {"status": "NO_RESULT", "message": "Unable to identify disposal guidance.", "waste_item": waste_item}
    category = CATEGORIES[item.category]
    return {
        "status": "SUCCESS",
        "waste_item": item.name,
        "category": item.category,
        "recommended_bin": category["bin_name"],
        "preparation": item.preparation,
        "safe_handling": item.precautions,
        "disposal_instruction": category["instruction"],
        "local_rule_note": "Confirm local municipal rules before disposal.",
    }

