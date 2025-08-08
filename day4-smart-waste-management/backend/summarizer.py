# Enhanced summarizer with heuristic fallback and creative tips.

# Primary tips
PRECAUTIONS = {
    "plastic": "♻️ Plastic detected! Avoid burning plastic. Collect bottles and bags separately for recycling.",
    "glass": "🪟 Glass waste spotted! Handle carefully to prevent injury. Wrap broken pieces before disposal.",
    "metal": "⚙️ Metal scraps detected! Keep away from children. Send to scrap dealers for recycling.",
    "paper": "📄 Paper waste detected! Keep dry to recycle. Avoid mixing with wet waste.",
    "cardboard": "📦 Cardboard box spotted! Flatten before disposal to save space. Great for recycling.",
    "trash": "🗑 General trash detected! Segregate properly. Avoid mixing with recyclable waste.",
    "e-waste": "💻 Electronic waste! Batteries, cables, or gadgets must go to an e-waste center, not bins.",
    "organic": "🍌 Organic waste detected! Compost it if possible to reduce landfill load.",
    "hazardous": "☣️ Hazardous waste! Handle with gloves and dispose through proper channels."
}

# Keyword-to-class fallback mapping
KEYWORD_TO_CLASS = {
    "bottle": "plastic",
    "bag": "plastic",
    "wrapper": "plastic",
    "plastic": "plastic",
    "glass": "glass",
    "jar": "glass",
    "can": "metal",
    "foil": "metal",
    "metal": "metal",
    "paper": "paper",
    "newspaper": "paper",
    "box": "cardboard",
    "carton": "cardboard",
    "cardboard": "cardboard",
    "food": "organic",
    "banana": "organic",
    "apple": "organic",
    "battery": "e-waste",
    "phone": "e-waste",
    "tablet": "e-waste",
    "sharp": "hazardous",
    "chemical": "hazardous"
}

def infer_category_from_text(text):
    if not text:
        return None
    txt = text.lower()
    for keyword, cls in KEYWORD_TO_CLASS.items():
        if keyword in txt:
            return cls
    return None

def get_precautions(raw_label, source_hint=None):
    """
    raw_label: model output label
    source_hint: filename or other text to help infer actual category
    """
    label = (raw_label or "").lower().strip()

    # Direct match
    if label in PRECAUTIONS:
        return PRECAUTIONS[label]

    # Substring fallback
    for key in PRECAUTIONS:
        if key in label:
            return PRECAUTIONS[key]

    # Try using source hint
    if source_hint:
        inferred = infer_category_from_text(source_hint)
        if inferred and inferred in PRECAUTIONS:
            return PRECAUTIONS[inferred]

    # Try inferring from raw label text itself
    inferred = infer_category_from_text(label)
    if inferred and inferred in PRECAUTIONS:
        return PRECAUTIONS[inferred]

    # Final fallback
    return "⚠️ Unknown waste type. Please segregate manually or provide more context."
