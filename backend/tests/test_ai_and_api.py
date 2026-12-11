"""Comprehensive Automated Test Suite for CulinaMind AI v3.0 Engines, ML Checkpoints, Security & FastAPI Endpoints."""

import io
import uuid
from pathlib import Path
from PIL import Image
from fastapi.testclient import TestClient

from backend.main import app, recommender
from backend.data.corpus import ALL_RECIPES
from backend.data.multilingual_lexicon import normalize_ingredient
from backend.ai.recommender import HybridRecipeRecommender
from backend.ai.recipe_compiler import (
    compile_recipe_ir,
    validate_recipe,
    scale_recipe_nonlinear,
    contextual_substitution_analysis,
)
from backend.ai.parallel_scheduler import schedule_parallel_meal
from backend.ai.nutrition_engine import calculate_recipe_nutrition
from backend.ai.meal_planner_csp import MealPlannerCSP
from backend.ai.astar_router import optimize_store_route, astar_search, bfs_search, dijkstra_search
from backend.ai.vision_analyzer import analyze_food_image, analyze_food_images_multiview
from backend.ai.cooking_assistant import diagnose_cooking_mistake, get_ingredient_substitutions
from backend.ai.grocery_engine import build_smart_grocery_list, find_nearby_food_ngos
from backend.integrations.piattoai_adapter import PiattoAIAnalysisPayload, ingest_piattoai_payload

client = TestClient(app)


# ---------------------------------------------------------------------------
# 1. Corpus & Multilingual Hinglish/Regional Normalization
# ---------------------------------------------------------------------------
def test_corpus_size_and_multilingual_normalization():
    assert len(ALL_RECIPES) == 40
    assert normalize_ingredient("pyaaz")[0] == "onion"
    assert normalize_ingredient("kanda")[0] == "onion"
    assert normalize_ingredient("batata")[0] == "potato"
    assert normalize_ingredient("palak")[0] == "spinach"
    assert normalize_ingredient("dahi")[0] == "yogurt"
    assert normalize_ingredient("haldi")[0] == "turmeric"
    assert normalize_ingredient("tamatar")[0] == "tomato"
    assert normalize_ingredient("lehsun")[0] == "garlic"


# ---------------------------------------------------------------------------
# 2. Hybrid Recommender + Hinglish Query + Substitution Rescue + Rocchio
# ---------------------------------------------------------------------------
def test_recommender_pantry_hinglish_and_substitution_rescue():
    rec = HybridRecipeRecommender(ALL_RECIPES)
    results = rec.recommend(
        pantry_ingredients=["tofu", "tamatar", "kaju", "butter"],
        diet_filter="jain",
        top_k=5,
    )
    assert len(results) > 0
    assert results[0]["ai_score"] > 30
    for item in results:
        assert "jain" in item["recipe"]["dietary_tags"]

    # Marathi/Hinglish Kanda Poha match
    poha_res = rec.recommend(pantry_ingredients=["poha", "kanda", "batata", "peanuts"], diet_filter="vegan", top_k=5)
    assert any(r["recipe"]["id"] == "rec-029" for r in poha_res)


def test_rocchio_online_taste_learning():
    rec = HybridRecipeRecommender(ALL_RECIPES)
    assert len(rec.user_taste_vector) == 0
    rec.update_user_taste("rec-001", 5.0)
    prev = rec.user_taste_vector.get("paneer", 0.0)
    assert prev > 0
    rec.update_user_taste("rec-001", 1.0)
    assert rec.user_taste_vector.get("paneer", 0.0) < prev


# ---------------------------------------------------------------------------
# 3. Culinary IR Compiler, Deterministic Validator & Non-Linear Scaling
# ---------------------------------------------------------------------------
def test_culinary_ir_compiler_and_validator():
    ir = compile_recipe_ir(ALL_RECIPES[0])
    assert ir["recipe_id"] == ALL_RECIPES[0]["id"]
    assert len(ir["dag_nodes"]) == len(ALL_RECIPES[0]["steps"])
    assert ir["summary"]["total_duration_min"] > 0

    # Valid Jain recipe passes Jain validation
    val_ok = validate_recipe(ALL_RECIPES[0], required_diet="jain")
    assert val_ok["valid"] is True

    # Non-Jain recipe (contains garlic/onion) must FAIL Jain validation deterministically!
    palak_paneer = next(r for r in ALL_RECIPES if r["id"] == "rec-003")
    val_fail = validate_recipe(palak_paneer, required_diet="jain")
    assert val_fail["valid"] is False
    assert len(val_fail["errors"]) >= 1

    # Allergen exclusion must deterministically flag dairy
    val_dairy = validate_recipe(ALL_RECIPES[0], forbidden_allergens=["dairy"])
    assert val_dairy["valid"] is False


def test_nonlinear_scaling_and_locked_ingredients():
    base = ALL_RECIPES[0]  # servings = 4
    sr = scale_recipe_nonlinear(base, target_servings=8, locked_ingredients=["paneer"])
    assert sr["servings"] == 8
    orig_paneer = next(i["qty"] for i in base["ingredients"] if i["name"] == "paneer")
    new_paneer = next(i["qty"] for i in sr["ingredients"] if i["name"] == "paneer")
    assert new_paneer == orig_paneer  # Locked!

    # Spice scaling should be strictly sublinear (< linear factor)
    factor = 8 / base["servings"]
    orig_spice = next((i["qty"] for i in base["ingredients"] if "masala" in i["name"] or "cumin" in i["name"]), None)
    if orig_spice:
        new_spice = next(i["qty"] for i in sr["ingredients"] if "masala" in i["name"] or "cumin" in i["name"])
        assert new_spice < orig_spice * factor


def test_contextual_substitution_analysis():
    res = contextual_substitution_analysis("paneer", diet_mode="vegan")
    assert res["canonical_ingredient"] == "paneer"
    assert any("tofu" in s["substitute"].lower() for s in res["safe_substitutes"])


# ---------------------------------------------------------------------------
# 4. Parallel RCPSP Multi-Recipe Cooking Scheduler + Delay Rescheduling
# ---------------------------------------------------------------------------
def test_parallel_rcpsp_scheduler_and_delay():
    plan = schedule_parallel_meal([ALL_RECIPES[0], ALL_RECIPES[1], ALL_RECIPES[28]], available_burners=2, prep_hands=1)
    assert plan["metrics"]["resource_conflicts"] == 0
    assert plan["metrics"]["optimized_makespan_min"] < plan["metrics"]["naive_sequential_min"]
    assert plan["metrics"]["efficiency_gain_pct"] > 20.0

    base_2 = schedule_parallel_meal([ALL_RECIPES[0], ALL_RECIPES[1]], available_burners=2, prep_hands=1)
    delayed = schedule_parallel_meal(
        [ALL_RECIPES[0], ALL_RECIPES[1]],
        available_burners=2,
        prep_hands=1,
        delay_node_id=f"{ALL_RECIPES[0]['id']}_s1",
        delay_minutes=5.0,
    )
    assert delayed["metrics"]["optimized_makespan_min"] >= base_2["metrics"]["optimized_makespan_min"]


# ---------------------------------------------------------------------------
# 5. Deterministic IFCT/USDA Nutrition Engine
# ---------------------------------------------------------------------------
def test_deterministic_nutrition_engine():
    nut = calculate_recipe_nutrition(ALL_RECIPES[0])
    assert nut["per_serving"]["kcal"] > 0
    assert nut["ingredient_coverage_pct"] > 50.0
    assert nut["uncertainty_band_pct"] > 0
    assert len(nut["provenance_sources"]) >= 1


# ---------------------------------------------------------------------------
# 6. Household CSP Meal Planner & Hard-Constraint Infeasibility
# ---------------------------------------------------------------------------
def test_csp_household_planner_and_infeasibility():
    planner = MealPlannerCSP(ALL_RECIPES)
    plan = planner.generate_plan(
        daily_calorie_target=1600,
        daily_budget_inr=700,
        num_days=5,
        diet_filter="veg",
        pantry_ingredients=["tomato", "spinach", "paneer"],
    )
    assert plan["feasible"] is True
    assert len(plan["days"]) == 5
    assert plan["solver_telemetry"]["hard_constraints_satisfied"] is True

    # Impossible hard constraint combination must return feasible=False with explanation
    infeasible = planner.generate_plan(
        daily_calorie_target=1600,
        daily_budget_inr=500,
        diet_filter="non-veg",
        household_diets=["jain"],
    )
    assert infeasible["feasible"] is False
    assert "infeasibility_explanation" in infeasible and len(infeasible["infeasibility_explanation"]) > 10


# ---------------------------------------------------------------------------
# 7. Held-Karp Exact TSP + A* / Dijkstra / BFS / Greedy Search
# ---------------------------------------------------------------------------
def test_astar_dijkstra_bfs_optimality_and_held_karp_tsp():
    a_path, a_exp = astar_search((9, 0), (0, 9))
    d_path, d_exp = dijkstra_search((9, 0), (0, 9))
    b_path, b_exp = bfs_search((9, 0), (0, 9))
    assert len(a_path) == len(d_path) == len(b_path)
    assert a_exp <= b_exp
    assert a_exp <= d_exp

    route = optimize_store_route(["Produce", "Spices & Herbs", "Dairy & Eggs", "Proteins & Tofu"])
    assert "Held-Karp" in route["tsp_solver"]
    assert route["ordered_waypoints"][0] == "Entrance"
    assert route["ordered_waypoints"][-1] == "Checkout"
    assert route["benchmark"]["astar"]["path_steps"] == route["benchmark"]["dijkstra"]["path_steps"]
    assert route["benchmark"]["astar_vs_bfs_node_reduction_pct"] > 20.0


# ---------------------------------------------------------------------------
# 8. Multi-View Vision + Complex Gravy Clarifying QA + Scientific Honesty
# ---------------------------------------------------------------------------
def test_multiview_vision_and_scientific_limitation():
    green_img = Image.new("RGB", (64, 64), color=(40, 175, 65))
    buf1 = io.BytesIO()
    green_img.save(buf1, format="PNG")
    res_single = analyze_food_image(buf1.getvalue(), "fresh_spinach.png")
    assert res_single["freshness_score"] >= 80
    assert "microbiological" in res_single["disclaimer"].lower()

    # Multi-view with clarifying QA
    orange_img = Image.new("RGB", (64, 64), color=(210, 115, 45))
    buf2 = io.BytesIO()
    orange_img.save(buf2, format="PNG")
    res_mv = analyze_food_images_multiview(
        [(buf1.getvalue(), "top.png"), (buf2.getvalue(), "side.png")],
        user_answers={"texture": "gravy", "is_dairy": "yes"},
    )
    assert res_mv["views_analyzed"] == 2
    assert len(res_mv["dish_hypotheses"]["candidates"]) >= 1
    assert "microbiological" in res_mv["disclaimer"].lower()


# ---------------------------------------------------------------------------
# 9. Trained ML Checkpoints & Mistake Fixer
# ---------------------------------------------------------------------------
def test_trained_ml_checkpoints_exist_and_predict():
    root = Path(__file__).resolve().parent.parent.parent
    for fname in ("mistake_classifier.joblib", "function_classifier.joblib", "duration_regressor.joblib"):
        assert (root / "ml" / "artifacts" / fname).exists()

    fix_en = diagnose_cooking_mistake("My curry is way too salty!")
    assert fix_en["matched"] is True
    assert len(fix_en["rescue_steps"]) >= 3

    fix_hi = diagnose_cooking_mistake("dal jal gayi neeche se burnt taste")
    assert fix_hi["matched"] is True

    sub = get_ingredient_substitutions("onion", diet_mode="jain")
    assert sub["found"] is True
    assert sub["jain_safe"] is False


# ---------------------------------------------------------------------------
# 10. Optional PiattoAI Interoperability Contract (piattoai.v1)
# ---------------------------------------------------------------------------
def test_piattoai_optional_contract_adapter():
    payload = PiattoAIAnalysisPayload(
        schema_version="piattoai.v1",
        dish_candidates=[{"dish_name": "Palak Paneer", "cuisine": "Indian", "confidence": 0.91}],
        recognized_ingredients=[
            {"name": "palak", "estimated_grams_min": 180, "estimated_grams_max": 220, "confidence": 0.92},
            {"name": "paneer", "estimated_grams_min": 160, "estimated_grams_max": 200, "confidence": 0.89},
        ],
        declared_allergens=["dairy"],
    )
    res = ingest_piattoai_payload(payload, recommender)
    assert res["adapter_version"] == "piattoai.v1"
    canon_ids = [i["canonical_id"] for i in res["normalized_ingredients"]]
    assert "spinach" in canon_ids and "paneer" in canon_ids
    assert len(res["executable_recipe_matches"]) >= 1


# ---------------------------------------------------------------------------
# 11. Grocery & NGO Finder
# ---------------------------------------------------------------------------
def test_grocery_and_ngo_finder():
    g = build_smart_grocery_list(["tomato", "paneer", "basmati rice"])
    assert g["total_items"] == 3
    assert "blinkit.com" in g["items"][0]["quick_delivery"]["blinkit"]
    ngos = find_nearby_food_ngos(12.8230, 80.0444, 10)
    assert len(ngos) >= 5
    assert ngos[0]["distance_km"] <= ngos[-1]["distance_km"]


# ---------------------------------------------------------------------------
# 12. FastAPI End-to-End API, PBKDF2 Auth, Isolation, Idempotency & Privacy
# ---------------------------------------------------------------------------
def test_fastapi_health_and_v3_engineering_endpoints():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["version"] == "3.0.0"

    assert client.get("/api/recipes/rec-001/compile").status_code == 200
    assert client.get("/api/recipes/rec-001/nutrition").status_code == 200
    assert client.get("/api/knowledge-graph").status_code == 200

    scale_r = client.post("/api/recipes/rec-001/scale", json={"target_servings": 6, "locked_ingredients": ["paneer"]})
    assert scale_r.status_code == 200
    assert scale_r.json()["servings"] == 6

    rcpsp_r = client.post("/api/cooking/schedule-parallel", json={"recipe_ids": ["rec-001", "rec-002"], "available_burners": 2})
    assert rcpsp_r.status_code == 200
    assert rcpsp_r.json()["metrics"]["resource_conflicts"] == 0


def test_auth_household_isolation_idempotent_reconcile_and_privacy():
    suffix = uuid.uuid4().hex[:8]
    u1_name, u2_name = f"chef_a_{suffix}", f"chef_b_{suffix}"
    u1 = client.post("/api/auth/register", json={"username": u1_name, "password": "securepassword1"}).json()
    u2 = client.post("/api/auth/register", json={"username": u2_name, "password": "securepassword2"}).json()
    h1 = {"Authorization": f"Bearer {u1['token']}"}
    h2 = {"Authorization": f"Bearer {u2['token']}"}

    # Add item to User 1's pantry and verify strict isolation from User 2
    add_r = client.post(
        "/api/pantry",
        headers=h1,
        json={"name": "saffron_isolated_item", "quantity": "5 g", "category": "Spices", "location": "Spice Cabinet", "expiry_date": "2027-01-01"},
    )
    assert add_r.status_code == 200

    p1 = [i["name"] for i in client.get("/api/pantry", headers=h1).json()["items"]]
    p2 = [i["name"] for i in client.get("/api/pantry", headers=h2).json()["items"]]
    assert "saffron_isolated_item" in p1
    assert "saffron_isolated_item" not in p2

    # Idempotent pantry reconciliation
    idem_key = f"idem-{suffix}"
    rec_payload = {"recipe_id": "rec-001", "servings_cooked": 2, "leftover_servings": 1, "idempotency_key": idem_key}
    r1 = client.post("/api/pantry/reconcile", headers=h1, json=rec_payload).json()
    r2 = client.post("/api/pantry/reconcile", headers=h1, json=rec_payload).json()
    assert r1["idempotent_replay"] is False
    assert r2["idempotent_replay"] is True

    # GDPR-style export & delete
    exp = client.get("/api/privacy/export", headers=h1)
    assert exp.status_code == 200
    assert "pantry_items" in exp.json()

    del_r = client.delete("/api/privacy/delete", headers=h1)
    assert del_r.status_code == 200
    # After deletion, logging back in as u1 must fail (401)
    assert client.post("/api/auth/login", json={"username": u1_name, "password": "securepassword1"}).status_code == 401


def test_adversarial_and_malformed_inputs():
    assert client.get("/api/recipes/does-not-exist-999").status_code == 404
    assert client.post("/api/recipes/rec-001/scale", json={"target_servings": -5}).status_code in (400, 422)
    assert client.post("/api/auth/login", json={"username": "nonexistent_user", "password": "wrong"}).status_code == 401
