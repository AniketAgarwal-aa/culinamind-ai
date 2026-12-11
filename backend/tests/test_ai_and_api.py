"""Automated Test Suite for CulinaMind AI Engines & FastAPI Endpoints."""

import io
from PIL import Image

from backend.data.recipes_seed import RECIPES_SEED
from backend.ai.recommender import HybridRecipeRecommender
from backend.ai.meal_planner_csp import MealPlannerCSP
from backend.ai.astar_router import optimize_store_route, astar_search, bfs_search
from backend.ai.vision_analyzer import analyze_food_image
from backend.ai.cooking_assistant import diagnose_cooking_mistake, get_ingredient_substitutions
from backend.ai.grocery_engine import build_smart_grocery_list, find_nearby_food_ngos


def test_recommender_pantry_and_substitution_rescue():
    rec = HybridRecipeRecommender(RECIPES_SEED)
    # Using tofu (substitute for paneer) + tomato + cashews + butter should still match Jain Paneer Makhani
    results = rec.recommend(
        pantry_ingredients=["tofu", "tomato", "cashews", "butter"],
        diet_filter="jain",
        top_k=5,
    )
    assert len(results) > 0
    top = results[0]
    assert top["ai_score"] > 30
    assert "xai_breakdown" in top
    # Verify strict Jain compliance
    for item in results:
        assert "jain" in item["recipe"]["dietary_tags"]


def test_rocchio_online_taste_learning():
    rec = HybridRecipeRecommender(RECIPES_SEED)
    assert len(rec.user_taste_vector) == 0
    rec.update_user_taste("rec-001", 5.0)
    assert len(rec.user_taste_vector) > 0
    # Disliking should shift weights downward
    prev = rec.user_taste_vector.get("paneer", 0.0)
    rec.update_user_taste("rec-001", 1.0)
    assert rec.user_taste_vector.get("paneer", 0.0) < prev


def test_recipe_scaling_and_cuisine_adaptation():
    rec = HybridRecipeRecommender(RECIPES_SEED)
    base = RECIPES_SEED[0]
    scaled = rec.scale_recipe(base, base["servings"] * 2)
    assert scaled["servings"] == base["servings"] * 2
    assert scaled["ingredients"][0]["qty"] == round(base["ingredients"][0]["qty"] * 2, 2)
    adapted = rec.adapt_cuisine(base, "Italian")
    assert adapted["target_cuisine"] == "Italian"
    assert "basil" in adapted["aromatic_swap"].lower()


def test_csp_7day_meal_planner():
    planner = MealPlannerCSP(RECIPES_SEED)
    plan = planner.generate_plan(
        daily_calorie_target=1150,
        daily_budget_inr=600,
        diet_filter="veg",
        pantry_ingredients=["tomato", "spinach", "paneer", "moong dal"],
    )
    assert len(plan["days"]) == 7
    assert plan["solver_telemetry"]["solve_time_ms"] < 500
    assert plan["solver_telemetry"]["unique_recipes_used"] >= 3
    for day in plan["days"]:
        assert set(day["meals"].keys()) == {"Breakfast", "Lunch", "Dinner"}


def test_astar_optimality_and_efficiency_vs_bfs():
    a_path, a_exp = astar_search((9, 0), (0, 9))
    b_path, b_exp = bfs_search((9, 0), (0, 9))
    assert len(a_path) == len(b_path)  # A* must be optimal
    assert a_exp <= b_exp  # A* must expand <= BFS nodes

    route = optimize_store_route(["Produce", "Spices & Herbs", "Dairy & Eggs", "Proteins & Tofu"])
    assert route["ordered_waypoints"][0] == "Entrance"
    assert route["ordered_waypoints"][-1] == "Checkout"
    assert route["benchmark"]["astar"]["path_steps"] == route["benchmark"]["bfs"]["path_steps"]
    assert route["benchmark"]["astar_vs_bfs_node_reduction_pct"] > 20.0


def test_vision_freshness_analyzer():
    # Create synthetic vibrant green produce image (should score fresh)
    green_img = Image.new("RGB", (64, 64), color=(40, 175, 65))
    buf = io.BytesIO()
    green_img.save(buf, format="PNG")
    res_fresh = analyze_food_image(buf.getvalue(), "fresh_spinach.png")
    assert res_fresh["freshness_score"] >= 80
    assert "spinach" in res_fresh["detected_ingredients"]

    # Create dark brown oxidized image (should score much lower)
    brown_img = Image.new("RGB", (64, 64), color=(70, 45, 22))
    buf2 = io.BytesIO()
    brown_img.save(buf2, format="PNG")
    res_spoiled = analyze_food_image(buf2.getvalue(), "brown_produce.png")
    assert res_spoiled["freshness_score"] < res_fresh["freshness_score"]


def test_mistake_fixer_and_substitutions():
    fix = diagnose_cooking_mistake("My curry is way too salty!")
    assert fix["matched"] is True
    assert len(fix["rescue_steps"]) >= 3

    sub = get_ingredient_substitutions("onion", diet_mode="jain")
    assert sub["found"] is True
    assert sub["jain_safe"] is False
    assert any("hing" in s["name"].lower() for s in sub["substitutes"])


def test_grocery_and_ngo_finder():
    g = build_smart_grocery_list(["tomato", "paneer", "basmati rice"])
    assert g["total_items"] == 3
    assert g["estimated_total_inr"] > 0
    assert "blinkit.com" in g["items"][0]["quick_delivery"]["blinkit"]

    ngos = find_nearby_food_ngos(12.8230, 80.0444, 10)
    assert len(ngos) >= 5
    assert ngos[0]["distance_km"] <= ngos[-1]["distance_km"]
