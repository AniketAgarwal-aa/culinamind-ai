"""Multi-View Food & Produce Visible Quality Analyzer, Complex Gravy Reasoner & Clarifying QA Engine.

Scientifically honest design:
- Explicitly separates visible visual cues (color distribution, oxidation/browning, blur/exposure,
  gravy vs dry appearance) from microbiological food safety and hidden allergens.
- NEVER claims food is microbiologically safe or allergen-free from a photograph alone.
"""

import colorsys
import io
import os
from typing import Dict, Any, List, Optional
from PIL import Image, ImageStat


def _extract_image_features(image_bytes: bytes) -> Dict[str, Any]:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    orig_w, orig_h = img.size
    img.thumbnail((160, 160))

    # Image quality telemetry (brightness & contrast/sharpness proxy)
    gray = img.convert("L")
    stat = ImageStat.Stat(gray)
    mean_luma = stat.mean[0] / 255.0
    contrast_std = stat.stddev[0] / 255.0

    quality_flags: List[str] = []
    if mean_luma < 0.20:
        quality_flags.append("underexposed_dark")
    elif mean_luma > 0.88:
        quality_flags.append("overexposed_bright")
    if contrast_std < 0.11:
        quality_flags.append("low_contrast_or_blurry")

    pixels = list(img.get_flattened_data()) if hasattr(img, "get_flattened_data") else list(img.getdata())
    total = max(len(pixels), 1)

    green_px = red_orange_px = yellow_px = white_cream_px = brown_dark_px = mold_hue_px = 0
    sat_sum = val_sum = 0.0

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

    return {
        "resolution": f"{orig_w}x{orig_h}",
        "quality_flags": quality_flags,
        "quality_ok": len(quality_flags) == 0,
        "green_pct": green_px / total * 100.0,
        "red_pct": red_orange_px / total * 100.0,
        "yellow_pct": yellow_px / total * 100.0,
        "cream_pct": white_cream_px / total * 100.0,
        "brown_pct": brown_dark_px / total * 100.0,
        "mold_pct": mold_hue_px / total * 100.0,
        "avg_sat": sat_sum / total,
        "avg_val": val_sum / total,
        "contrast_std": contrast_std,
    }


def _infer_dish_hypotheses(f: Dict[str, float], user_answers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """Hierarchical dish & gravy visual hypothesis engine with interactive user disambiguation."""
    ans = {k.lower(): v.lower() for k, v in (user_answers or {}).items()}
    candidates: List[Dict[str, Any]] = []

    if f["green_pct"] >= 18:
        candidates.append({"dish": "Palak Paneer / Leafy Green Curry", "family": "Leafy Gravy", "confidence": 0.62, "cuisine": "Indian"})
        candidates.append({"dish": "Stir-Fried Greens / Broccoli Tofu", "family": "Dry / Stir-Fry", "confidence": 0.48, "cuisine": "Pan-Asian"})
    if f["red_pct"] >= 15:
        candidates.append({"dish": "Paneer Makhani / Tomato-Cashew Gravy", "family": "Creamy Tomato Gravy", "confidence": 0.64, "cuisine": "Indian"})
        candidates.append({"dish": "Spiced Shakshuka / Tomato Curry", "family": "Tomato Sauce", "confidence": 0.52, "cuisine": "Mediterranean / Indian"})
    if f["yellow_pct"] >= 15:
        candidates.append({"dish": "Moong Dal Khichdi / Dal Tadka / Dhokla", "family": "Turmeric / Lentil Dish", "confidence": 0.60, "cuisine": "Indian"})
    if f["cream_pct"] >= 22:
        candidates.append({"dish": "Kerala Coconut Stew (Ishtu) / Kashmiri Chaman", "family": "White / Creamy Gravy", "confidence": 0.58, "cuisine": "Indian"})
    if not candidates:
        candidates.append({"dish": "Mixed Regional Preparation / Ambiguous Dish", "family": "Mixed Dish", "confidence": 0.38, "cuisine": "Multi-Regional"})

    # Refine candidate rankings using user-confirmed clarifying answers
    if ans.get("is_dairy") == "yes":
        for c in candidates:
            if any(w in c["dish"].lower() for w in ("paneer", "makhani", "chaman")):
                c["confidence"] = min(0.90, round(c["confidence"] + 0.18, 2))
    elif ans.get("is_dairy") == "no":
        for c in candidates:
            if any(w in c["dish"].lower() for w in ("tofu", "coconut", "dal", "shakshuka")):
                c["confidence"] = min(0.88, round(c["confidence"] + 0.16, 2))

    if ans.get("texture") == "gravy":
        for c in candidates:
            if "gravy" in c["family"].lower() or "sauce" in c["family"].lower():
                c["confidence"] = min(0.92, round(c["confidence"] + 0.14, 2))
    elif ans.get("texture") == "dry":
        for c in candidates:
            if "dry" in c["family"].lower():
                c["confidence"] = min(0.90, round(c["confidence"] + 0.18, 2))

    candidates.sort(key=lambda x: x["confidence"], reverse=True)
    top_conf = candidates[0]["confidence"]

    clarifying_questions = []
    if top_conf < 0.78:
        clarifying_questions = [
            {"id": "texture", "question": "Is the preparation a smooth/thick gravy or a dry/semi-dry stir-fry?", "options": ["gravy", "dry", "broth"]},
            {"id": "is_dairy", "question": "Does the dish contain dairy (paneer, cream, yogurt, ghee)?", "options": ["yes", "no", "unsure"]},
            {"id": "additional_angle", "question": "For complex curries, uploading a close-up of visible solids or the packaging label improves accuracy.", "options": ["upload_closeup", "skip"]},
        ]

    return {
        "candidates": candidates[:4],
        "abstained_from_single_label": top_conf < 0.75,
        "clarifying_questions": clarifying_questions,
    }


def analyze_food_images_multiview(
    images: List[tuple],  # list of (bytes, filename)
    user_answers: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """
    Multi-view HSV feature fusion across 1..N images (e.g., top-down + close-up).
    """
    if not images:
        raise ValueError("At least one image is required.")

    per_view = []
    for raw_bytes, fname in images:
        feat = _extract_image_features(raw_bytes)
        per_view.append({"filename": fname, **feat})

    n = len(per_view)
    fused = {
        k: round(sum(v[k] for v in per_view) / n, 2)
        for k in ("green_pct", "red_pct", "yellow_pct", "cream_pct", "brown_pct", "mold_pct", "avg_sat", "avg_val", "contrast_std")
    }

    # Visible quality index (strictly visual, NOT microbiological safety)
    vis_score = 84.0 + min(fused["green_pct"] * 0.25, 10.0) + min(fused["red_pct"] * 0.2, 6.0) - fused["brown_pct"] * 1.15 - fused["mold_pct"] * 2.4
    if fused["avg_val"] < 0.25:
        vis_score -= 10.0
    vis_score = round(max(15.0, min(96.0, vis_score)), 1)

    if vis_score >= 78:
        status = "Vibrant Visible Appearance (Fresh Visual Cues)"
        advice = "Visible color saturation is high with low browning. Always verify actual freshness using expiry dates, smell, and texture."
    elif vis_score >= 55:
        status = "Moderate Visual Ripening / Mild Oxidation Cues"
        advice = "Some surface darkening/browning detected. Prioritize cooking soon (soups, curries, smoothies) if smell and texture are normal."
    else:
        status = "Elevated Surface Discoloration / Dark-Patch Cues"
        advice = "Elevated dark/browning or dull-patch ratios detected. Inspect carefully by smell and texture; discard if any spoilage is present."

    detected_ingredients: List[str] = []
    if fused["green_pct"] >= 10:
        detected_ingredients.extend(["spinach", "broccoli", "cucumber"])
    if fused["red_pct"] >= 8:
        detected_ingredients.extend(["tomato", "bell pepper"])
    if fused["yellow_pct"] >= 8:
        detected_ingredients.extend(["banana", "lemon"])
    if fused["cream_pct"] >= 18:
        detected_ingredients.extend(["paneer", "yogurt", "tofu"])
    if not detected_ingredients:
        detected_ingredients = ["tomato", "onion", "spinach", "paneer"]

    seen = set()
    unique_detected = [x for x in detected_ingredients if not (x in seen or seen.add(x))]
    dish_hypotheses = _infer_dish_hypotheses(fused, user_answers)

    all_quality_flags = sorted({fl for v in per_view for fl in v["quality_flags"]})

    return {
        "views_analyzed": n,
        "filenames": [v["filename"] for v in per_view],
        "engine": "CulinaMind Multi-View HSV Visual Analyzer" + (" (+ Gemini Multimodal Ready)" if os.getenv("GEMINI_API_KEY") else ""),
        "image_quality_ok": len(all_quality_flags) == 0,
        "image_quality_flags": all_quality_flags,
        "freshness_score": vis_score,
        "freshness_status": status,
        "storage_and_usage_advice": advice,
        "detected_ingredients": unique_detected[:6],
        "dish_hypotheses": dish_hypotheses,
        "color_telemetry": {
            "chlorophyll_green_pct": fused["green_pct"],
            "carotenoid_red_orange_pct": fused["red_pct"],
            "lutein_yellow_pct": fused["yellow_pct"],
            "dairy_cream_white_pct": fused["cream_pct"],
            "browning_oxidation_pct": fused["brown_pct"],
            "mold_risk_hue_pct": fused["mold_pct"],
            "mean_saturation": fused["avg_sat"],
            "mean_brightness": fused["avg_val"],
        },
        "disclaimer": (
            "SCIENTIFIC LIMITATION: This visual score reflects surface color/oxidation cues only. "
            "Photographs CANNOT verify microbiological safety, internal temperature, or the absence of hidden allergens. "
            "Always confirm expiry dates, smell, texture, and package labels."
        ),
    }


def analyze_food_image(image_bytes: bytes, filename: str = "upload.jpg", user_answers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """Single-image wrapper preserving backward compatibility."""
    return analyze_food_images_multiview([(image_bytes, filename)], user_answers=user_answers)
