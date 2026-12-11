"""Culinary AI Expert System: Trained Mistake Classifier, Substitutions, Ayurvedic Advisor & Optional Gemini Bridge."""

import os
from pathlib import Path
from typing import Dict, Any, List, Optional
import httpx

from backend.data.culinary_knowledge import INGREDIENT_KB, MISTAKE_FIXES
from backend.data.multilingual_lexicon import normalize_ingredient

_MISTAKE_BY_ID = {m["id"]: m for m in MISTAKE_FIXES}
_LOADED_MISTAKE_CLF = None
_CLF_CHECKED = False


def _get_mistake_classifier():
    global _LOADED_MISTAKE_CLF, _CLF_CHECKED
    if _CLF_CHECKED:
        return _LOADED_MISTAKE_CLF
    _CLF_CHECKED = True
    ckpt = Path(__file__).resolve().parent.parent.parent / "ml" / "artifacts" / "mistake_classifier.joblib"
    if ckpt.exists():
        try:
            import joblib
            _LOADED_MISTAKE_CLF = joblib.load(ckpt)
        except Exception:
            _LOADED_MISTAKE_CLF = None
    return _LOADED_MISTAKE_CLF


def diagnose_cooking_mistake(problem_text: str) -> Dict[str, Any]:
    """
    Hybrid cooking mistake recovery:
      1. Uses trained Calibrated LogisticRegression (`mistake_classifier.joblib`) when available
         with calibrated confidence threshold (>= 0.28).
      2. Falls back seamlessly to deterministic keyword matching over MISTAKE_FIXES.
    """
    q = problem_text.lower().strip()
    clf = _get_mistake_classifier()
    if clf is not None and len(q) >= 4:
        try:
            probs = clf.predict_proba([q])[0]
            best_idx = int(probs.argmax())
            conf = round(float(probs[best_idx]), 3)
            pred_id = str(clf.classes_[best_idx])
            if conf >= 0.28 and pred_id in _MISTAKE_BY_ID:
                rule = _MISTAKE_BY_ID[pred_id]
                return {
                    "matched": True,
                    "predicted_class": pred_id,
                    "confidence": conf,
                    "engine": "Trained Calibrated Mistake Classifier (scikit-learn)",
                    "problem": rule["problem"],
                    "food_science": rule["science"],
                    "rescue_steps": rule["fixes"],
                }
        except Exception:
            pass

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
            "predicted_class": best_match["id"],
            "confidence": 0.75,
            "engine": "Deterministic Culinary Rule Engine",
            "problem": best_match["problem"],
            "food_science": best_match["science"],
            "rescue_steps": best_match["fixes"],
        }

    return {
        "matched": False,
        "predicted_class": "general",
        "confidence": 0.0,
        "engine": "Deterministic Culinary Rule Engine",
        "problem": "General Culinary Troubleshooting",
        "food_science": "Most flavor imbalances come down to the 5 taste axes: Salt, Acid, Fat, Sweet, and Heat.",
        "rescue_steps": [
            "Taste first: if flat, add a pinch of salt or a squeeze of lemon/lime.",
            "If overpowering (too salty/spicy/bitter), balance with creamy fat (yogurt/coconut milk) or mild starch.",
            "If texture is off (too dry or thick), loosen with warm water, broth, or starchy pasta water 2 tbsp at a time.",
        ],
    }


def get_ingredient_substitutions(ingredient_name: str, diet_mode: Optional[str] = None) -> Dict[str, Any]:
    """Query the Culinary Knowledge Graph (with multilingual normalization) for safe substitutions."""
    key, norm_note = normalize_ingredient(ingredient_name)
    entry = INGREDIENT_KB.get(key)
    if not entry:
        for k, v in INGREDIENT_KB.items():
            if key in k or k in key:
                key, entry = k, v
                break

    if not entry:
        return {
            "ingredient": ingredient_name,
            "normalization": norm_note,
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
        "normalization": norm_note,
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
    external_ai_consent: bool = False,
) -> Dict[str, Any]:
    """
    Hybrid AI Chef Assistant:
      1. If GEMINI_API_KEY is configured AND user consents to external AI processing, calls Gemini 2.5 Flash.
      2. Always operates reliably via CulinaMind's trained local models & Culinary Expert System with zero downtime.
    """
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if gemini_key and external_ai_consent:
        try:
            sys_ctx = "You are CulinaMind AI Chef, a concise, practical culinary engineering assistant specializing in Indian regional, Jain, Ayurvedic, and global cooking."
            if context_recipe:
                sys_ctx += f" Active recipe: {context_recipe.get('name')} ({context_recipe.get('cuisine')})."
            if pantry:
                sys_ctx += f" User pantry: {', '.join(pantry[:15])}."
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}"
            payload = {"contents": [{"parts": [{"text": f"{sys_ctx}\n\nUser: {message}"}]}]}
            async with httpx.AsyncClient(timeout=12.0) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    reply = data["candidates"][0]["content"]["parts"][0]["text"]
                    return {
                        "reply": reply,
                        "provider": "Gemini 2.5 Flash (Optional Provider)",
                        "disclaimer": "Always verify allergens, dietary restrictions, and safe cooking temperatures.",
                    }
        except Exception:
            pass

    low = message.lower()

    # 1. Substitution Query
    if any(w in low for w in ["substitute", "swap", "replace", "instead of", "alternative"]):
        for word in low.replace("?", "").split():
            canon, _ = normalize_ingredient(word)
            if canon in INGREDIENT_KB:
                sub_info = get_ingredient_substitutions(canon)
                lines = "\n".join(
                    f"• **{s['name'].title()}** ({s['ratio']}) — {s['impact']}"
                    for s in sub_info["substitutes"]
                )
                return {
                    "reply": f"**Smart Substitutes for {canon.title()}:**\n{lines}",
                    "provider": "CulinaMind Knowledge Graph",
                    "disclaimer": "Check allergens and preparation-state notes before swapping.",
                }

    # 2. Cooking Mistake Recovery (Trained ML + Rule Fallback)
    if any(w in low for w in ["salty", "salt", "namak", "spicy", "mirchi", "burnt", "jal", "curdled", "phat", "watery", "runny", "undercooked", "kacha", "mushy", "rubbery", "soggy", "bitter", "fix", "mistake", "ruined"]):
        mistake = diagnose_cooking_mistake(low)
        if mistake["matched"]:
            steps = "\n".join(f"• {s}" for s in mistake["rescue_steps"])
            return {
                "reply": f"**{mistake['problem']} — Rescue Guide** (Confidence: {int(mistake['confidence'] * 100)}%)\n*Food Science:* {mistake['food_science']}\n\n{steps}",
                "provider": mistake["engine"],
                "disclaimer": "Taste-test incrementally and verify food safety.",
            }

    # 3. Ayurvedic Dosha Guidance
    if any(w in low for w in ["ayurved", "vata", "pitta", "kapha", "dosha"]):
        return {
            "reply": (
                "**Ayurvedic Dosha Culinary Guide:**\n"
                "• **Vata:** Warm, grounding, mildly spiced dishes (*Moong Dal Khichdi*, *Kerala Stew*, *Kashmiri Chaman*).\n"
                "• **Pitta:** Cooling, fresh, non-pungent dishes (*Cucumber Kosambari*, *Zucchini Pesto*, *Quinoa Avocado Salad*).\n"
                "• **Kapha:** Light, briskly spiced, low-oil dishes (*Besan Chilla*, *Gujarati Dhokla*, *Chettinad Mushroom Roast*)."
            ),
            "provider": "CulinaMind Ayurvedic Knowledge Base",
            "disclaimer": "Informational culinary guidance only — not medical advice.",
        }

    # 4. Jain / Non-Onion-Garlic Guidance
    if "jain" in low or "no onion" in low or "without onion" in low:
        return {
            "reply": (
                "**Jain Culinary Adaptation Tips:**\n"
                "• Replace **onion & garlic** with **asafoetida (hing)** + toasted cumin + cashew-tomato base.\n"
                "• Replace **potatoes** with **boiled raw banana (plantain)** or paneer.\n"
                "• Explore verified Jain recipes: *Jain Sattvic Paneer Makhani*, *Gujarati Khaman Dhokla*, *Rajasthani Gatte ki Sabzi*, *Kashmiri Chaman*, and *Hostel Oats Khichdi*."
            ),
            "provider": "CulinaMind Dietary Expert System",
            "disclaimer": "Verify all packaged ingredients for strict compliance.",
        }

    if context_recipe:
        return {
            "reply": (
                f"Active Recipe Context — **{context_recipe['name']}** ({context_recipe['cuisine']}, {context_recipe['difficulty']}):\n"
                f"• **Time:** {context_recipe['prep_time_min'] + context_recipe['cook_time_min']} min | **Calories:** {context_recipe['calories']} kcal | **Protein:** {context_recipe['protein_g']}g\n"
                f"• **Plating:** {context_recipe.get('plating_guide', 'Serve warm.')}\n"
                f"• Ask me about any **cooking mistake**, **ingredient swap**, or **step clarification**!"
            ),
            "provider": "CulinaMind Stateful Cooking Copilot",
            "disclaimer": "Always verify internal cooking temperatures and allergens.",
        }

    return {
        "reply": (
            "I'm **CulinaMind AI Chef**! Try asking:\n"
            "• *'Namak zyada ho gaya / My curry is too salty, how do I fix it?'*\n"
            "• *'What can I substitute for paneer, dahi, or eggs?'*\n"
            "• *'Which dishes balance Pitta dosha or follow Jain rules?'*"
        ),
        "provider": "CulinaMind Culinary Expert System",
        "disclaimer": "CulinaMind AI combines deterministic validation, trained local ML, and optional LLM reasoning.",
    }
