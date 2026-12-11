"""Culinary Recipe Compiler (IR DAG), Deterministic Validator & Non-Linear Scaling Engine."""

import math
import re
from typing import Dict, Any, List, Optional

from backend.data.culinary_knowledge import INGREDIENT_KB
from backend.data.multilingual_lexicon import (
    CULINARY_FUNCTIONS,
    PREPARATION_STATES,
    normalize_ingredient,
)

# Keywords indicating passive heat/waiting steps that free up chef hands for parallel cooking
PASSIVE_VERBS = ("simmer", "boil", "steam", "roast", "bake", "marinate", "soak", "chill", "pressure cook", "rest")
BURNER_VERBS = ("saute", "sear", "simmer", "boil", "fry", "stir-fry", "temper", "crackle", "cook", "toast", "steam", "pressure cook", "heat", "melt")
SPICE_OR_SEASONING_CATS = {"Spices & Herbs"}
SUBLINEAR_EXPONENT = 0.75  # Spices, salt, acids & aromatics scale sub-linearly with volume


def _infer_action_type(instruction: str) -> str:
    low = instruction.lower()
    for verb, op in [
        ("pressure cook", "pressure_cook"), ("stir-fry", "stir_fry"), ("blend", "blend"),
        ("whisk", "whisk"), ("simmer", "simmer"), ("boil", "boil"), ("steam", "steam"),
        ("roast", "roast"), ("sear", "sear"), ("saute", "saute"), ("temper", "temper"),
        ("marinate", "marinate"), ("soak", "soak"), ("mash", "mash"), ("knead", "knead"),
        ("toast", "toast"), ("dice", "chop"), ("chop", "chop"), ("slice", "chop"),
        ("garnish", "plate"), ("serve", "plate"),
    ]:
        if verb in low:
            return op
    return "prepare"


def compile_recipe_ir(recipe: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compiles a structured recipe into a domain-specific Culinary Intermediate Representation (IR):
      - Canonical normalized ingredients with culinary functions
      - Directed Acyclic Graph (DAG) of cooking operations with dependencies, passive/active flags,
        burner requirements, and estimated durations
    """
    canonical_ings = []
    for ing in recipe.get("ingredients", []):
        canon, norm_note = normalize_ingredient(ing["name"])
        kb = INGREDIENT_KB.get(canon, {})
        canonical_ings.append({
            "canonical_id": canon,
            "display_name": ing["name"],
            "qty": ing.get("qty", 1),
            "unit": ing.get("unit", "unit"),
            "category": ing.get("category", kb.get("category", "Grains & Lentils")),
            "culinary_function": CULINARY_FUNCTIONS.get(canon, "flavor_body"),
            "jain_safe": kb.get("jain_safe", True),
            "allergen": kb.get("allergen"),
            "normalization": norm_note,
        })

    dag_nodes: List[Dict[str, Any]] = []
    prev_id: Optional[str] = None
    total_active_min = 0.0
    total_passive_min = 0.0

    for step in recipe.get("steps", []):
        step_no = step["step_no"]
        node_id = f"{recipe['id']}_s{step_no}"
        instr = step["instruction"]
        low = instr.lower()
        dur_min = round(max(step.get("timer_sec", 120) / 60.0, 1.0), 1)
        is_passive = any(v in low for v in PASSIVE_VERBS)
        uses_burner = any(v in low for v in BURNER_VERBS)
        op = _infer_action_type(instr)

        # Detect which recipe ingredients are referenced in this step
        referenced = [
            ci["canonical_id"]
            for ci in canonical_ings
            if ci["canonical_id"] in low or any(tok in low for tok in ci["canonical_id"].split() if len(tok) > 3)
        ]

        if is_passive:
            total_passive_min += dur_min
        else:
            total_active_min += dur_min

        dag_nodes.append({
            "node_id": node_id,
            "step_no": step_no,
            "operation": op,
            "instruction": instr,
            "duration_min": dur_min,
            "is_passive": is_passive,
            "requires_burner": uses_burner,
            "requires_hands": not is_passive,
            "depends_on": [prev_id] if prev_id else [],
            "ingredients_used": referenced,
            "tip": step.get("tip", ""),
        })
        prev_id = node_id

    return {
        "ir_version": "culinamind.ir.v1",
        "recipe_id": recipe["id"],
        "name": recipe["name"],
        "cuisine": recipe.get("cuisine", "Global"),
        "servings": recipe.get("servings", 2),
        "utensils": recipe.get("utensils", []),
        "ingredients": canonical_ings,
        "dag_nodes": dag_nodes,
        "summary": {
            "total_steps": len(dag_nodes),
            "active_hands_min": round(total_active_min, 1),
            "passive_wait_min": round(total_passive_min, 1),
            "total_duration_min": round(total_active_min + total_passive_min, 1),
        },
    }


def validate_recipe(
    recipe: Dict[str, Any],
    required_diet: Optional[str] = None,
    forbidden_allergens: Optional[List[str]] = None,
    available_equipment: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Deterministic Recipe Consistency & Safety Validator.
    Catches:
      - Missing/invalid quantities or units
      - Declared ingredients never mentioned in instructions (unused ingredients)
      - Hard dietary/allergen violations (e.g., onion/garlic/potato in a Jain recipe, dairy for dairy-free)
      - Missing required equipment
      - Unrealistic timing mismatches
    """
    errors: List[str] = []
    warnings: List[str] = []
    forbidden = {a.lower().strip() for a in (forbidden_allergens or []) if a.strip()}
    avail_eq = {e.lower().strip() for e in (available_equipment or []) if e.strip()}

    ings = recipe.get("ingredients", [])
    steps = recipe.get("steps", [])
    if not ings:
        errors.append("Recipe has zero ingredients.")
    if not steps:
        errors.append("Recipe has zero preparation steps.")

    all_steps_text = " ".join(s.get("instruction", "").lower() for s in steps)

    for ing in ings:
        name = ing.get("name", "").strip()
        canon, _ = normalize_ingredient(name)
        qty = ing.get("qty")
        if qty is None or (isinstance(qty, (int, float)) and qty <= 0):
            errors.append(f"Invalid quantity for '{name}': {qty}")

        kb = INGREDIENT_KB.get(canon, {})
        # Hard allergen check
        allergen = kb.get("allergen")
        if allergen and allergen.lower() in forbidden:
            errors.append(f"Allergen violation: '{name}' contains forbidden allergen '{allergen}'.")

        # Hard Jain / Vegan dietary checks
        if required_diet:
            rd = required_diet.lower()
            if rd == "jain" and kb and not kb.get("jain_safe", True):
                errors.append(f"Jain dietary violation: '{name}' is not Jain-compatible (root/allium/non-veg).")
            if rd == "vegan" and allergen in ("dairy", "egg", "fish") or canon in ("chicken breast", "honey", "ghee", "butter", "paneer"):
                if rd == "vegan":
                    errors.append(f"Vegan dietary violation: '{name}' is animal-derived.")

        # Check unused ingredient
        tokens = [t for t in re.findall(r"[a-z]+", canon) if len(t) > 3]
        if tokens and not any(t in all_steps_text for t in tokens):
            warnings.append(f"Ingredient '{name}' is listed but not explicitly referenced in cooking steps.")

    # Equipment feasibility check
    if avail_eq:
        for u in recipe.get("utensils", []):
            if not any(eq in u.lower() or u.lower() in eq for eq in avail_eq):
                warnings.append(f"Equipment mismatch: recipe calls for '{u}', which is not in your available equipment.")

    # Timing sanity check
    declared_total = (recipe.get("prep_time_min", 0) or 0) + (recipe.get("cook_time_min", 0) or 0)
    step_sum_min = sum((s.get("timer_sec", 0) or 0) for s in steps) / 60.0
    if declared_total > 0 and step_sum_min > declared_total * 2.2:
        warnings.append(
            f"Timing discrepancy: step timers sum to {round(step_sum_min, 1)} min vs declared {declared_total} min."
        )

    return {
        "valid": len(errors) == 0,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
        "checked_constraints": {
            "required_diet": required_diet,
            "forbidden_allergens": sorted(forbidden),
            "equipment_checked": bool(avail_eq),
        },
    }


def scale_recipe_nonlinear(
    recipe: Dict[str, Any],
    target_servings: int,
    locked_ingredients: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Non-linear culinary scaling:
      - Bulk ingredients scale linearly (factor = target / base).
      - Spices, herbs, aromatics, salt & acids scale sub-linearly (factor^0.75) to avoid over-seasoning.
      - Locked ingredients keep their exact original quantity.
      - Cook time adjusts sub-linearly for thermal mass/evaporation changes.
    """
    base = max(recipe.get("servings", 1), 1)
    factor = target_servings / base
    locked = {x.lower().strip() for x in (locked_ingredients or [])}

    scaled = dict(recipe)
    scaled["servings"] = target_servings
    scaled["estimated_cost_inr"] = round(recipe.get("estimated_cost_inr", 100) * factor)

    # Thermal mass / evaporation cook-time adjustment
    time_factor = 1.0 if factor <= 1.0 else min(1.0 + 0.18 * math.log2(factor), 1.45)
    scaled["cook_time_min"] = max(1, round(recipe.get("cook_time_min", 15) * time_factor))

    scaling_notes: List[str] = []
    new_ings = []
    for ing in recipe.get("ingredients", []):
        name_low = ing["name"].lower()
        cat = ing.get("category", "")
        if name_low in locked:
            new_ings.append({**ing, "scaling_rule": "locked"})
            scaling_notes.append(f"Kept '{ing['name']}' locked at {ing['qty']} {ing['unit']}.")
        elif cat in SPICE_OR_SEASONING_CATS or name_low in ("lemon", "soy sauce", "tamarind"):
            eff = factor ** SUBLINEAR_EXPONENT if factor > 1.0 else factor
            new_qty = round(ing["qty"] * eff, 2)
            new_ings.append({**ing, "qty": new_qty, "scaling_rule": "sublinear_seasoning"})
        else:
            new_qty = round(ing["qty"] * factor, 2)
            new_ings.append({**ing, "qty": new_qty, "scaling_rule": "linear"})

    if factor > 1.5:
        scaling_notes.append(
            f"Spices & acids scaled sub-linearly (x{round(factor ** SUBLINEAR_EXPONENT, 2)} instead of x{round(factor, 2)}) to prevent over-seasoning; taste and adjust at finish."
        )
        scaling_notes.append(
            f"Cook time adjusted to ~{scaled['cook_time_min']} min for larger vessel thermal mass; use a wider pan for proper evaporation."
        )

    scaled["ingredients"] = new_ings
    scaled["scaling_notes"] = scaling_notes
    return scaled


def contextual_substitution_analysis(
    ingredient_name: str,
    recipe_context: Optional[Dict[str, Any]] = None,
    diet_mode: Optional[str] = None,
    forbidden_allergens: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Context-sensitive culinary substitution reasoning:
    Explains culinary function, preparation-state caveats, dietary safety, and recipe impact.
    """
    canon, norm_note = normalize_ingredient(ingredient_name)
    kb = INGREDIENT_KB.get(canon, {})
    func = CULINARY_FUNCTIONS.get(canon, "flavor_body")
    forbidden = {a.lower() for a in (forbidden_allergens or [])}

    raw_subs = kb.get("subs", [])
    evaluated_subs = []
    for s in raw_subs:
        sub_canon, _ = normalize_ingredient(s["name"].split("+")[0].split("(")[0].strip())
        sub_kb = INGREDIENT_KB.get(sub_canon, {})
        sub_allergen = sub_kb.get("allergen")
        if sub_allergen and sub_allergen.lower() in forbidden:
            continue
        if diet_mode and diet_mode.lower() == "vegan" and sub_allergen in ("dairy", "egg", "fish"):
            continue
        if diet_mode and diet_mode.lower() == "jain" and sub_kb and not sub_kb.get("jain_safe", True):
            continue

        sub_func = CULINARY_FUNCTIONS.get(sub_canon, func)
        func_match = sub_func.split("_")[0] == func.split("_")[0]
        evaluated_subs.append({
            "substitute": s["name"],
            "ratio": s["ratio"],
            "taste_and_texture_impact": s["impact"],
            "culinary_function_preserved": func_match,
            "allergen": sub_allergen,
            "jain_safe": sub_kb.get("jain_safe", True),
        })

    prep_warnings = [
        {"state": st, "warning": info["swap_warning"]}
        for st, info in PREPARATION_STATES.items()
        if info["base"] == canon
    ]

    return {
        "query": ingredient_name,
        "canonical_ingredient": canon,
        "normalization": norm_note,
        "culinary_function": func,
        "recipe_context": recipe_context["name"] if recipe_context else None,
        "preparation_state_warnings": prep_warnings,
        "safe_substitutes": evaluated_subs,
    }
