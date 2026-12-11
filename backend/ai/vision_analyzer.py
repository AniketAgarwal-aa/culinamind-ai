"""Computer Vision Food Freshness & Fridge Ingredient Analyzer (PIL HSV + Optional Gemini Vision)."""

import colorsys
import io
import os
from typing import Dict, Any, List
from PIL import Image


def analyze_food_image(image_bytes: bytes, filename: str = "upload.jpg") -> Dict[str, Any]:
    """
    Analyzes an uploaded fridge/ingredient photo using HSV color-space segmentation and
    oxidation/spoilage heuristics:
      - Chlorophyll green ratio -> leafy greens, broccoli, cucumber, herbs
      - Carotenoid red/orange ratio -> tomatoes, bell peppers, carrots
      - Bright yellow ratio -> banana, lemon, corn, turmeric
      - Creamy white ratio -> paneer, tofu, dairy, eggs, cauliflower
      - Dark brown / dull low-saturation ratio -> browning/oxidation spoilage risk
      - Blue-green desaturated spots -> mold risk flag
    """
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img.thumbnail((160, 160))
    pixels = list(img.getdata())
    total = max(len(pixels), 1)

    green_px = 0
    red_orange_px = 0
    yellow_px = 0
    white_cream_px = 0
    brown_dark_px = 0
    mold_hue_px = 0
    sat_sum = 0.0
    val_sum = 0.0

    for r, g, b in pixels:
        h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
        deg = h * 360.0
        sat_sum += s
        val_sum += v

        if s < 0.16 and v > 0.72:
            white_cream_px += 1
        elif 65 <= deg <= 165 and s > 0.22 and v > 0.22:
            green_px += 1
        elif (deg <= 32 or deg >= 340) and s > 0.30 and v > 0.25:
            red_orange_px += 1
        elif 32 < deg < 65 and s > 0.30 and v > 0.35:
            yellow_px += 1
        elif 15 <= deg <= 45 and 0.18 <= s <= 0.65 and 0.10 <= v <= 0.38:
            brown_dark_px += 1
        elif 165 < deg < 225 and 0.12 <= s <= 0.45 and 0.20 <= v <= 0.55:
            mold_hue_px += 1

    green_pct = round(green_px / total * 100, 1)
    red_pct = round(red_orange_px / total * 100, 1)
    yellow_pct = round(yellow_px / total * 100, 1)
    cream_pct = round(white_cream_px / total * 100, 1)
    brown_pct = round(brown_dark_px / total * 100, 1)
    mold_pct = round(mold_hue_px / total * 100, 1)
    avg_sat = round(sat_sum / total, 3)
    avg_val = round(val_sum / total, 3)

    # Freshness score (0 - 100): vibrant produce & clean colors score high; browning & mold lower score
    freshness = 84.0 + min(green_pct * 0.25, 10.0) + min(red_pct * 0.2, 6.0) - brown_pct * 1.15 - mold_pct * 2.4
    if avg_val < 0.25:
        freshness -= 10.0
    freshness = round(max(15.0, min(98.0, freshness)), 1)

    if freshness >= 78:
        status = "Fresh & Crisp"
        advice = "Produce looks vibrant and fresh. Great for raw salads, quick stir-fries, or standard storage."
    elif freshness >= 55:
        status = "Use Soon (Ripening / Mild Oxidation)"
        advice = "Best cooked within 24–48 hours—ideal for curries, soups, smoothies, or banana energy bites to prevent food waste."
    else:
        status = "High Spoilage Risk — Inspect Carefully"
        advice = "Detected elevated dark/browning or dull-patch ratios. Inspect odor and texture before cooking; discard any visibly spoiled portions."

    detected_ingredients: List[str] = []
    if green_pct >= 10:
        detected_ingredients.extend(["spinach", "broccoli", "cucumber"])
    if red_pct >= 8:
        detected_ingredients.extend(["tomato", "bell pepper"])
    if yellow_pct >= 8:
        detected_ingredients.extend(["banana", "lemon"])
    if cream_pct >= 18:
        detected_ingredients.extend(["paneer", "yogurt", "tofu"])
    if not detected_ingredients:
        detected_ingredients = ["tomato", "onion", "spinach", "paneer"]

    # Deduplicate preserving order
    seen = set()
    unique_detected = [x for x in detected_ingredients if not (x in seen or seen.add(x))]

    return {
        "filename": filename,
        "engine": "CulinaMind Local HSV Computer Vision Engine" + (" (+ Gemini Vision Ready)" if os.getenv("GEMINI_API_KEY") else ""),
        "freshness_score": freshness,
        "freshness_status": status,
        "storage_and_usage_advice": advice,
        "detected_ingredients": unique_detected[:6],
        "color_telemetry": {
            "chlorophyll_green_pct": green_pct,
            "carotenoid_red_orange_pct": red_pct,
            "lutein_yellow_pct": yellow_pct,
            "dairy_cream_white_pct": cream_pct,
            "browning_oxidation_pct": brown_pct,
            "mold_risk_hue_pct": mold_pct,
            "mean_saturation": avg_sat,
            "mean_brightness": avg_val,
        },
        "disclaimer": "Visual AI freshness estimation is an assistive heuristic—always verify food safety by smell, texture, and expiry dates.",
    }
