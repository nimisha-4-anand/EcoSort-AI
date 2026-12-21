from .tools.waste_classifier import waste_classifier
from .tools.category_search import waste_category_search
from .tools.disposal_guide import disposal_guide
from .tools.recycling_checker import recycling_checker


TOOL_REGISTRY = {
    "waste_classifier": waste_classifier,
    "waste_category_search": waste_category_search,
    "disposal_guide": disposal_guide,
    "recycling_checker": recycling_checker,
}

ALLOWED_TOOLS = set(TOOL_REGISTRY)

TOOL_DESCRIPTIONS = {
    "waste_classifier": {"required": ["waste_item"], "types": {"waste_item": str}},
    "waste_category_search": {"required": ["query"], "types": {"query": str}},
    "disposal_guide": {"required": ["waste_item"], "types": {"waste_item": str}},
    "recycling_checker": {"required": ["waste_item"], "types": {"waste_item": str}},
}

FALLBACKS = {"waste_classifier": "waste_category_search"}

