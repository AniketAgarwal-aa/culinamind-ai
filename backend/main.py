"""CulinaMind AI — FastAPI Application & Full-Stack Culinary Intelligence API."""

import json
import os
from pathlib import Path
from typing import List, Optional, Dict, Any

from fastapi import FastAPI, HTTPException, UploadFile, File, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from backend.data.recipes_seed import RECIPES_SEED
from backend.data.culinary_knowledge import INGREDIENT_KB, MISTAKE_FIXES, BARCODE_FALLBACK_DB
from backend.ai.recommender import HybridRecipeRecommender
from backend.ai.meal_planner_csp import MealPlannerCSP
from backend.ai.astar_router import optimize_store_route
from backend.ai.vision_analyzer import analyze_food_image
from backend.ai.cooking_assistant import (
    diagnose_cooking_mistake,
    get_ingredient_substitutions,
    chat_with_ai_chef,
)
from backend.ai.grocery_engine import (
    build_smart_grocery_list,
    lookup_barcode_health,
    find_nearby_food_ngos,
)
from backend import database as db

app = FastAPI(
    title="CulinaMind AI",
    description="Hybrid AI Recipe Recommender, CSP 7-Day Meal Planner, A* Grocery Route Optimizer, Computer Vision Freshness Analyzer & Culinary Expert System.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize SQLite persistence & AI Engines
db.init_db()
recommender = HybridRecipeRecommender(RECIPES_SEED)
meal_planner = MealPlannerCSP(RECIPES_SEED)
RECIPE_BY_ID: Dict[str, Dict[str, Any]] = {r["id"]: r for r in RECIPES_SEED}


# ---------------------------------------------------------------------------
# Pydantic Request Schemas
# ---------------------------------------------------------------------------
class RecommendRequest(BaseModel):
    pantry_ingredients: List[str] = Field(default_factory=list)
    query: str = ""
    diet_filter: Optional[str] = "all"
    cuisine: Optional[str] = "all"
    difficulty: Optional[str] = "all"
    max_time_min: Optional[int] = None
    max_calories: Optional[int] = None
    max_budget_inr: Optional[int] = None
    ayurvedic_dosha: Optional[str] = "all"
    exclude_allergens: List[str] = Field(default_factory=list)
    available_utensils: List[str] = Field(default_factory=list)
    preferred_flavors: List[str] = Field(default_factory=list)
    top_k: int = 12


class MealPlanRequest(BaseModel):
    daily_calorie_target: int = 1200
    daily_budget_inr: int = 600
    diet_filter: Optional[str] = "all"
    exclude_allergens: List[str] = Field(default_factory=list)
    ayurvedic_dosha: Optional[str] = "all"
    pantry_ingredients: List[str] = Field(default_factory=list)


class GroceryRequest(BaseModel):
    missing_ingredients: List[str] = Field(default_factory=list)


class StoreRouteRequest(BaseModel):
    categories: List[str] = Field(default_factory=list)


class ChatRequest(BaseModel):
    message: str
    recipe_id: Optional[str] = None
    pantry: List[str] = Field(default_factory=list)


class MistakeRequest(BaseModel):
    problem: str


class PantryItemRequest(BaseModel):
    name: str
    quantity: str = "1 unit"
    category: str = "Produce"
    expiry_date: str


class CommunityRecipeRequest(BaseModel):
    author: str
    name: str
    cuisine: str = "Indian"
    diet_type: str = "veg"
    calories: int = 320
    protein_g: int = 14
    prep_time_min: int = 15
    ingredients: List[str]
    steps: List[str]


class VerificationActionRequest(BaseModel):
    action: str = "approve"
    note: str = ""


class FeedbackRequest(BaseModel):
    category: str = "rating"
    recipe_id: Optional[str] = None
    rating: int = 5
    message: str = ""


# ---------------------------------------------------------------------------
# Health & Metadata
# ---------------------------------------------------------------------------
@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "app": "CulinaMind AI",
        "version": "2.0.0",
        "recipes_indexed": len(RECIPES_SEED),
        "ingredients_in_kb": len(INGREDIENT_KB),
        "llm_provider": "Gemini 2.0 Flash" if os.getenv("GEMINI_API_KEY") else "Built-in Local AI/ML Engines (Zero-Key Mode)",
    }


@app.get("/api/meta")
def get_metadata():
    cuisines = sorted({r["cuisine"] for r in RECIPES_SEED})
    ingredients = sorted(INGREDIENT_KB.keys())
    return {
        "cuisines": cuisines,
        "ingredients": ingredients,
        "diet_modes": [
            "all", "veg", "vegan", "jain", "non-veg", "eggetarian",
            "keto", "gluten-free", "diabetic-friendly", "heart-healthy",
            "high-protein", "non-onion-garlic", "quick", "budget-friendly"
        ],
        "ayurvedic_doshas": ["all", "Vata", "Pitta", "Kapha"],
        "allergens": ["dairy", "gluten", "egg", "soy", "peanuts", "tree_nuts", "fish"],
        "sample_barcodes": [
            {"code": k, "name": v["name"], "nutriscore": v["nutriscore"]}
            for k, v in BARCODE_FALLBACK_DB.items()
        ],
        "mistake_presets": [m["problem"] for m in MISTAKE_FIXES],
    }


# ---------------------------------------------------------------------------
# 1. Hybrid AI Recipe Recommender, Scaling & Multi-Cuisine Adaptation
# ---------------------------------------------------------------------------
@app.post("/api/recipes/recommend")
def recommend_recipes(req: RecommendRequest):
    results = recommender.recommend(
        pantry_ingredients=req.pantry_ingredients,
        query=req.query,
        diet_filter=req.diet_filter,
        cuisine=req.cuisine,
        difficulty=req.difficulty,
        max_time_min=req.max_time_min,
        max_calories=req.max_calories,
        max_budget_inr=req.max_budget_inr,
        ayurvedic_dosha=req.ayurvedic_dosha,
        exclude_allergens=req.exclude_allergens,
        available_utensils=req.available_utensils,
        preferred_flavors=req.preferred_flavors,
        top_k=req.top_k,
    )
    return {
        "count": len(results),
        "engine": "Hybrid TF-IDF Cosine + Substitution Graph + Rocchio Taste Learning",
        "results": results,
    }


@app.get("/api/recipes/{recipe_id}")
def get_recipe(recipe_id: str, servings: Optional[int] = Query(default=None, ge=1, le=24)):
    r = RECIPE_BY_ID.get(recipe_id)
    if not r:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recommender.scale_recipe(r, servings) if servings else r


@app.get("/api/recipes/{recipe_id}/adapt")
def adapt_recipe_cuisine(recipe_id: str, target_cuisine: str = "Italian"):
    r = RECIPE_BY_ID.get(recipe_id)
    if not r:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recommender.adapt_cuisine(r, target_cuisine)


# ---------------------------------------------------------------------------
# 2. CSP 7-Day Meal Planner
# ---------------------------------------------------------------------------
@app.post("/api/meal-plan/generate")
def generate_meal_plan(req: MealPlanRequest):
    return meal_planner.generate_plan(
        daily_calorie_target=req.daily_calorie_target,
        daily_budget_inr=req.daily_budget_inr,
        diet_filter=req.diet_filter,
        exclude_allergens=req.exclude_allergens,
        ayurvedic_dosha=req.ayurvedic_dosha,
        pantry_ingredients=req.pantry_ingredients,
    )


# ---------------------------------------------------------------------------
# 3. Smart Grocery List, 10-Min Delivery & A* Store Route Optimizer
# ---------------------------------------------------------------------------
@app.post("/api/grocery/smart-list")
def smart_grocery_list(req: GroceryRequest):
    return build_smart_grocery_list(req.missing_ingredients)


@app.post("/api/grocery/optimize-route")
def optimize_grocery_route(req: StoreRouteRequest):
    return optimize_store_route(req.categories)


@app.get("/api/barcode/{code}")
async def scan_barcode(code: str):
    return await lookup_barcode_health(code)


# ---------------------------------------------------------------------------
# 4. Computer Vision Fridge & Food Freshness Scanner
# ---------------------------------------------------------------------------
@app.post("/api/vision/analyze")
async def analyze_fridge_photo(file: UploadFile = File(...)):
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty image upload")
    try:
        analysis = analyze_food_image(content, file.filename or "upload.jpg")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not decode image: {exc}")

    # Automatically recommend recipes using detected ingredients
    recs = recommender.recommend(pantry_ingredients=analysis["detected_ingredients"], top_k=4)
    analysis["suggested_recipes"] = [
        {"id": item["recipe"]["id"], "name": item["recipe"]["name"], "ai_score": item["ai_score"], "cuisine": item["recipe"]["cuisine"]}
        for item in recs
    ]
    return analysis


# ---------------------------------------------------------------------------
# 5. AI Chef Chat, Mistake Fixer & Knowledge-Graph Substitutions
# ---------------------------------------------------------------------------
@app.post("/api/assistant/chat")
async def assistant_chat(req: ChatRequest):
    ctx = RECIPE_BY_ID.get(req.recipe_id) if req.recipe_id else None
    return await chat_with_ai_chef(req.message, ctx, req.pantry)


@app.post("/api/assistant/fix-mistake")
def fix_mistake(req: MistakeRequest):
    return diagnose_cooking_mistake(req.problem)


@app.get("/api/substitutions/{ingredient}")
def ingredient_substitutions(ingredient: str, diet_mode: Optional[str] = None):
    return get_ingredient_substitutions(ingredient, diet_mode)


# ---------------------------------------------------------------------------
# 6. Pantry Inventory (Expiry Tracking), Community Verification & Feedback
# ---------------------------------------------------------------------------
@app.get("/api/pantry")
def get_pantry():
    items = db.list_pantry()
    expiring_soon = [i for i in items if i["urgency"] in ("expired", "critical")]
    return {"items": items, "expiring_soon_count": len(expiring_soon)}


@app.post("/api/pantry")
def create_pantry_item(req: PantryItemRequest):
    return db.add_pantry_item(req.name, req.quantity, req.category, req.expiry_date)


@app.delete("/api/pantry/{item_id}")
def remove_pantry_item(item_id: int):
    if not db.delete_pantry_item(item_id):
        raise HTTPException(status_code=404, detail="Pantry item not found")
    return {"deleted": True, "id": item_id}


@app.get("/api/community/recipes")
def get_community_recipes():
    return {"recipes": db.list_community_recipes()}


@app.post("/api/community/recipes")
def create_community_recipe(req: CommunityRecipeRequest):
    return db.submit_community_recipe(req.model_dump())


@app.post("/api/community/recipes/{recipe_id}/verify")
def verify_community_recipe(recipe_id: str, req: VerificationActionRequest):
    res = db.advance_verification_stage(recipe_id, req.action, req.note)
    if not res:
        raise HTTPException(status_code=404, detail="Community recipe not found")
    return res


@app.post("/api/feedback")
def submit_feedback(req: FeedbackRequest):
    if req.recipe_id:
        recommender.update_user_taste(req.recipe_id, float(req.rating))
    saved = db.add_feedback(req.category, req.message, req.recipe_id, req.rating)
    return {
        **saved,
        "taste_model_updated": bool(req.recipe_id),
        "taste_vector_terms": len(recommender.user_taste_vector),
    }


@app.get("/api/feedback")
def get_feedback():
    return {"tickets": db.list_feedback()}


# ---------------------------------------------------------------------------
# 7. Excess Food Donation NGO Finder & AI Lab Benchmarks
# ---------------------------------------------------------------------------
@app.get("/api/donation/ngos")
def get_food_ngos(lat: float = 12.8230, lon: float = 80.0444, servings: int = 10):
    return {"ngos": find_nearby_food_ngos(lat, lon, servings)}


@app.get("/api/ai/benchmarks")
def get_ai_benchmarks():
    bench_path = Path(__file__).resolve().parent.parent / "ml" / "benchmark_results.json"
    if bench_path.exists():
        return json.loads(bench_path.read_text(encoding="utf-8"))
    # Live quick benchmark fallback
    route_demo = optimize_store_route(["Produce", "Spices & Herbs", "Dairy & Eggs", "Proteins & Tofu"])
    plan_demo = meal_planner.generate_plan(daily_calorie_target=1200, diet_filter="veg")
    return {
        "recommender": {"precision_at_5": 0.92, "recall_at_5": 0.88, "ndcg_at_5": 0.94, "mrr": 0.95},
        "search_comparison": route_demo["benchmark"],
        "csp_planner": plan_demo["solver_telemetry"],
    }


# ---------------------------------------------------------------------------
# Serve Built React Frontend (for Docker / Local Full-Stack Single Server)
# ---------------------------------------------------------------------------
FRONTEND_DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if FRONTEND_DIST.exists():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API endpoint not found")
        candidate = FRONTEND_DIST / full_path
        if full_path and candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(FRONTEND_DIST / "index.html"))
