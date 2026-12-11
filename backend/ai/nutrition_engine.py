"""Structured Nutrition Calculation Engine with IFCT/USDA Provenance & Uncertainty Propagation."""

from typing import Dict, Any, List
from backend.data.multilingual_lexicon import FOOD_COMPOSITION_100G, normalize_ingredient


def calculate_recipe_nutrition(recipe: Dict[str, Any]) -> Dict[str, Any]:
    """
    Deterministically computes recipe nutrition from canonical Food Composition entries
    (IFCT-2017 / USDA-FDC reference subset) with explicit provenance and uncertainty bounds.
    Never uses LLM-invented nutritional values.
    """
    servings = max(recipe.get("servings", 1), 1)
    totals = {"kcal": 0.0, "protein_g": 0.0, "carbs_g": 0.0, "fat_g": 0.0, "fiber_g": 0.0, "sodium_mg": 0.0}
    matched_count = 0
    unmapped: List[str] = []
    breakdown: List[Dict[str, Any]] = []
    sources_used = set()

    for ing in recipe.get("ingredients", []):
        canon, _ = normalize_ingredient(ing["name"])
        comp = FOOD_COMPOSITION_100G.get(canon)
        qty = float(ing.get("qty", 0) or 0)
        unit = (ing.get("unit") or "g").lower().strip()

        if not comp:
            unmapped.append(ing["name"])
            continue

        unit_map = comp.get("unit_g", {"g": 1})
        grams_per_unit = unit_map.get(unit)
        if grams_per_unit is None:
            # Fallback unit conversion heuristic
            if "tbsp" in unit:
                grams_per_unit = 15.0
            elif "tsp" in unit:
                grams_per_unit = 5.0
            elif "ml" in unit or "g" in unit:
                grams_per_unit = 1.0
            else:
                grams_per_unit = next(iter(unit_map.values()), 50.0)

        grams = qty * grams_per_unit
        scale = grams / 100.0
        item_kcal = comp["kcal"] * scale
        item_pro = comp["protein"] * scale
        item_carbs = comp["carbs"] * scale
        item_fat = comp["fat"] * scale
        item_fiber = comp["fiber"] * scale
        item_sod = comp["sodium_mg"] * scale

        totals["kcal"] += item_kcal
        totals["protein_g"] += item_pro
        totals["carbs_g"] += item_carbs
        totals["fat_g"] += item_fat
        totals["fiber_g"] += item_fiber
        totals["sodium_mg"] += item_sod
        matched_count += 1
        sources_used.add(comp["source"])

        breakdown.append({
            "ingredient": canon,
            "estimated_grams": round(grams, 1),
            "kcal": round(item_kcal, 1),
            "protein_g": round(item_pro, 1),
            "source": comp["source"],
        })

    total_ings = max(len(recipe.get("ingredients", [])), 1)
    coverage_pct = round((matched_count / total_ings) * 100, 1)
    # Propagate uncertainty: base measurement variance ±8% + unmapped ingredient penalty
    uncertainty_pct = round(min(8.0 + (100.0 - coverage_pct) * 0.35, 35.0), 1)

    per_serving = {k: round(v / servings, 1) for k, v in totals.items()}
    return {
        "recipe_id": recipe.get("id"),
        "servings": servings,
        "per_serving": per_serving,
        "uncertainty_band_pct": uncertainty_pct,
        "ingredient_coverage_pct": coverage_pct,
        "unmapped_ingredients": unmapped,
        "provenance_sources": sorted(sources_used),
        "ingredient_breakdown": breakdown,
        "method": "Deterministic Food Composition Lookup (IFCT-2017 / USDA-FDC Reference) — Informational Only, Not Medical Advice.",
    }
