from .knowledge import find_item


def recycling_checker(waste_item: str) -> dict:
    item = find_item(waste_item)
    if item is None:
        return {"status": "NO_RESULT", "message": "Unable to verify recyclability.", "waste_item": waste_item}
    return {
        "status": "SUCCESS",
        "material": item.name,
        "recyclable": item.recyclable,
        "category": item.category,
        "preparation": item.preparation,
        "recommended_action": "Recycle through accepted local collection." if item.recyclable else "Do not recycle through ordinary collection.",
        "precautions": item.precautions,
    }

