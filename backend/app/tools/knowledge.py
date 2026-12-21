from dataclasses import dataclass


@dataclass
class Knowledge:
    name: str
    aliases: tuple[str, ...]
    category: str
    recyclable: bool
    preparation: str
    precautions: str
    confidence: float = 1.0


WASTE_ITEMS = {
    "vegetable peels": Knowledge("vegetable peels", ("vegetable peel", "food scraps"), "BIODEGRADABLE", False, "Keep separate from plastic.", "Compost if local facilities accept food waste."),
    "food leftovers": Knowledge("food leftovers", ("leftover food", "food waste"), "BIODEGRADABLE", False, "Drain excess liquid.", "Avoid mixing with hazardous waste."),
    "plastic bottle": Knowledge("plastic bottle", ("pet bottle", "plastic bottles"), "RECYCLABLE", True, "Empty, rinse, and replace the cap only if accepted locally.", "Check local plastic codes."),
    "newspaper": Knowledge("newspaper", ("news paper", "paper"), "RECYCLABLE", True, "Keep dry and flatten.", "Remove plastic sleeves."),
    "glass bottle": Knowledge("glass bottle", ("glass bottles", "jar"), "RECYCLABLE", True, "Empty and rinse.", "Do not include broken glass in mixed recycling."),
    "cardboard": Knowledge("cardboard", ("corrugated cardboard", "carton"), "RECYCLABLE", True, "Flatten and keep dry.", "Remove food contamination and plastic tape."),
    "metal can": Knowledge("metal can", ("tin can", "aluminium can"), "RECYCLABLE", True, "Empty and rinse.", "Do not crush if your local collector requests intact cans."),
    "used battery": Knowledge("used battery", ("battery", "batteries"), "HAZARDOUS", False, "Keep intact and tape terminals.", "Take to an authorized battery collection point; never burn or place in household waste."),
    "medicine": Knowledge("medicine", ("expired medicine", "pills"), "HAZARDOUS", False, "Keep in original packaging.", "Use authorized pharmacy or hazardous-waste collection."),
}

CATEGORIES = {
    "BIODEGRADABLE": {
        "description": "Organic material that can decompose naturally under suitable conditions.",
        "bin_name": "Green compost bin",
        "instruction": "Separate food and garden waste; keep free from plastic and chemicals.",
        "impact": "Composting can reduce landfill methane and create useful soil amendment.",
    },
    "RECYCLABLE": {
        "description": "Material that may be processed into a new product where local facilities accept it.",
        "bin_name": "Blue recycling bin",
        "instruction": "Empty, rinse when needed, and follow local accepted-material rules.",
        "impact": "Recycling conserves resources and reduces extraction and manufacturing emissions.",
    },
    "NON_RECYCLABLE": {
        "description": "Material that cannot be recycled through ordinary local collection.",
        "bin_name": "Black/general waste bin",
        "instruction": "Place in general waste only after checking local rules.",
        "impact": "Landfill disposal should be minimized by reducing consumption and reusing items.",
    },
    "HAZARDOUS": {
        "description": "Material requiring special handling because it may harm people or the environment.",
        "bin_name": "Authorized hazardous-waste collection",
        "instruction": "Do not place in ordinary household bins. Use an authorized collection facility.",
        "impact": "Correct handling prevents toxic contamination and fire risks.",
    },
}


def find_item(text: str) -> Knowledge | None:
    normalized = text.strip().lower()
    for item in WASTE_ITEMS.values():
        candidates = (item.name, *item.aliases)
        if any(normalized == candidate or candidate in normalized or normalized in candidate for candidate in candidates):
            return item
    return None

