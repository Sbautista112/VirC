"""The closet's vocabulary: every category and attribute an item can have.

This is the single source of truth. The classifier's labels, the database
columns and the UI filters all come from here, so a change starts here.
"""

# Category: one value per item, predicted by the model. Labels use the leaf
# (e.g. "jeans"); the parent comes from this tree.
CATEGORIES = {
    "tops": {"t-shirt", "long-sleeve shirt", "polo", "button-up shirt", "tank top", "sweater", "hoodie", "sweatshirt"},
    "bottoms": {"jeans", "chinos", "dress pants", "sweatpants", "shorts", "skirt"},
    "outerwear": {"jacket", "coat", "puffer", "vest"},
    "full body": {"dress", "jumpsuit"},
    "shoes": {"sneakers", "boots", "dress shoes", "sandals", "slides"},
    "accessories": {"hat", "belt", "bag", "scarf", "socks"},
    "other": {"other"},
}

# Color: one value per item, calculated by k-means. Each name maps to a reference
# hex value; an item's exact color gets the name whose reference is closest.
COLORS = {
    "black": "#000000",
    "white": "#FFFFFF",
    "gray": "#808080",
    "navy": "#1F2A44",
    "blue": "#2E5EAA",
    "light blue": "#8DB8E0",
    "red": "#C0392B",
    "burgundy": "#6D1A2B",
    "pink": "#F4A6C0",
    "orange": "#E67E22",
    "yellow": "#F1C40F",
    "green": "#2E8B57",
    "olive": "#6B6B3A",
    "brown": "#6F4E37",
    "beige": "#D8C3A5",
    "purple": "#7D3C98",
}

# Season: several values allowed (a jacket can be fall AND winter). Set by a rule
# based on category (e.g. shorts -> summer), correctable by you. An item worn all
# year gets all four.
SEASONS = ("spring", "summer", "fall", "winter")

# Formality: one value per item, ordered from least to most formal.
# Source not decided yet (rule from category, a model, or you): see decision 002.
FORMALITY = ("casual", "smart casual", "business", "formal")


def all_categories() -> set[str]:
    """Every category an item can be labeled with: the leaves of the tree, flattened."""
    return set().union(*CATEGORIES.values())


def is_valid(field: str, value: str) -> bool:
    """True if value is allowed for field, e.g. is_valid("category", "jeans").

    An unknown field raises ValueError instead of returning False: a typo in a
    column name is a bug and should fail loudly, while a bad value is just bad data.
    """
    fields = {
        "category": all_categories(),
        "color": COLORS,
        "season": SEASONS,
        "formality": FORMALITY,
    }
    if field not in fields:
        raise ValueError(f"Unknown field: {field!r}")

    return value in fields[field]
