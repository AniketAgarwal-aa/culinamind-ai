"""Multilingual/Hinglish Ingredient Normalization, Preparation States & Food Composition Table."""

from typing import Dict, Any, List, Tuple

# ---------------------------------------------------------------------------
# 1. Multilingual & Regional Indian Alias -> Canonical Ingredient Mapping
#    Supports Hindi, Hinglish, Tamil, Telugu, Kannada, Malayalam, Bengali, Marathi, Gujarati
# ---------------------------------------------------------------------------
MULTILINGUAL_ALIASES: Dict[str, str] = {
    # Hindi / Hinglish
    "tamatar": "tomato", "pyaaz": "onion", "pyaz": "onion", "kanda": "onion",
    "lahsun": "garlic", "lehsun": "garlic", "adrak": "ginger", "aloo": "potato",
    "alu": "potato", "palak": "spinach", "dahi": "yogurt", "makkhan": "butter",
    "malai": "heavy cream", "chawal": "basmati rice", "atta": "whole wheat flour",
    "gehun ka atta": "whole wheat flour", "chana": "chickpeas", "chole": "chickpeas",
    "kabuli chana": "chickpeas", "haldi": "turmeric", "jeera": "cumin", "zeera": "cumin",
    "hing": "asafoetida (hing)", "dhaniya": "coriander", "nimbu": "lemon",
    "shimla mirch": "bell pepper", "kela": "banana", "kacha kela": "raw banana",
    "kaccha kela": "raw banana", "moongfali": "peanuts", "singdana": "peanuts",
    "kaju": "cashews", "kheera": "cucumber", "kakdi": "cucumber", "doodh": "milk",
    "anda": "eggs", "ande": "eggs", "murgh": "chicken breast", "nariyal doodh": "coconut milk",
    "besan": "besan", "chana dal flour": "besan", "shahad": "honey", "gud": "honey",
    "methi": "spinach", "lauki": "zucchini", "baingan": "eggplant", "brinjal": "eggplant",
    "gobi": "cauliflower", "gobhi": "cauliflower", "matar": "green peas", "bhindi": "okra",
    "sarson": "mustard seeds", "rai": "mustard seeds", "kadi patta": "curry leaves",
    "imli": "tamarind", "narangi": "orange", "poha": "poha", "suji": "semolina", "rava": "semolina",
    # Tamil / Telugu / Kannada / Malayalam
    "thakkali": "tomato", "vengayam": "onion", "poondu": "garlic", "inji": "ginger",
    "urulaikizhangu": "potato", "keerai": "spinach", "thayir": "yogurt", "vennai": "butter",
    "arisi": "basmati rice", "manjal": "turmeric", "seeragam": "cumin", "perungayam": "asafoetida (hing)",
    "kothamalli": "coriander", "elumichai": "lemon", "vazhakkai": "raw banana", "verkadalai": "peanuts",
    "ullipayalu": "onion", "vellulli": "garlic", "allam": "ginger", "pasupu": "turmeric",
    "jeelakarra": "cumin", "thenga paal": "coconut milk", "kariveppilai": "curry leaves",
    # Bengali / Marathi / Gujarati
    "peyaj": "onion", "roshun": "garlic", "ada": "ginger", "doi": "yogurt", "holud": "turmeric",
    "dhonepata": "coriander", "lebu": "lemon", "batata": "potato", "lasun": "garlic",
    "kothimbir": "coriander", "limbu": "lemon", "shengdane": "peanuts", "chana no lot": "besan",
}

# ---------------------------------------------------------------------------
# 2. Preparation-State Culinary Modifiers (distinguishes non-interchangeable states)
# ---------------------------------------------------------------------------
PREPARATION_STATES: Dict[str, Dict[str, Any]] = {
    "caramelized onion": {"base": "onion", "function": "sweet_umami_base", "swap_warning": "Raw onion cannot replace caramelized onion without 20–25 min slow browning."},
    "tomato paste": {"base": "tomato", "function": "concentrated_umami_acid", "swap_warning": "3x more concentrated than fresh tomato; use 1 tbsp paste + 2 tbsp water per medium tomato."},
    "roasted cumin powder": {"base": "cumin", "function": "finishing_aromatic", "swap_warning": "Whole cumin seeds require hot oil tempering; roasted powder is added at the end."},
    "hung curd": {"base": "yogurt", "function": "thick_marinade_binder", "swap_warning": "Regular watery yogurt will thin out tandoori marinades unless strained 30 mins."},
    "soaked cashews": {"base": "cashews", "function": "creamy_emulsifier", "swap_warning": "Dry unsoaked cashews blend grainy; soak 15 mins in hot water first."},
    "cooked chickpeas": {"base": "chickpeas", "function": "protein_core", "swap_warning": "Dry chickpeas require 8h soaking + pressure cooking before use."},
    "chilled rice": {"base": "basmati rice", "function": "starch_base", "swap_warning": "Freshly steamed hot rice turns mushy in stir-fries; cool at least 2 hours."},
}

# ---------------------------------------------------------------------------
# 3. Canonical Ingredient Culinary Functions (for substitution reasoning & ML)
# ---------------------------------------------------------------------------
CULINARY_FUNCTIONS: Dict[str, str] = {
    "tomato": "acidity_umami", "lemon": "acidity_brightener", "tamarind": "acidity_umami",
    "onion": "aromatic_base", "garlic": "aromatic_base", "ginger": "aromatic_warmth",
    "asafoetida (hing)": "aromatic_tempering", "cumin": "aromatic_tempering",
    "turmeric": "color_earthy_spice", "garam masala": "aromatic_finisher",
    "mustard seeds": "aromatic_tempering", "curry leaves": "aromatic_tempering",
    "paneer": "protein_structure", "tofu": "protein_structure", "chicken breast": "protein_structure",
    "salmon": "protein_structure", "eggs": "binding_protein", "chickpeas": "protein_fiber_core",
    "moong dal": "protein_thickener", "besan": "binding_thickener",
    "butter": "fat_emulsifier", "ghee": "fat_aromatic", "olive oil": "fat_medium",
    "heavy cream": "richness_thickener", "coconut milk": "richness_thickener",
    "yogurt": "acidity_tenderizer", "cashews": "creamy_thickener", "mozzarella cheese": "melting_binder",
    "basmati rice": "starch_base", "quinoa": "starch_protein_base", "oats": "fiber_starch_base",
    "pasta": "starch_base", "rice noodles": "starch_base", "whole wheat flour": "gluten_structure",
    "bread": "starch_base", "tortilla": "wrap_structure", "poha": "light_starch_base",
    "semolina": "granular_starch_base", "potato": "starch_body", "raw banana": "starch_body",
    "spinach": "leafy_micronutrient", "broccoli": "cruciferous_texture", "cauliflower": "cruciferous_body",
    "bell pepper": "sweet_crunch", "cucumber": "cooling_hydration", "zucchini": "mild_vegetable_body",
    "mushroom": "umami_texture", "avocado": "creamy_fat", "banana": "natural_sweetener_binder",
    "cocoa powder": "bitter_flavor_base", "honey": "natural_sweetener", "soy sauce": "umami_salinity",
    "peanuts": "crunchy_fat_protein", "basil": "fresh_herb_finish", "coriander": "fresh_herb_finish",
    "milk": "liquid_dairy_base", "eggplant": "meaty_vegetable_body", "green peas": "sweet_starch_veg",
    "okra": "mucilage_vegetable",
}

# ---------------------------------------------------------------------------
# 4. Food Composition Table (per 100g edible portion — IFCT-2017 / USDA-FDC Reference)
#    Includes transparent provenance & unit-weight conversion (grams per common unit)
# ---------------------------------------------------------------------------
FOOD_COMPOSITION_100G: Dict[str, Dict[str, Any]] = {
    "tomato": {"kcal": 18, "protein": 0.9, "carbs": 3.9, "fat": 0.2, "fiber": 1.2, "sodium_mg": 5, "unit_g": {"medium": 120, "small": 80, "g": 1}, "source": "USDA-FDC #11529"},
    "onion": {"kcal": 40, "protein": 1.1, "carbs": 9.3, "fat": 0.1, "fiber": 1.7, "sodium_mg": 4, "unit_g": {"medium": 110, "small": 70, "g": 1}, "source": "IFCT-2017 / USDA-FDC"},
    "garlic": {"kcal": 149, "protein": 6.4, "carbs": 33.1, "fat": 0.5, "fiber": 2.1, "sodium_mg": 17, "unit_g": {"cloves": 4, "g": 1}, "source": "USDA-FDC #11215"},
    "ginger": {"kcal": 80, "protein": 1.8, "carbs": 17.8, "fat": 0.8, "fiber": 2.0, "sodium_mg": 13, "unit_g": {"inch": 12, "tsp grated": 4, "g": 1}, "source": "IFCT-2017"},
    "potato": {"kcal": 77, "protein": 2.0, "carbs": 17.5, "fat": 0.1, "fiber": 2.2, "sodium_mg": 6, "unit_g": {"medium": 150, "g": 1}, "source": "IFCT-2017"},
    "raw banana": {"kcal": 122, "protein": 1.3, "carbs": 31.9, "fat": 0.4, "fiber": 2.3, "sodium_mg": 4, "unit_g": {"medium": 140, "g": 1}, "source": "IFCT-2017"},
    "spinach": {"kcal": 23, "protein": 2.9, "carbs": 3.6, "fat": 0.4, "fiber": 2.2, "sodium_mg": 79, "unit_g": {"g": 1, "cup": 30}, "source": "USDA-FDC #11457"},
    "paneer": {"kcal": 265, "protein": 18.3, "carbs": 1.2, "fat": 20.8, "fiber": 0.0, "sodium_mg": 22, "unit_g": {"g": 1}, "source": "IFCT-2017"},
    "tofu": {"kcal": 144, "protein": 15.8, "carbs": 3.5, "fat": 8.7, "fiber": 2.3, "sodium_mg": 14, "unit_g": {"g": 1}, "source": "USDA-FDC #16427"},
    "chicken breast": {"kcal": 165, "protein": 31.0, "carbs": 0.0, "fat": 3.6, "fiber": 0.0, "sodium_mg": 74, "unit_g": {"g": 1}, "source": "USDA-FDC #05064"},
    "salmon": {"kcal": 208, "protein": 20.4, "carbs": 0.0, "fat": 13.4, "fiber": 0.0, "sodium_mg": 59, "unit_g": {"g": 1}, "source": "USDA-FDC #15076"},
    "eggs": {"kcal": 143, "protein": 12.6, "carbs": 0.7, "fat": 9.5, "fiber": 0.0, "sodium_mg": 142, "unit_g": {"pieces": 50, "g": 1}, "source": "USDA-FDC #01123"},
    "milk": {"kcal": 60, "protein": 3.2, "carbs": 4.8, "fat": 3.2, "fiber": 0.0, "sodium_mg": 44, "unit_g": {"ml": 1, "g": 1}, "source": "IFCT-2017"},
    "yogurt": {"kcal": 61, "protein": 3.5, "carbs": 4.7, "fat": 3.3, "fiber": 0.0, "sodium_mg": 46, "unit_g": {"g": 1, "tbsp": 15}, "source": "IFCT-2017"},
    "butter": {"kcal": 717, "protein": 0.9, "carbs": 0.1, "fat": 81.1, "fiber": 0.0, "sodium_mg": 11, "unit_g": {"tbsp": 14, "tsp": 5, "g": 1}, "source": "USDA-FDC #01145"},
    "ghee": {"kcal": 900, "protein": 0.0, "carbs": 0.0, "fat": 99.5, "fiber": 0.0, "sodium_mg": 0, "unit_g": {"tbsp": 14, "tsp": 5, "g": 1}, "source": "IFCT-2017"},
    "heavy cream": {"kcal": 340, "protein": 2.8, "carbs": 2.7, "fat": 36.1, "fiber": 0.0, "sodium_mg": 27, "unit_g": {"tbsp": 15, "ml": 1, "g": 1}, "source": "USDA-FDC #01053"},
    "mozzarella cheese": {"kcal": 280, "protein": 27.5, "carbs": 3.1, "fat": 17.1, "fiber": 0.0, "sodium_mg": 627, "unit_g": {"g": 1}, "source": "USDA-FDC #01028"},
    "basmati rice": {"kcal": 356, "protein": 7.1, "carbs": 78.2, "fat": 0.7, "fiber": 1.3, "sodium_mg": 5, "unit_g": {"g": 1, "g cooked": 0.36}, "source": "IFCT-2017"},
    "quinoa": {"kcal": 368, "protein": 14.1, "carbs": 64.2, "fat": 6.1, "fiber": 7.0, "sodium_mg": 5, "unit_g": {"g": 1}, "source": "USDA-FDC #20035"},
    "oats": {"kcal": 389, "protein": 16.9, "carbs": 66.3, "fat": 6.9, "fiber": 10.6, "sodium_mg": 2, "unit_g": {"g": 1}, "source": "USDA-FDC #08120"},
    "moong dal": {"kcal": 347, "protein": 23.9, "carbs": 62.6, "fat": 1.2, "fiber": 16.3, "sodium_mg": 15, "unit_g": {"g": 1, "g soaked": 0.55}, "source": "IFCT-2017"},
    "chickpeas": {"kcal": 164, "protein": 8.9, "carbs": 27.4, "fat": 2.6, "fiber": 7.6, "sodium_mg": 7, "unit_g": {"g cooked": 1, "g": 1}, "source": "USDA-FDC #16057"},
    "pasta": {"kcal": 371, "protein": 13.0, "carbs": 74.7, "fat": 1.5, "fiber": 3.2, "sodium_mg": 6, "unit_g": {"g": 1}, "source": "USDA-FDC #20420"},
    "whole wheat flour": {"kcal": 340, "protein": 13.2, "carbs": 72.0, "fat": 2.5, "fiber": 10.7, "sodium_mg": 2, "unit_g": {"g": 1}, "source": "IFCT-2017"},
    "besan": {"kcal": 387, "protein": 22.4, "carbs": 57.8, "fat": 6.7, "fiber": 10.8, "sodium_mg": 64, "unit_g": {"g": 1}, "source": "IFCT-2017"},
    "rice noodles": {"kcal": 364, "protein": 5.9, "carbs": 80.2, "fat": 0.6, "fiber": 1.6, "sodium_mg": 182, "unit_g": {"g": 1}, "source": "USDA-FDC #20133"},
    "bread": {"kcal": 265, "protein": 9.0, "carbs": 49.0, "fat": 3.2, "fiber": 4.0, "sodium_mg": 490, "unit_g": {"slices": 35, "g": 1}, "source": "USDA-FDC #18075"},
    "tortilla": {"kcal": 310, "protein": 8.5, "carbs": 52.0, "fat": 7.5, "fiber": 4.5, "sodium_mg": 520, "unit_g": {"large": 55, "whole wheat": 55, "g": 1}, "source": "USDA-FDC"},
    "olive oil": {"kcal": 884, "protein": 0.0, "carbs": 0.0, "fat": 100.0, "fiber": 0.0, "sodium_mg": 2, "unit_g": {"tbsp": 13.5, "tsp": 4.5, "g": 1}, "source": "USDA-FDC #04053"},
    "soy sauce": {"kcal": 53, "protein": 8.1, "carbs": 4.9, "fat": 0.6, "fiber": 0.8, "sodium_mg": 5493, "unit_g": {"tbsp": 16, "tsp": 5, "ml": 1}, "source": "USDA-FDC #16124"},
    "coconut milk": {"kcal": 230, "protein": 2.3, "carbs": 5.5, "fat": 23.8, "fiber": 2.2, "sodium_mg": 15, "unit_g": {"ml": 1, "g": 1}, "source": "IFCT-2017"},
    "bell pepper": {"kcal": 31, "protein": 1.0, "carbs": 6.0, "fat": 0.3, "fiber": 2.1, "sodium_mg": 4, "unit_g": {"medium": 120, "g": 1}, "source": "USDA-FDC #11821"},
    "broccoli": {"kcal": 34, "protein": 2.8, "carbs": 6.6, "fat": 0.4, "fiber": 2.6, "sodium_mg": 33, "unit_g": {"g": 1}, "source": "USDA-FDC #11090"},
    "cucumber": {"kcal": 15, "protein": 0.7, "carbs": 3.6, "fat": 0.1, "fiber": 0.5, "sodium_mg": 2, "unit_g": {"medium": 200, "g": 1}, "source": "IFCT-2017"},
    "avocado": {"kcal": 160, "protein": 2.0, "carbs": 8.5, "fat": 14.7, "fiber": 6.7, "sodium_mg": 7, "unit_g": {"medium": 150, "g": 1}, "source": "USDA-FDC #09037"},
    "lemon": {"kcal": 29, "protein": 1.1, "carbs": 9.3, "fat": 0.3, "fiber": 2.8, "sodium_mg": 2, "unit_g": {"piece": 45, "g": 1}, "source": "IFCT-2017"},
    "peanuts": {"kcal": 567, "protein": 25.8, "carbs": 16.1, "fat": 49.2, "fiber": 8.5, "sodium_mg": 18, "unit_g": {"g": 1}, "source": "IFCT-2017"},
    "cashews": {"kcal": 553, "protein": 18.2, "carbs": 30.2, "fat": 43.8, "fiber": 3.3, "sodium_mg": 12, "unit_g": {"g": 1}, "source": "IFCT-2017"},
    "mushroom": {"kcal": 22, "protein": 3.1, "carbs": 3.3, "fat": 0.3, "fiber": 1.0, "sodium_mg": 5, "unit_g": {"g": 1}, "source": "USDA-FDC #11260"},
    "zucchini": {"kcal": 17, "protein": 1.2, "carbs": 3.1, "fat": 0.3, "fiber": 1.0, "sodium_mg": 8, "unit_g": {"medium": 190, "g": 1}, "source": "USDA-FDC #11477"},
    "banana": {"kcal": 89, "protein": 1.1, "carbs": 22.8, "fat": 0.3, "fiber": 2.6, "sodium_mg": 1, "unit_g": {"medium": 118, "ripe": 118, "g": 1}, "source": "IFCT-2017"},
    "cocoa powder": {"kcal": 228, "protein": 19.6, "carbs": 57.9, "fat": 13.7, "fiber": 33.2, "sodium_mg": 21, "unit_g": {"tbsp": 5.5, "g": 1}, "source": "USDA-FDC #19165"},
    "honey": {"kcal": 304, "protein": 0.3, "carbs": 82.4, "fat": 0.0, "fiber": 0.2, "sodium_mg": 4, "unit_g": {"tsp": 7, "tbsp": 21, "g": 1}, "source": "USDA-FDC #19296"},
    "poha": {"kcal": 346, "protein": 6.6, "carbs": 77.3, "fat": 1.2, "fiber": 2.1, "sodium_mg": 10, "unit_g": {"g": 1}, "source": "IFCT-2017"},
    "semolina": {"kcal": 360, "protein": 12.7, "carbs": 72.8, "fat": 1.1, "fiber": 3.9, "sodium_mg": 1, "unit_g": {"g": 1}, "source": "IFCT-2017"},
    "cauliflower": {"kcal": 25, "protein": 1.9, "carbs": 5.0, "fat": 0.3, "fiber": 2.0, "sodium_mg": 30, "unit_g": {"g": 1}, "source": "IFCT-2017"},
    "eggplant": {"kcal": 25, "protein": 1.0, "carbs": 5.9, "fat": 0.2, "fiber": 3.0, "sodium_mg": 2, "unit_g": {"medium": 250, "g": 1}, "source": "IFCT-2017"},
    "green peas": {"kcal": 81, "protein": 5.4, "carbs": 14.5, "fat": 0.4, "fiber": 5.7, "sodium_mg": 5, "unit_g": {"g": 1}, "source": "IFCT-2017"},
    "okra": {"kcal": 33, "protein": 1.9, "carbs": 7.5, "fat": 0.2, "fiber": 3.2, "sodium_mg": 7, "unit_g": {"g": 1}, "source": "IFCT-2017"},
    "tamarind": {"kcal": 239, "protein": 2.8, "carbs": 62.5, "fat": 0.6, "fiber": 5.1, "sodium_mg": 28, "unit_g": {"tbsp": 15, "g": 1}, "source": "IFCT-2017"},
}


def normalize_ingredient(raw: str) -> Tuple[str, str]:
    """Normalize multilingual/Hinglish ingredient name to canonical ID and note any alias mapping."""
    cleaned = raw.strip().lower()
    if cleaned in MULTILINGUAL_ALIASES:
        return MULTILINGUAL_ALIASES[cleaned], f"normalized from '{raw}'"
    # Check multi-word alias match
    for alias, canon in MULTILINGUAL_ALIASES.items():
        if alias == cleaned:
            return canon, f"normalized from '{raw}'"
    return cleaned, "canonical"
