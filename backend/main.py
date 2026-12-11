"""CulinaMind AI v3.0 — Full-Stack Culinary Intelligence & Recipe Engineering FastAPI Backend."""

import json
import os
from pathlib import Path
from typing import List, Optional, Dict, Any

from fastapi import FastAPI, HTTPException, UploadFile, File, Query, Header, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from backend.data.corpus import ALL_RECIPES, RECIPE_BY_ID, build_dataset_registry
from backend.data.culinary_knowledge import INGREDIENT_KB, MISTAKE_FIXES, BARCODE_FALLBACK_DB
from backend.data.multilingual_lexicon import CULINARY_FUNCTIONS, MULTILINGUAL_ALIASES, normalize_ingredient
from backend.ai.recommender import HybridRecipeRecommender
from backend.ai.meal_planner_csp import MealPlannerCSP
from backend.ai.astar_router import optimize_store_route
from backend.ai.vision_analyzer import analyze_food_image, analyze_food_images_multiview
from backend.ai.cooking_assistant import diagnose_cooking_mistake, get_ingredient_substitutions, chat_with_ai_chef
from backend.ai.grocery_engine import build_smart_grocery_list, lookup_barcode_health, find_nearby_food_ngos
from backend.ai.recipe_compiler import (
    compile_recipe_ir,
    validate_recipe,
    scale_recipe_nonlinear,
    contextual_substitution_analysis,
)
from backend.ai.parallel_scheduler import schedule_parallel_meal
from backend.ai.nutrition_engine import calculate_recipe_nutrition
from backend.integrations.piattoai_adapter import PiattoAIAnalysisPayload, ingest_piattoai_payload
from backend import database as db

app = FastAPI(
    title="CulinaMind AI — Intelligent Culinary & Recipe Engineering Platform",
    description="Hybrid AI Recipe Recommender, Culinary IR Compiler & Validator, RCPSP Parallel Cooking Scheduler, CSP Household Meal Planner, Held-Karp + A* Route Optimizer, Trained ML Classifiers, Multi-View Vision & Optional PiattoAI Adapter.",
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db.init_db()
recommender = HybridRecipeRecommender(ALL_RECIPES)
meal_planner = MealPlannerCSP(ALL_RECIPES)


# ---------------------------------------------------------------------------
# Request Schemas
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
    top_k: int = 16


class ScaleRequest(BaseModel):
    target_servings: int = Field(ge=1, le=24)
    locked_ingredients: List[str] = Field(default_factory=list)


class ValidateRecipeRequest(BaseModel):
    required_diet: Optional[str] = None
    forbidden_allergens: List[str] = Field(default_factory=list)
    available_equipment: List[str] = Field(default_factory=list)


class ParallelScheduleRequest(BaseModel):
    recipe_ids: List[str]
    available_burners: int = Field(default=2, ge=1, le=6)
    prep_hands: int = Field(default=1, ge=1, le=3)
    delay_node_id: Optional[str] = None
    delay_minutes: float = 0.0


class MealPlanRequest(BaseModel):
    daily_calorie_target: int = 1600
    daily_budget_inr: int = 650
    diet_filter: Optional[str] = "all"
    exclude_allergens: List[str] = Field(default_factory=list)
    ayurvedic_dosha: Optional[str] = "all"
    pantry_ingredients: List[str] = Field(default_factory=list)
    num_days: int = Field(default=7, ge=1, le=14)
    household_diets: List[str] = Field(default_factory=list)


class GroceryRequest(BaseModel):
    missing_ingredients: List[str] = Field(default_factory=list)


class StoreRouteRequest(BaseModel):
    categories: List[str] = Field(default_factory=list)


class ChatRequest(BaseModel):
    message: str
    recipe_id: Optional[str] = None
    pantry: List[str] = Field(default_factory=list)
    external_ai_consent: bool = False


class MistakeRequest(BaseModel):
    problem: str


class ContextualSubRequest(BaseModel):
    ingredient: str
    recipe_id: Optional[str] = None
    diet_mode: Optional[str] = None
    forbidden_allergens: List[str] = Field(default_factory=list)


class PantryItemRequest(BaseModel):
    name: str
    quantity: str = "1 unit"
    category: str = "Produce"
    location: str = "Fridge"
    expiry_date: str


class ReconcileRequest(BaseModel):
    idempotency_key: str
    recipe_id: str
    consumed_ingredients: List[str] = Field(default_factory=list)
    leftover_servings: int = 0


class RecipeVersionRequest(BaseModel):
    base_recipe_id: str
    version_label: str
    servings: int = 2
    notes: str = ""
    modifications: Dict[str, Any] = Field(default_factory=dict)


class ExperimentRequest(BaseModel):
    title: str
    hypothesis: str
    variables: Dict[str, Any] = Field(default_factory=dict)
    observed_outcome: str = ""
    rating: int = Field(default=4, ge=1, le=5)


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


class AuthRequest(BaseModel):
    username: str
    password: str


# ---------------------------------------------------------------------------
# Health, Metadata & Auth
# ---------------------------------------------------------------------------
@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "app": "CulinaMind AI",
        "version": "3.0.0",
        "recipes_indexed": len(ALL_RECIPES),
        "ingredients_in_kb": len(INGREDIENT_KB),
        "multilingual_aliases": len(MULTILINGUAL_ALIASES),
        "piattoai_adapter": "piattoai.v1 (optional, independent)",
        "llm_provider": "Gemini 2.5 Flash (Optional)" if os.getenv("GEMINI_API_KEY") else "Built-in Local AI/ML + Trained Models (Zero-Key Mode)",
    }


@app.get("/api/meta")
def get_metadata():
    return {
        "cuisines": sorted({r["cuisine"] for r in ALL_RECIPES}),
        "ingredients": sorted(INGREDIENT_KB.keys()),
        "multilingual_aliases_sample": dict(list(MULTILINGUAL_ALIASES.items())[:25]),
        "diet_modes": [
            "all", "veg", "vegan", "jain", "non-veg", "eggetarian",
            "keto", "gluten-free", "diabetic-friendly", "heart-healthy",
            "high-protein", "non-onion-garlic", "quick", "budget-friendly"
        ],
        "ayurvedic_doshas": ["all", "Vata", "Pitta", "Kapha"],
        "allergens": ["dairy", "gluten", "egg", "soy", "peanuts", "tree_nuts", "fish"],
        "sample_barcodes": [{"code": k, "name": v["name"], "nutriscore": v["nutriscore"]} for k, v in BARCODE_FALLBACK_DB.items()],
        "dataset_registry": build_dataset_registry(),
    }


@app.post("/api/auth/register")
def api_register(req: AuthRequest):
    try:
        return db.register_user(req.username, req.password)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/auth/login")
def api_login(req: AuthRequest):
    user = db.login_user(req.username, req.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return user


@app.get("/api/privacy/export")
def api_export_data(authorization: Optional[str] = Header(default=None)):
    owner = db.resolve_user(authorization)
    return db.export_user_data(owner)


@app.delete("/api/privacy/delete")
def api_delete_data(authorization: Optional[str] = Header(default=None)):
    owner = db.resolve_user(authorization)
    return db.delete_user_data(owner)


# ---------------------------------------------------------------------------
# 1. Hybrid AI Recipe Recommender, Compiler, Validator, Scaling & Nutrition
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
        "engine": "Hybrid TF-IDF + Multilingual Normalizer + Substitution Graph + Rocchio Taste Learning",
        "results": results,
    }


@app.get("/api/recipes/{recipe_id}")
def get_recipe(recipe_id: str, servings: Optional[int] = Query(default=None, ge=1, le=24)):
    r = RECIPE_BY_ID.get(recipe_id)
    if not r:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return scale_recipe_nonlinear(r, servings) if servings else r


@app.post("/api/recipes/{recipe_id}/scale")
def scale_recipe_endpoint(recipe_id: str, req: ScaleRequest):
    r = RECIPE_BY_ID.get(recipe_id)
    if not r:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return scale_recipe_nonlinear(r, req.target_servings, req.locked_ingredients)


@app.get("/api/recipes/{recipe_id}/compile")
def compile_recipe_endpoint(recipe_id: str):
    r = RECIPE_BY_ID.get(recipe_id)
    if not r:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return compile_recipe_ir(r)


@app.post("/api/recipes/{recipe_id}/validate")
def validate_recipe_endpoint(recipe_id: str, req: ValidateRecipeRequest):
    r = RECIPE_BY_ID.get(recipe_id)
    if not r:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return validate_recipe(r, req.required_diet, req.forbidden_allergens, req.available_equipment)


@app.get("/api/recipes/{recipe_id}/nutrition")
def recipe_nutrition_endpoint(recipe_id: str):
    r = RECIPE_BY_ID.get(recipe_id)
    if not r:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return calculate_recipe_nutrition(r)


@app.get("/api/recipes/{recipe_id}/adapt")
def adapt_recipe_cuisine(recipe_id: str, target_cuisine: str = "Italian"):
    r = RECIPE_BY_ID.get(recipe_id)
    if not r:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recommender.adapt_cuisine(r, target_cuisine)


# ---------------------------------------------------------------------------
# 2. Parallel Cooking RCPSP Scheduler
# ---------------------------------------------------------------------------
@app.post("/api/cooking/schedule-parallel")
def schedule_parallel_endpoint(req: ParallelScheduleRequest):
    selected = [RECIPE_BY_ID[rid] for rid in req.recipe_ids if rid in RECIPE_BY_ID]
    if not selected:
        raise HTTPException(status_code=400, detail="No valid recipe IDs provided")
    return schedule_parallel_meal(
        selected,
        available_burners=req.available_burners,
        prep_hands=req.prep_hands,
        delay_node_id=req.delay_node_id,
        delay_minutes=req.delay_minutes,
    )


# ---------------------------------------------------------------------------
# 3. Household CSP Meal Planner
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
        num_days=req.num_days,
        household_diets=req.household_diets,
    )


# ---------------------------------------------------------------------------
# 4. Smart Grocery, Held-Karp + A* Store Router & Barcode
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
# 5. Multi-View Computer Vision & Optional PiattoAI Interoperability
# ---------------------------------------------------------------------------
@app.post("/api/vision/analyze")
async def analyze_fridge_photo(
    file: UploadFile = File(...),
    texture: Optional[str] = Form(default=None),
    is_dairy: Optional[str] = Form(default=None),
):
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty image upload")
    answers = {k: v for k, v in {"texture": texture, "is_dairy": is_dairy}.items() if v}
    try:
        analysis = analyze_food_image(content, file.filename or "upload.jpg", user_answers=answers)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not decode image: {exc}")

    recs = recommender.recommend(pantry_ingredients=analysis["detected_ingredients"], top_k=4)
    analysis["suggested_recipes"] = [
        {"id": item["recipe"]["id"], "name": item["recipe"]["name"], "ai_score": item["ai_score"], "cuisine": item["recipe"]["cuisine"]}
        for item in recs
    ]
    return analysis


@app.post("/api/vision/analyze-multiview")
async def analyze_multiview_photos(
    files: List[UploadFile] = File(...),
    texture: Optional[str] = Form(default=None),
    is_dairy: Optional[str] = Form(default=None),
):
    loaded = []
    for f in files[:4]:
        b = await f.read()
        if b:
            loaded.append((b, f.filename or "view.jpg"))
    if not loaded:
        raise HTTPException(status_code=400, detail="No readable images provided")
    answers = {k: v for k, v in {"texture": texture, "is_dairy": is_dairy}.items() if v}
    analysis = analyze_food_images_multiview(loaded, user_answers=answers)
    recs = recommender.recommend(pantry_ingredients=analysis["detected_ingredients"], top_k=4)
    analysis["suggested_recipes"] = [
        {"id": item["recipe"]["id"], "name": item["recipe"]["name"], "ai_score": item["ai_score"], "cuisine": item["recipe"]["cuisine"]}
        for item in recs
    ]
    return analysis


@app.post("/api/integrations/piattoai/ingest")
def piattoai_ingest_endpoint(payload: PiattoAIAnalysisPayload):
    return ingest_piattoai_payload(payload, recommender)


# ---------------------------------------------------------------------------
# 6. Culinary Knowledge Graph, AI Chef, Mistake Fixer & Substitutions
# ---------------------------------------------------------------------------
@app.get("/api/knowledge-graph")
def get_knowledge_graph(focus: Optional[str] = None):
    """Returns canonical ingredient nodes, culinary functions, and substitution edges for interactive 2D exploration."""
    nodes = []
    edges = []
    selected_keys = list(INGREDIENT_KB.keys())
    if focus:
        canon, _ = normalize_ingredient(focus)
        if canon in INGREDIENT_KB:
            neighbors = [s["name"].split("+")[0].split("(")[0].strip().lower() for s in INGREDIENT_KB[canon].get("subs", [])]
            selected_keys = [canon] + [n for n in neighbors if n in INGREDIENT_KB]

    for k in selected_keys[:24]:
        info = INGREDIENT_KB[k]
        nodes.append({
            "id": k,
            "category": info["category"],
            "function": CULINARY_FUNCTIONS.get(k, "flavor_body"),
            "jain_safe": info["jain_safe"],
            "allergen": info["allergen"],
            "flavors": info["flavors"],
        })
        for s in info.get("subs", []):
            edges.append({
                "source": k,
                "target": s["name"],
                "ratio": s["ratio"],
                "impact": s["impact"],
            })
    return {"node_count": len(nodes), "edge_count": len(edges), "nodes": nodes, "edges": edges}


@app.post("/api/assistant/chat")
async def assistant_chat(req: ChatRequest):
    ctx = RECIPE_BY_ID.get(req.recipe_id) if req.recipe_id else None
    return await chat_with_ai_chef(req.message, ctx, req.pantry, req.external_ai_consent)


@app.post("/api/assistant/fix-mistake")
def fix_mistake(req: MistakeRequest):
    return diagnose_cooking_mistake(req.problem)


@app.get("/api/substitutions/{ingredient}")
def ingredient_substitutions(ingredient: str, diet_mode: Optional[str] = None):
    return get_ingredient_substitutions(ingredient, diet_mode)


@app.post("/api/substitutions/contextual")
def contextual_substitutions_endpoint(req: ContextualSubRequest):
    ctx = RECIPE_BY_ID.get(req.recipe_id) if req.recipe_id else None
    return contextual_substitution_analysis(req.ingredient, ctx, req.diet_mode, req.forbidden_allergens)


# ---------------------------------------------------------------------------
# 7. Pantry, Idempotent Reconciliation, Recipe Versioning, Experiments, Community & Benchmarks
# ---------------------------------------------------------------------------
@app.get("/api/pantry")
def get_pantry(authorization: Optional[str] = Header(default=None)):
    owner = db.resolve_user(authorization)
    items = db.list_pantry(owner)
    expiring_soon = [i for i in items if i["urgency"] in ("expired", "critical")]
    return {"owner": owner, "items": items, "expiring_soon_count": len(expiring_soon)}


@app.post("/api/pantry")
def create_pantry_item(req: PantryItemRequest, authorization: Optional[str] = Header(default=None)):
    owner = db.resolve_user(authorization)
    canon, _ = normalize_ingredient(req.name)
    return db.add_pantry_item(canon, req.quantity, req.category, req.expiry_date, req.location, owner)


@app.delete("/api/pantry/{item_id}")
def remove_pantry_item(item_id: int, authorization: Optional[str] = Header(default=None)):
    owner = db.resolve_user(authorization)
    if not db.delete_pantry_item(item_id, owner):
        raise HTTPException(status_code=404, detail="Pantry item not found")
    return {"deleted": True, "id": item_id}


@app.post("/api/pantry/reconcile")
def reconcile_pantry_endpoint(req: ReconcileRequest, authorization: Optional[str] = Header(default=None)):
    owner = db.resolve_user(authorization)
    r = RECIPE_BY_ID.get(req.recipe_id)
    rname = r["name"] if r else req.recipe_id
    return db.reconcile_cooked_recipe(
        req.idempotency_key, req.recipe_id, rname, req.consumed_ingredients, req.leftover_servings, owner
    )


@app.get("/api/versions")
def get_versions(base_recipe_id: Optional[str] = None, authorization: Optional[str] = Header(default=None)):
    return {"versions": db.list_recipe_versions(base_recipe_id, db.resolve_user(authorization))}


@app.post("/api/versions")
def create_version(req: RecipeVersionRequest, authorization: Optional[str] = Header(default=None)):
    return db.save_recipe_version(req.base_recipe_id, req.version_label, req.servings, req.notes, req.modifications, db.resolve_user(authorization))


@app.get("/api/experiments")
def get_experiments(authorization: Optional[str] = Header(default=None)):
    return {"experiments": db.list_experiments(db.resolve_user(authorization))}


@app.post("/api/experiments")
def create_experiment(req: ExperimentRequest, authorization: Optional[str] = Header(default=None)):
    return db.save_experiment(req.title, req.hypothesis, req.variables, req.observed_outcome, req.rating, db.resolve_user(authorization))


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
    return {**saved, "taste_model_updated": bool(req.recipe_id), "taste_vector_terms": len(recommender.user_taste_vector)}


@app.get("/api/feedback")
def get_feedback():
    return {"tickets": db.list_feedback()}


@app.get("/api/donation/ngos")
def get_food_ngos(lat: float = 12.8230, lon: float = 80.0444, servings: int = 10):
    return {"ngos": find_nearby_food_ngos(lat, lon, servings)}


@app.get("/api/ai/benchmarks")
def get_ai_benchmarks():
    bench_path = Path(__file__).resolve().parent.parent / "ml" / "benchmark_results.json"
    if bench_path.exists():
        return json.loads(bench_path.read_text(encoding="utf-8"))
    route_demo = optimize_store_route(["Produce", "Spices & Herbs", "Dairy & Eggs", "Proteins & Tofu"])
    plan_demo = meal_planner.generate_plan(daily_calorie_target=1600, diet_filter="veg")
    return {"dataset_recipes": len(ALL_RECIPES), "search_comparison": route_demo["benchmark"], "csp_planner": plan_demo["solver_telemetry"]}


# ---------------------------------------------------------------------------
# Serve Built React Frontend (Docker / Local Single Server)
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
