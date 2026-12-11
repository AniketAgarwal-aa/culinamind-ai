"""Smart Grocery Cost Optimizer, 10-Min Delivery Links, OpenFoodFacts Barcode Scanner & NGO Finder."""

import math
from typing import Dict, Any, List
from urllib.parse import quote_plus
import httpx

from backend.data.culinary_knowledge import (
    INGREDIENT_KB,
    BARCODE_FALLBACK_DB,
    FOOD_DONATION_NGOS,
)


def build_smart_grocery_list(missing_ingredients: List[str]) -> Dict[str, Any]:
    """Estimate budget in INR/USD, group by store aisle, and generate 10-minute delivery links."""
    items: List[Dict[str, Any]] = []
    total_inr = 0
    categories = set()

    for raw in missing_ingredients:
        key = raw.lower().strip()
        if not key:
            continue
        kb = INGREDIENT_KB.get(key, {})
        price = kb.get("price_inr", 55)
        cat = kb.get("category", "Grains & Lentils")
        total_inr += price
        categories.add(cat)
        q = quote_plus(raw)
        items.append({
            "name": raw.title(),
            "category": cat,
            "est_price_inr": price,
            "est_price_usd": round(price / 84.0, 2),
            "quick_delivery": {
                "blinkit": f"https://blinkit.com/s/?q={q}",
                "zepto": f"https://www.zeptonow.com/search?query={q}",
                "instamart": f"https://www.swiggy.com/instamart/search?custom_back=true&query={q}",
            },
        })

    return {
        "items": items,
        "total_items": len(items),
        "estimated_total_inr": total_inr,
        "estimated_total_usd": round(total_inr / 84.0, 2),
        "store_categories": sorted(categories),
    }


async def lookup_barcode_health(barcode: str) -> Dict[str, Any]:
    """
    Fetch live Nutri-Score (A-E) & macro nutrition from OpenFoodFacts API with graceful
    fallback to the curated local Indian/global pantry barcode database.
    """
    code = barcode.strip()
    if code in BARCODE_FALLBACK_DB:
        return {"barcode": code, "source": "CulinaMind Curated Nutrition DB", **BARCODE_FALLBACK_DB[code]}

    try:
        url = f"https://world.openfoodfacts.org/api/v2/product/{code}.json"
        async with httpx.AsyncClient(timeout=6.0) as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("status") == 1 and data.get("product"):
                    p = data["product"]
                    nutr = p.get("nutriments", {})
                    grade = (p.get("nutriscore_grade") or "C").upper()
                    verdict_map = {
                        "A": "Good / Everyday Choice",
                        "B": "Good / Balanced Choice",
                        "C": "Moderate / Occasional",
                        "D": "Moderate-Low / Watch Portions",
                        "E": "Bad / Limit Intake",
                    }
                    return {
                        "barcode": code,
                        "source": "OpenFoodFacts Live API",
                        "name": p.get("product_name") or "Packaged Food Item",
                        "brand": p.get("brands") or "Unknown Brand",
                        "nutriscore": grade if grade in verdict_map else "C",
                        "health_verdict": verdict_map.get(grade, "Moderate / Occasional"),
                        "calories_100g": round(float(nutr.get("energy-kcal_100g", 0) or 0), 1),
                        "protein_100g": round(float(nutr.get("proteins_100g", 0) or 0), 1),
                        "carbs_100g": round(float(nutr.get("carbohydrates_100g", 0) or 0), 1),
                        "fat_100g": round(float(nutr.get("fat_100g", 0) or 0), 1),
                        "sugar_100g": round(float(nutr.get("sugars_100g", 0) or 0), 1),
                        "sodium_mg_100g": round(float(nutr.get("sodium_100g", 0) or 0) * 1000, 1),
                        "nova_group": p.get("nova_group") or 3,
                        "tip": "Pair packaged items with fresh vegetables or lean protein to balance glycemic response.",
                    }
    except Exception:
        pass

    return {
        "barcode": code,
        "source": "Fallback Advisory",
        "name": f"Barcode #{code} (Not Found in Public Registry)",
        "brand": "Unknown",
        "nutriscore": "C",
        "health_verdict": "Unverified — Check Nutrition Label",
        "calories_100g": 0,
        "protein_100g": 0,
        "carbs_100g": 0,
        "fat_100g": 0,
        "sugar_100g": 0,
        "sodium_mg_100g": 0,
        "nova_group": 0,
        "tip": "Try one of the sample barcodes (e.g., 8901491101837 for Quaker Oats or 8901058851441 for Maggi) or check OpenFoodFacts.",
    }


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 1)


def find_nearby_food_ngos(lat: float = 12.8230, lon: float = 80.0444, servings: int = 10) -> List[Dict[str, Any]]:
    """Rank excess food donation NGOs by Haversine distance from the user."""
    ranked = []
    for ngo in FOOD_DONATION_NGOS:
        dist = _haversine_km(lat, lon, ngo["lat"], ngo["lon"])
        ranked.append({
            **ngo,
            "distance_km": dist,
            "eligible_for_servings": servings >= ngo["min_servings"],
        })
    ranked.sort(key=lambda x: x["distance_km"])
    return ranked
