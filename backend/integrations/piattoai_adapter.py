"""Optional Versioned Interoperability Contract & Adapter for PiattoAI (piattoai.v1).

Keeps CulinaMind AI and PiattoAI strictly decoupled:
- CulinaMind operates 100% independently without PiattoAI.
- When a structured PiattoAI analysis payload is provided, this adapter normalizes its
  recognized ingredients, quantity ranges, allergens, and dish candidates into an
  executable CulinaMind culinary workflow (recipe discovery, adaptation, and pantry sync).
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

from backend.data.multilingual_lexicon import normalize_ingredient


class PiattoAIIngredient(BaseModel):
    name: str
    estimated_grams_min: Optional[float] = None
    estimated_grams_max: Optional[float] = None
    confidence: float = Field(default=0.7, ge=0.0, le=1.0)
    evidence_type: str = Field(default="visual_hypothesis", description="visual_hypothesis | package_label | user_confirmed")


class PiattoAIDishCandidate(BaseModel):
    dish_name: str
    cuisine: Optional[str] = None
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)


class PiattoAIAnalysisPayload(BaseModel):
    schema_version: str = Field(default="piattoai.v1")
    source_app: str = Field(default="PiattoAI")
    analysis_id: Optional[str] = None
    dish_candidates: List[PiattoAIDishCandidate] = Field(default_factory=list)
    recognized_ingredients: List[PiattoAIIngredient] = Field(default_factory=list)
    declared_allergens: List[str] = Field(default_factory=list)
    nutrition_estimate: Optional[Dict[str, Any]] = None
    provenance_notes: Optional[str] = None


def ingest_piattoai_payload(payload: PiattoAIAnalysisPayload, recommender) -> Dict[str, Any]:
    """
    Transforms an external PiattoAI structured observation into a CulinaMind culinary action plan
    without assuming visual hypotheses are exact or allergen-free.
    """
    normalized_ings = []
    low_conf_ings = []
    for item in payload.recognized_ingredients:
        canon, note = normalize_ingredient(item.name)
        entry = {
            "original_name": item.name,
            "canonical_id": canon,
            "confidence": item.confidence,
            "evidence_type": item.evidence_type,
            "estimated_grams_range": [item.estimated_grams_min, item.estimated_grams_max],
            "requires_user_confirmation": item.confidence < 0.75 or item.evidence_type == "visual_hypothesis",
        }
        normalized_ings.append(entry)
        if entry["requires_user_confirmation"]:
            low_conf_ings.append(canon)

    pantry_query = [e["canonical_id"] for e in normalized_ings if e["confidence"] >= 0.4]
    query_text = " ".join(c.dish_name for c in payload.dish_candidates[:2])
    recommendations = recommender.recommend(
        pantry_ingredients=pantry_query,
        query=query_text,
        top_k=5,
    )

    return {
        "adapter_version": "piattoai.v1",
        "integration_status": "optional_contract_adapter_active",
        "source_analysis_id": payload.analysis_id,
        "normalized_ingredients": normalized_ings,
        "items_needing_confirmation": low_conf_ings,
        "declared_allergens_preserved": payload.declared_allergens,
        "safety_note": "Visual ingredient hypotheses imported from PiattoAI require user confirmation before pantry deduction or allergen clearance.",
        "executable_recipe_matches": [
            {
                "recipe_id": r["recipe"]["id"],
                "name": r["recipe"]["name"],
                "cuisine": r["recipe"]["cuisine"],
                "ai_score": r["ai_score"],
                "explanation": r["xai_breakdown"]["explanation"],
            }
            for r in recommendations
        ],
    }
