"""Canonical Culinary Corpus Loader & Dataset Registry Generator."""

import json
from collections import Counter
from pathlib import Path
from typing import List, Dict, Any

from backend.data.recipes_seed import RECIPES_SEED
from backend.data.regional_recipes_ext import REGIONAL_RECIPES_EXT
from backend.data.culinary_knowledge import INGREDIENT_KB
from backend.data.multilingual_lexicon import MULTILINGUAL_ALIASES, FOOD_COMPOSITION_100G

ALL_RECIPES: List[Dict[str, Any]] = RECIPES_SEED + REGIONAL_RECIPES_EXT
RECIPE_BY_ID: Dict[str, Dict[str, Any]] = {r["id"]: r for r in ALL_RECIPES}


def build_dataset_registry() -> Dict[str, Any]:
    cuisine_counts = Counter(r["cuisine"] for r in ALL_RECIPES)
    diet_counts = Counter(r["diet_type"] for r in ALL_RECIPES)
    category_counts = Counter(r["category"] for r in ALL_RECIPES)
    return {
        "schema_version": "culinamind.dataset.v3",
        "total_canonical_recipes": len(ALL_RECIPES),
        "total_canonical_ingredients": len(INGREDIENT_KB),
        "multilingual_aliases_count": len(MULTILINGUAL_ALIASES),
        "food_composition_entries": len(FOOD_COMPOSITION_100G),
        "cuisine_distribution": dict(cuisine_counts),
        "diet_distribution": dict(diet_counts),
        "category_distribution": dict(category_counts),
        "sources": [
            {
                "id": "culinamind-first-party-corpus",
                "version": "3.0.0",
                "license": "MIT (Original First-Party Curated Culinary Corpus)",
                "records": len(ALL_RECIPES),
                "provenance": "Authored and validated for CulinaMind AI covering 14+ Indian regional traditions (Punjabi, Bengali, Gujarati, Rajasthani, Marathi, Tamil, Telugu, Kerala, Kashmiri, Jain, Ayurvedic, Student/Hostel) and global cuisines.",
                "known_limitations": "Curated medium-scale structured corpus (40 canonical dishes); designed to be extended with licensed external corpora (e.g. USDA FoodData Central, IFCT-2017, Open Food Facts) without redistributing restricted third-party datasets."
            },
            {
                "id": "nutrition-reference-table",
                "version": "IFCT-2017 / USDA-FDC Reference Subset",
                "license": "Public Domain (USDA FDC) / Academic Reference (IFCT-2017)",
                "records": len(FOOD_COMPOSITION_100G),
                "provenance": "Per-100g edible-portion reference macros & unit-weight conversions for deterministic recipe nutrition calculation with uncertainty propagation."
            },
            {
                "id": "openfoodfacts-live-api",
                "version": "v2 API",
                "license": "ODbL (Open Food Facts)",
                "records": "Live API + 7 offline fallback sample barcodes",
                "provenance": "Live runtime lookup for packaged barcode Nutri-Score (A-E) and NOVA processing group."
            }
        ],
    }


def save_dataset_registry(root: Path) -> str:
    out = root / "data" / "dataset_registry.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(build_dataset_registry(), indent=2), encoding="utf-8")
    return str(out)
