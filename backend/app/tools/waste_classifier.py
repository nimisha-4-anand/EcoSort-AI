from .knowledge import CATEGORIES, find_item


def waste_classifier(waste_item: str) -> dict:
    item = find_item(waste_item)
    if item is None:
        return {"status": "NO_RESULT", "message": "Unable to identify this waste item.", "waste_item": waste_item}
    category = CATEGORIES[item.category]
    return {
        "status": "SUCCESS",
        "waste_item": item.name,
        "category": item.category,
        "bin_name": category["bin_name"],
        "recyclable": item.recyclable,
        "preparation": item.preparation,
        "disposal_instruction": category["instruction"],
        "environmental_impact": category["impact"],
        "confidence": item.confidence,
        "matching_status": "EXACT_MATCH",
    }

