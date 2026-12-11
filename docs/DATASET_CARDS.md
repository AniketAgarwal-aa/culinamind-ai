# Dataset Cards — CulinaMind AI v3.0

## 1. Curated Multi-Regional Recipe Corpus
- **Files**: `backend/data/recipes_seed.py`, `backend/data/regional_recipes_ext.py`, `backend/data/corpus.py`, `data/recipes_dataset.csv`, `data/dataset_registry.json`
- **Size**: **40 canonical recipes** spanning Regional Indian (Maharashtrian Poha, Chettinad Pepper Mushroom, Kerala Coconut Ishtu, Gujarati Khaman Dhokla, Bengali Begun Shorshe, Punjabi Baingan Bharta, Rajasthani Gatte ki Sabzi, South Indian Rava Upma, Andhra Bendakaya Pulusu, Kashmiri Chaman, Hostel Electric-Kettle Oats Khichdi, Jain Paneer Makhani, Palak Paneer, etc.) and global cuisines (Italian, Mediterranean, Pan-Asian, Mexican, Middle Eastern, American).
- **Schema**: Canonical `id`, `name`, `cuisine`, `category`, `diet_type`, `dietary_tags`, `ayurvedic_dosha`, `difficulty`, `prep_time_min`, `cook_time_min`, `servings`, `estimated_cost_inr`, macros (`calories`, `protein_g`, `carbs_g`, `fat_g`, `fiber_g`), `allergens`, `flavor_profile`, structured `ingredients` (`name`, `qty`, `unit`, `category`), `utensils`, timed `steps`, `plating_guide`, and `youtube_query`.
- **Provenance & Limitations**: Hand-curated academic and culinary engineering dataset authored for CulinaMind AI. Costs are approximate Indian retail reference estimates (INR) and vary by city/season.

## 2. Multilingual & Hinglish Ingredient Lexicon
- **File**: `backend/data/multilingual_lexicon.py`
- **Coverage**: **70+ Hindi, Hinglish, Marathi, Tamil, Telugu, Kannada, Malayalam, Bengali, and Gujarati aliases** mapped to canonical English ingredient IDs (e.g., `pyaaz`/`kanda` -> `onion`, `batata`/`aloo` -> `potato`, `palak` -> `spinach`, `dahi` -> `yogurt`, `haldi` -> `turmeric`, `lehsun` -> `garlic`, `kaju` -> `cashews`).
- **Preparation-State Rules & Culinary Functions**: 59 ingredients mapped to functional culinary roles plus preparation-state warnings (e.g., fresh vs. dried herbs, whole vs. ground spices).

## 3. Deterministic Food Composition Reference Table
- **File**: `backend/data/multilingual_lexicon.py` (`FOOD_COMPOSITION_100G`)
- **Coverage**: **50+ core ingredients** with per-100g `kcal`, `protein`, `carbs`, `fat`, `fiber`, `sodium_mg`, standard household unit-to-gram conversions, and reference provenance (`IFCT-2017` / `USDA-FDC` reference subset).
- **Uncertainty Handling**: `backend/ai/nutrition_engine.py` propagates an explicit uncertainty band ($\pm 8\%$ base variance plus unmapped ingredient penalty up to $\pm 35\%$). Outputs are strictly informational, not clinical or medical advice.

## 4. Culinary Substitution Knowledge Graph
- **File**: `backend/data/culinary_knowledge.py` (`INGREDIENT_KB`)
- **Coverage**: 50+ ingredient nodes with Jain-safety flags, allergen tags, store categories, and ratio/impact-annotated substitution edges exposed via `GET /api/knowledge-graph` and rendered as an interactive 2D SVG graph in the frontend.
