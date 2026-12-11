"""Hybrid TF-IDF + Substitution Graph + Online Rocchio Preference Learning Recipe Recommender."""

import math
import re
from collections import Counter, defaultdict
from typing import Dict, List, Any, Optional, Tuple

from backend.data.culinary_knowledge import INGREDIENT_KB
from backend.data.multilingual_lexicon import normalize_ingredient


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class HybridRecipeRecommender:
    """
    First-principles Hybrid AI Recipe Recommender combining:
      1. TF-IDF + Cosine Similarity over ingredients, flavors, cuisine & dietary metadata
      2. Pantry Ingredient Coverage + Knowledge-Graph Substitution Rescue
      3. Online Rocchio / Collaborative Taste Vector updated from user likes/dislikes
      4. Explainable AI (XAI) score attribution
    """

    def __init__(self, recipes: List[Dict[str, Any]]):
        self.recipes: List[Dict[str, Any]] = []
        self.doc_tf: Dict[str, Dict[str, float]] = {}
        self.idf: Dict[str, float] = {}
        self.doc_vectors: Dict[str, Dict[str, float]] = {}
        self.doc_norms: Dict[str, float] = {}
        self.user_taste_vector: Dict[str, float] = defaultdict(float)
        self.fit(recipes)

    def _recipe_tokens(self, recipe: Dict[str, Any]) -> List[str]:
        tokens: List[str] = []
        tokens.extend(_tokenize(recipe["name"]) * 2)
        tokens.extend(_tokenize(recipe["cuisine"]) * 2)
        tokens.extend(_tokenize(recipe["category"]))
        for tag in recipe.get("dietary_tags", []):
            tokens.extend(_tokenize(tag))
        for dosha in recipe.get("ayurvedic_dosha", []):
            tokens.append(f"dosha_{dosha.lower()}")
        for flavor in recipe.get("flavor_profile", []):
            tokens.append(f"flavor_{flavor.lower()}")
        for ing in recipe.get("ingredients", []):
            ing_tokens = _tokenize(ing["name"])
            tokens.extend(ing_tokens * 3)
            # Bigram for multi-word ingredients like "raw banana" or "moong dal"
            if len(ing_tokens) >= 2:
                tokens.append("_".join(ing_tokens))
        return tokens

    def fit(self, recipes: List[Dict[str, Any]]) -> None:
        """Build TF-IDF index over all recipes."""
        self.recipes = list(recipes)
        n_docs = max(len(self.recipes), 1)
        df: Counter = Counter()
        self.doc_tf.clear()

        for r in self.recipes:
            tokens = self._recipe_tokens(r)
            counts = Counter(tokens)
            total = max(len(tokens), 1)
            tf = {t: (1.0 + math.log(c)) / math.sqrt(total) for t, c in counts.items()}
            self.doc_tf[r["id"]] = tf
            for t in counts:
                df[t] += 1

        self.idf = {t: math.log((n_docs + 1) / (freq + 1)) + 1.0 for t, freq in df.items()}
        self.doc_vectors.clear()
        self.doc_norms.clear()

        for r in self.recipes:
            rid = r["id"]
            vec = {t: val * self.idf.get(t, 1.0) for t, val in self.doc_tf[rid].items()}
            norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
            self.doc_vectors[rid] = vec
            self.doc_norms[rid] = norm

    def update_user_taste(self, recipe_id: str, rating: float) -> None:
        """Rocchio online preference learning: shift user taste vector toward liked recipes & away from disliked."""
        vec = self.doc_vectors.get(recipe_id)
        if not vec:
            return
        # Center rating around 3.0 -> [-2, +2], normalized to [-0.5, +0.5]
        alpha = (rating - 3.0) * 0.25
        for term, weight in vec.items():
            self.user_taste_vector[term] = self.user_taste_vector.get(term, 0.0) + alpha * weight

    def _cosine(self, v1: Dict[str, float], norm1: float, v2: Dict[str, float], norm2: float) -> float:
        if not v1 or not v2 or norm1 == 0 or norm2 == 0:
            return 0.0
        if len(v1) > len(v2):
            v1, v2 = v2, v1
        dot = sum(val * v2.get(k, 0.0) for k, val in v1.items())
        return dot / (norm1 * norm2)

    def _query_vector(self, query_text: str, pantry: List[str], flavors: List[str], dosha: Optional[str]) -> Tuple[Dict[str, float], float]:
        tokens = _tokenize(query_text)
        for item in pantry:
            it = _tokenize(item)
            tokens.extend(it * 3)
            if len(it) >= 2:
                tokens.append("_".join(it))
        for fl in flavors:
            tokens.append(f"flavor_{fl.lower()}")
        if dosha:
            tokens.append(f"dosha_{dosha.lower()}")
        if not tokens:
            return {}, 0.0
        counts = Counter(tokens)
        vec = {t: (1.0 + math.log(c)) * self.idf.get(t, 1.0) for t, c in counts.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return vec, norm

    def _match_pantry_with_substitutions(
        self, recipe: Dict[str, Any], pantry_set: set
    ) -> Tuple[List[str], List[str], List[Dict[str, str]], float]:
        matched: List[str] = []
        missing: List[str] = []
        substitutions: List[Dict[str, str]] = []
        credit = 0.0
        ings = recipe.get("ingredients", [])
        if not ings:
            return matched, missing, substitutions, 0.0

        for ing in ings:
            name = ing["name"].lower().strip()
            # Direct or substring match
            if any(p in name or name in p for p in pantry_set):
                matched.append(ing["name"])
                credit += 1.0
            else:
                # Check culinary knowledge graph for a pantry-available substitute
                kb_entry = INGREDIENT_KB.get(name, {})
                found_sub = None
                for sub in kb_entry.get("subs", []):
                    sub_name = sub["name"].lower()
                    if any(p in sub_name or sub_name in p for p in pantry_set):
                        found_sub = sub
                        break
                if found_sub:
                    substitutions.append({
                        "missing": ing["name"],
                        "substitute": found_sub["name"],
                        "ratio": found_sub["ratio"],
                        "impact": found_sub["impact"],
                    })
                    credit += 0.72  # Substitution rescue partial credit
                else:
                    missing.append(ing["name"])

        coverage = credit / len(ings)
        return matched, missing, substitutions, round(coverage, 4)

    def recommend(
        self,
        pantry_ingredients: Optional[List[str]] = None,
        query: str = "",
        diet_filter: Optional[str] = None,
        cuisine: Optional[str] = None,
        difficulty: Optional[str] = None,
        max_time_min: Optional[int] = None,
        max_calories: Optional[int] = None,
        max_budget_inr: Optional[int] = None,
        ayurvedic_dosha: Optional[str] = None,
        exclude_allergens: Optional[List[str]] = None,
        available_utensils: Optional[List[str]] = None,
        preferred_flavors: Optional[List[str]] = None,
        top_k: int = 12,
    ) -> List[Dict[str, Any]]:
        pantry = [normalize_ingredient(p)[0] for p in (pantry_ingredients or []) if p.strip()]
        pantry_set = set(pantry)
        norm_query_tokens = [normalize_ingredient(tok)[0] for tok in _tokenize(query)]
        norm_query = f"{query} {' '.join(norm_query_tokens)}".strip()
        allergens_set = {a.strip().lower() for a in (exclude_allergens or []) if a.strip()}
        utensils_set = {u.strip().lower() for u in (available_utensils or []) if u.strip()}
        flavors = [f.strip().lower() for f in (preferred_flavors or []) if f.strip()]

        q_vec, q_norm = self._query_vector(norm_query, pantry, flavors, ayurvedic_dosha)
        taste_norm = math.sqrt(sum(v * v for v in self.user_taste_vector.values())) if self.user_taste_vector else 0.0

        scored: List[Dict[str, Any]] = []

        for r in self.recipes:
            # --- Hard Dietary / Safety Filters ---
            if diet_filter and diet_filter.lower() != "all":
                df_low = diet_filter.lower()
                tags = [t.lower() for t in r.get("dietary_tags", [])]
                if df_low == "veg" and r["diet_type"] not in ("veg", "vegan", "jain"):
                    continue
                elif df_low == "vegan" and "vegan" not in tags:
                    continue
                elif df_low == "jain" and "jain" not in tags:
                    continue
                elif df_low == "non-veg" and r["diet_type"] != "non-veg":
                    continue
                elif df_low == "eggetarian" and r["diet_type"] not in ("eggetarian", "veg", "vegan", "jain"):
                    continue
                elif df_low not in ("veg", "vegan", "jain", "non-veg", "eggetarian") and df_low not in tags:
                    continue

            if cuisine and cuisine.lower() != "all" and r["cuisine"].lower() != cuisine.lower():
                continue

            if difficulty and difficulty.lower() != "all" and r["difficulty"].lower() != difficulty.lower():
                continue

            total_time = r["prep_time_min"] + r["cook_time_min"]
            if max_time_min and total_time > max_time_min:
                continue

            if max_calories and r["calories"] > max_calories:
                continue

            if max_budget_inr and r["estimated_cost_inr"] > max_budget_inr:
                continue

            if ayurvedic_dosha and ayurvedic_dosha.lower() != "all":
                if ayurvedic_dosha.lower() not in [d.lower() for d in r.get("ayurvedic_dosha", [])]:
                    continue

            if allergens_set:
                recipe_allergens = {a.lower() for a in r.get("allergens", [])}
                if recipe_allergens.intersection(allergens_set):
                    continue

            # --- Hybrid AI Scoring ---
            matched, missing, subs, pantry_cov = self._match_pantry_with_substitutions(r, pantry_set)
            tfidf_sim = self._cosine(q_vec, q_norm, self.doc_vectors[r["id"]], self.doc_norms[r["id"]]) if q_vec else 0.0
            taste_sim = self._cosine(self.user_taste_vector, taste_norm, self.doc_vectors[r["id"]], self.doc_norms[r["id"]]) if taste_norm > 0 else 0.0
            rating_norm = (r.get("rating", 4.5) - 3.0) / 2.0  # [0..1]

            # Utensil compatibility bonus
            utensil_bonus = 0.0
            missing_utensils: List[str] = []
            if utensils_set:
                req_u = r.get("utensils", [])
                matched_u = sum(1 for u in req_u if any(avail in u.lower() for avail in utensils_set))
                missing_utensils = [u for u in req_u if not any(avail in u.lower() for avail in utensils_set)]
                utensil_bonus = (matched_u / max(len(req_u), 1)) * 0.08

            if pantry_set or query or flavors:
                composite = (
                    0.48 * pantry_cov
                    + 0.30 * tfidf_sim
                    + 0.12 * max(taste_sim, 0.0)
                    + 0.10 * rating_norm
                    + utensil_bonus
                )
            else:
                composite = 0.55 * rating_norm + 0.35 * max(taste_sim + 0.5, 0.0) + 0.10

            reasons: List[str] = []
            if pantry_set:
                reasons.append(f"{len(matched)}/{len(r['ingredients'])} pantry ingredients matched")
            if subs:
                reasons.append(f"{len(subs)} smart substitution(s) unlocked")
            if tfidf_sim > 0.15:
                reasons.append(f"strong semantic match ({int(tfidf_sim * 100)}%)")
            if taste_sim > 0.08:
                reasons.append("boosted by your learned taste profile")
            if ayurvedic_dosha and ayurvedic_dosha.lower() != "all":
                reasons.append(f"balances {ayurvedic_dosha} dosha")
            if not reasons:
                reasons.append(f"top-rated {r['cuisine']} recipe ({r['rating']}★)")

            scored.append({
                "recipe": r,
                "ai_score": round(min(composite * 100, 99.5), 1),
                "xai_breakdown": {
                    "pantry_coverage_pct": round(pantry_cov * 100, 1),
                    "tfidf_cosine_pct": round(tfidf_sim * 100, 1),
                    "taste_affinity_pct": round(max(taste_sim, 0.0) * 100, 1),
                    "matched_ingredients": matched,
                    "missing_ingredients": missing,
                    "smart_substitutions": subs,
                    "missing_utensils": missing_utensils,
                    "explanation": " • ".join(reasons),
                },
            })

        scored.sort(key=lambda x: (x["ai_score"], x["recipe"]["rating"]), reverse=True)
        return scored[:top_k]

    @staticmethod
    def scale_recipe(recipe: Dict[str, Any], target_servings: int) -> Dict[str, Any]:
        """Scale ingredient quantities and cost dynamically for any family/serving size."""
        base = max(recipe.get("servings", 1), 1)
        factor = target_servings / base
        scaled = dict(recipe)
        scaled["servings"] = target_servings
        scaled["estimated_cost_inr"] = round(recipe["estimated_cost_inr"] * factor)
        scaled["ingredients"] = [
            {
                **ing,
                "qty": round(ing["qty"] * factor, 2),
            }
            for ing in recipe["ingredients"]
        ]
        return scaled

    @staticmethod
    def adapt_cuisine(recipe: Dict[str, Any], target_cuisine: str) -> Dict[str, Any]:
        """Generate AI multi-cuisine flavor & spice adaptation overlay."""
        profiles = {
            "Indian": {"aromatics": "cumin, turmeric, garam masala, fresh coriander", "fat": "ghee or mustard oil", "finish": "squeeze of lime & toasted cumin"},
            "Italian": {"aromatics": "fresh basil, oregano, crushed black pepper, olive oil", "fat": "extra-virgin olive oil", "finish": "grated cheese & torn basil leaves"},
            "Mexican": {"aromatics": "roasted cumin, smoked paprika, cilantro, lime", "fat": "avocado or olive oil", "finish": "lime zest & diced avocado"},
            "Pan-Asian": {"aromatics": "ginger, soy sauce/tamari, sesame, chili flakes", "fat": "sesame or neutral oil", "finish": "crushed roasted peanuts & scallions"},
            "Mediterranean": {"aromatics": "lemon zest, oregano, olive oil, garlic/hing", "fat": "extra-virgin olive oil", "finish": "cold-pressed olive oil & fresh herbs"},
        }
        prof = profiles.get(target_cuisine, profiles["Indian"])
        return {
            "original_name": recipe["name"],
            "adapted_name": f"{target_cuisine}-Style {recipe['name']}",
            "target_cuisine": target_cuisine,
            "aromatic_swap": prof["aromatics"],
            "cooking_fat": prof["fat"],
            "finishing_touch": prof["finish"],
            "adaptation_note": f"Keep the core base protein & vegetables from '{recipe['name']}', swap the tempering/seasoning to {prof['aromatics']}, cook in {prof['fat']}, and finish with {prof['finish']}.",
        }
