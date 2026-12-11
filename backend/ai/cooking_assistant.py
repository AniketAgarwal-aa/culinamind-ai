"""Culinary AI Expert System: Mistake Fixer, Substitutions, Ayurvedic Advisor & Optional LLM Bridge."""

import os
from typing import Dict, Any, List, Optional
import httpx

from backend.data.culinary_knowledge import INGREDIENT_KB, MISTAKE_FIXES


def diagnose_cooking_mistake(problem_text: str) -> Dict[str, Any]:
    """Match a cooking mishap to food-science-backed rescue rules."""
    q = problem_text.lower().strip()
    best_match = None
    best_hits = 0
    for rule in MISTAKE_FIXES:
        hits = sum(1 for kw in rule["keywords"] if kw in q)
        if hits > best_hits:
            best_hits = hits
            best_match = rule

    if best_match:
        return {
            "matched": True,
            "problem": best_match["problem"],
            "food_science": best_match["science"],
            "rescue_steps": best_match["fixes"],
        }

    return {
        "matched": False,
        "problem": "General Culinary Troubleshooting",
        "food_science": "Most flavor imbalances come down to the 5 taste axes: Salt, Acid, Fat, Sweet, and Heat.",
        "rescue_steps": [
            "Taste first: if flat, add a pinch of salt or a squeeze of lemon/lime.",
            "If overpowering (too salty/spicy/bitter), balance with creamy fat (yogurt/coconut milk) or mild starch.",
            "If texture is off (too dry or thick), loosen with warm water, broth, or starchy pasta water 2 tbsp at a time.",
        ],
    }


def get_ingredient_substitutions(ingredient_name: str, diet_mode: Optional[str] = None) -> Dict[str, Any]:
    """Query the Culinary Knowledge Graph for safe, flavor-matched substitutions."""
    key = ingredient_name.lower().strip()
    entry = INGREDIENT_KB.get(key)
    if not entry:
        # Partial match fallback
        for k, v in INGREDIENT_KB.items():
            if key in k or k in key:
                key = k
                entry = v
                break

    if not entry:
        return {
            "ingredient": ingredient_name,
            "found": False,
            "substitutes": [
                {"name": "seasonal local alternative", "ratio": "1:1", "impact": "Match texture and moisture level of original ingredient."}
            ],
            "jain_safe": True,
            "allergen": None,
        }

    subs = entry.get("subs", [])
    if diet_mode and diet_mode.lower() == "jain":
        subs = sorted(subs, key=lambda s: ("jain" in s["impact"].lower()), reverse=True)

    return {
        "ingredient": key,
        "found": True,
        "category": entry["category"],
        "jain_safe": entry["jain_safe"],
        "allergen": entry["allergen"],
        "flavors": entry["flavors"],
        "substitutes": subs,
    }


async def chat_with_ai_chef(
    message: str,
    context_recipe: Optional[Dict[str, Any]] = None,
    pantry: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Hybrid AI Chef Assistant:
      1. If GEMINI_API_KEY is configured, calls Gemini 2.0 Flash for generative culinary coaching.
      2. Always falls back seamlessly to the CulinaMind Expert System (zero downtime, zero 429 crashes).
    """
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if gemini_key:
        try:
            sys_ctx = "You are CulinaMind AI Chef, a concise, practical culinary assistant specializing in Indian, Jain, Ayurvedic, and global healthy cooking."
            if context_recipe:
                sys_ctx += f" Active recipe: {context_recipe.get('name')} ({context_recipe.get('cuisine')})."
            if pantry:
                sys_ctx += f" User pantry: {', '.join(pantry[:15])}."
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={gemini_key}"
            payload = {"contents": [{"parts": [{"text": f"{sys_ctx}\n\nUser: {message}"}]}]}
            async with httpx.AsyncClient(timeout=12.0) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    reply = data["candidates"][0]["content"]["parts"][0]["text"]
                    return {
                        "reply": reply,
                        "provider": "Gemini 2.0 Flash + CulinaMind Context",
                        "disclaimer": "AI culinary assistant is continuously learning—double-check allergens and cooking temperatures.",
                    }
        except Exception:
            pass

    # --- Expert System Local Reasoning ---
    low = message.lower()

    # 1. Cooking Mistake Recovery
    mistake = diagnose_cooking_mistake(low)
    if mistake["matched"]:
        steps = "\n".join(f"• {s}" for s in mistake["rescue_steps"])
        return {
            "reply": f"**{mistake['problem']} — Quick Fix**\n*Food Science:* {mistake['food_science']}\n\n{steps}",
            "provider": "CulinaMind Culinary Expert System",
            "disclaimer": "AI culinary assistant is in active learning stages—always taste-test and verify food safety.",
        }

    # 2. Substitution Query
    if any(w in low for w in ["substitute", "swap", "replace", "instead of", "alternative"]):
        for ing_name in INGREDIENT_KB:
            if ing_name in low:
                sub_info = get_ingredient_substitutions(ing_name)
                lines = "\n".join(
                    f"• **{s['name'].title()}** ({s['ratio']}) — {s['impact']}"
                    for s in sub_info["substitutes"]
                )
                return {
                    "reply": f"**Smart Substitutes for {ing_name.title()}:**\n{lines}",
                    "provider": "CulinaMind Knowledge Graph",
                    "disclaimer": "AI culinary assistant is in active learning stages—check allergens before swapping.",
                }

    # 3. Ayurvedic Dosha Guidance
    if any(w in low for w in ["ayurved", "vata", "pitta", "kapha", "dosha"]):
        return {
            "reply": (
                "**Ayurvedic Dosha Culinary Guide:**\n"
                "• **Vata (Air/Ether):** Favor warm, grounding, mildly spiced, oily dishes like *Moong Dal Khichdi* and *Golden Turmeric Moon Milk*.\n"
                "• **Pitta (Fire/Water):** Favor cooling, sweet/bitter/astringent foods like *Cucumber Kosambari*, *Zucchini Pesto*, and *Quinoa Avocado Salad*.\n"
                "• **Kapha (Earth/Water):** Favor light, warm, briskly spiced, low-oil dishes like *Besan Chilla*, *Chana Masala*, and *Moong Dal Spinach Soup*."
            ),
            "provider": "CulinaMind Ayurvedic Knowledge Base",
            "disclaimer": "Ayurvedic guidance is for general culinary wellness and not medical advice.",
        }

    # 4. Jain / Non-Onion-Garlic Query
    if "jain" in low or "no onion" in low or "without onion" in low:
        return {
            "reply": (
                "**Jain Culinary Adaptation Tips:**\n"
                "• Replace **onion & garlic** with a pinch of **asafoetida (hing)** + toasted cumin + finely minced cabbage or cashew-tomato base for rich savory body.\n"
                "• Replace **potatoes** with **boiled raw banana (plantain)** or paneer.\n"
                "• Filter by **Jain** in the Recipe Finder to see verified Jain recipes like *Jain Sattvic Paneer Makhani* and *Raw Banana Kofta Curry*."
            ),
            "provider": "CulinaMind Dietary Expert System",
            "disclaimer": "AI culinary assistant is in active learning stages.",
        }

    # 5. Active Recipe Context or General Helpful Guidance
    if context_recipe:
        return {
            "reply": (
                f"For **{context_recipe['name']}** ({context_recipe['cuisine']}, {context_recipe['difficulty']}):\n"
                f"• **Total Time:** {context_recipe['prep_time_min'] + context_recipe['cook_time_min']} mins | **Calories:** {context_recipe['calories']} kcal | **Protein:** {context_recipe['protein_g']}g\n"
                f"• **Plating Tip:** {context_recipe.get('plating_guide', 'Serve warm with fresh herbs.')}\n"
                f"• Ask me about any **cooking mistake** (e.g., 'too salty', 'burnt bottom', 'watery gravy') or **ingredient swap** (e.g., 'substitute paneer')!"
            ),
            "provider": "CulinaMind Context Engine",
            "disclaimer": "AI culinary assistant is in active learning stages.",
        }

    return {
        "reply": (
            "I'm **CulinaMind AI Chef**! Ask me anything like:\n"
            "• *'My curry is too salty, how do I fix it?'*\n"
            "• *'What can I substitute for paneer or eggs?'*\n"
            "• *'Which meals balance Pitta dosha?'*\n"
            "• *'How do I adapt a recipe to be Jain-friendly?'*"
        ),
        "provider": "CulinaMind Culinary Expert System",
        "disclaimer": "AI culinary assistant is in active learning stages.",
    }
