"""Plain sentences about a place. They describe it; they are not the model's exact reasoning."""

# Limits for the descriptive words (chosen by us for easy reading, not used by the model)
BANDS = {"slope": (5, 15), "road_distance": (100, 500), "ndvi": (0.2, 0.5)}


def side(value, landslide, other):
    """True when the value is on the landslide side of the half-way point."""
    half = (landslide + other) / 2
    return value > half if landslide > other else value < half


def explain(values, middle, T):
    """One sentence per feature. middle has typical values: row 1 landslide, row 0 other."""
    lines = []
    for name, words in T["describe"].items():
        value = values[name]
        if name in BANDS:
            low, high = BANDS[name]
            text = words[0 if value < low else 1 if value < high else 2]
        else:
            text = words[0]
        text = text.format(value=value)
        like = side(value, middle.loc[1, name], middle.loc[0, name])
        lines.append(("🔺" if like else "🔹", text, T["like_slide" if like else "like_other"]))
    return lines
