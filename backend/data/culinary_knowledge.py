"""Culinary Knowledge Graph, Substitution Ontology, Store Grid, Mistake Fixer & NGO Data."""

from typing import Dict, List, Any

# ---------------------------------------------------------------------------
# 1. Ingredient Knowledge Graph (Nutrition, Price, Shelf-Life, Substitutions)
# ---------------------------------------------------------------------------
INGREDIENT_KB: Dict[str, Dict[str, Any]] = {
    "tomato": {"category": "Produce", "price_inr": 40, "shelf_days": 6, "jain_safe": True, "allergen": None, "flavors": ["tangy", "umami", "fresh"], "subs": [{"name": "tamarind paste", "ratio": "1 tbsp per 2 tomatoes", "impact": "sharper tang, less body"}, {"name": "red bell pepper", "ratio": "1:1 pureed", "impact": "sweeter, milder acidity"}]},
    "onion": {"category": "Produce", "price_inr": 35, "shelf_days": 21, "jain_safe": False, "allergen": None, "flavors": ["savory", "sweet", "aromatic"], "subs": [{"name": "asafoetida (hing) + cabbage", "ratio": "1/4 tsp hing + 1/2 cup minced cabbage", "impact": "Jain-friendly savory base"}, {"name": "fennel bulb", "ratio": "1:1 diced", "impact": "mildly sweet aromatic base"}]},
    "garlic": {"category": "Produce", "price_inr": 30, "shelf_days": 30, "jain_safe": False, "allergen": None, "flavors": ["pungent", "umami", "aromatic"], "subs": [{"name": "asafoetida (hing)", "ratio": "1/8 tsp per 2 cloves", "impact": "Jain-friendly umami aroma"}, {"name": "ginger", "ratio": "1:1 minced", "impact": "warmer zesty aroma"}]},
    "ginger": {"category": "Produce", "price_inr": 25, "shelf_days": 14, "jain_safe": False, "allergen": None, "flavors": ["spicy", "aromatic", "fresh"], "subs": [{"name": "dry ginger powder (sonth)", "ratio": "1/4 tsp per 1 tbsp fresh", "impact": "more concentrated warmth"}, {"name": "galangal", "ratio": "1:1", "impact": "citrusy earthy notes"}]},
    "potato": {"category": "Produce", "price_inr": 30, "shelf_days": 20, "jain_safe": False, "allergen": None, "flavors": ["earthy", "creamy"], "subs": [{"name": "raw banana (plantain)", "ratio": "1:1 boiled", "impact": "Jain-friendly starchy texture"}, {"name": "cauliflower", "ratio": "1:1 florets", "impact": "low-carb keto-friendly swap"}]},
    "raw banana": {"category": "Produce", "price_inr": 35, "shelf_days": 7, "jain_safe": True, "allergen": None, "flavors": ["earthy", "starchy"], "subs": [{"name": "potato", "ratio": "1:1", "impact": "softer texture (non-Jain)"}]},
    "spinach": {"category": "Produce", "price_inr": 30, "shelf_days": 4, "jain_safe": True, "allergen": None, "flavors": ["earthy", "fresh"], "subs": [{"name": "kale", "ratio": "1:1 chopped", "impact": "heartier bite"}, {"name": "fenugreek leaves (methi)", "ratio": "1:1", "impact": "aromatic slight bitterness"}]},
    "paneer": {"category": "Dairy & Eggs", "price_inr": 95, "shelf_days": 5, "jain_safe": True, "allergen": "dairy", "flavors": ["creamy", "mild"], "subs": [{"name": "firm tofu", "ratio": "1:1 cubed", "impact": "vegan, slightly lighter"}, {"name": "halloumi", "ratio": "1:1", "impact": "saltier, firmer sear"}]},
    "tofu": {"category": "Proteins & Tofu", "price_inr": 80, "shelf_days": 7, "jain_safe": True, "allergen": "soy", "flavors": ["mild", "umami"], "subs": [{"name": "paneer", "ratio": "1:1", "impact": "richer dairy creaminess"}, {"name": "chickpeas", "ratio": "1 cup per 150g", "impact": "soy-free plant protein"}]},
    "chicken breast": {"category": "Proteins & Tofu", "price_inr": 180, "shelf_days": 2, "jain_safe": False, "allergen": None, "flavors": ["savory", "umami"], "subs": [{"name": "paneer", "ratio": "1:1", "impact": "vegetarian high-protein swap"}, {"name": "soya chunks", "ratio": "1:1 hydrated", "impact": "vegan chewy protein"}]},
    "eggs": {"category": "Dairy & Eggs", "price_inr": 60, "shelf_days": 14, "jain_safe": False, "allergen": "egg", "flavors": ["rich", "savory"], "subs": [{"name": "flaxseed gel", "ratio": "1 tbsp ground flax + 3 tbsp water per egg", "impact": "vegan binder for baking"}, {"name": "besan (chickpea flour)", "ratio": "3 tbsp + 3 tbsp water per egg", "impact": "vegan savory omelette swap"}]},
    "milk": {"category": "Dairy & Eggs", "price_inr": 35, "shelf_days": 3, "jain_safe": True, "allergen": "dairy", "flavors": ["creamy", "sweet"], "subs": [{"name": "oat milk", "ratio": "1:1", "impact": "vegan creamy neutral"}, {"name": "coconut milk", "ratio": "1:1", "impact": "richer tropical note"}]},
    "yogurt": {"category": "Dairy & Eggs", "price_inr": 45, "shelf_days": 7, "jain_safe": True, "allergen": "dairy", "flavors": ["tangy", "creamy"], "subs": [{"name": "coconut yogurt", "ratio": "1:1", "impact": "vegan tangy swap"}, {"name": "buttermilk", "ratio": "1:1", "impact": "thinner consistency"}]},
    "butter": {"category": "Dairy & Eggs", "price_inr": 65, "shelf_days": 30, "jain_safe": True, "allergen": "dairy", "flavors": ["rich", "creamy"], "subs": [{"name": "olive oil", "ratio": "3/4 tbsp per 1 tbsp butter", "impact": "heart-healthy vegan"}, {"name": "ghee", "ratio": "1:1", "impact": "nuttier, higher smoke point"}]},
    "ghee": {"category": "Oils & Condiments", "price_inr": 90, "shelf_days": 180, "jain_safe": True, "allergen": "dairy", "flavors": ["nutty", "rich", "aromatic"], "subs": [{"name": "coconut oil", "ratio": "1:1", "impact": "vegan Ayurvedic swap"}, {"name": "olive oil", "ratio": "1:1", "impact": "lighter flavor"}]},
    "heavy cream": {"category": "Dairy & Eggs", "price_inr": 70, "shelf_days": 5, "jain_safe": True, "allergen": "dairy", "flavors": ["rich", "creamy"], "subs": [{"name": "cashew cream", "ratio": "1:1 blended soaked cashews", "impact": "vegan velvety richness"}, {"name": "coconut milk", "ratio": "1:1", "impact": "dairy-free rich body"}]},
    "mozzarella cheese": {"category": "Dairy & Eggs", "price_inr": 110, "shelf_days": 14, "jain_safe": True, "allergen": "dairy", "flavors": ["creamy", "milky"], "subs": [{"name": "cashew cheese", "ratio": "1:1", "impact": "vegan melt"}, {"name": "paneer + pinch salt", "ratio": "1:1 grated", "impact": "high-protein less stretch"}]},
    "basmati rice": {"category": "Grains & Lentils", "price_inr": 90, "shelf_days": 365, "jain_safe": True, "allergen": None, "flavors": ["aromatic", "mild"], "subs": [{"name": "quinoa", "ratio": "1:1", "impact": "higher protein, low glycemic"}, {"name": "cauliflower rice", "ratio": "1:1", "impact": "keto low-carb swap"}]},
    "quinoa": {"category": "Grains & Lentils", "price_inr": 140, "shelf_days": 365, "jain_safe": True, "allergen": None, "flavors": ["nutty", "earthy"], "subs": [{"name": "millets (foxtail/little)", "ratio": "1:1", "impact": "local budget superfood"}, {"name": "brown rice", "ratio": "1:1", "impact": "chewier texture"}]},
    "oats": {"category": "Grains & Lentils", "price_inr": 65, "shelf_days": 180, "jain_safe": True, "allergen": None, "flavors": ["nutty", "mild"], "subs": [{"name": "dalia (broken wheat)", "ratio": "1:1", "impact": "heartier texture (contains gluten)"}, {"name": "poha (flattened rice)", "ratio": "1:1", "impact": "lighter gluten-free"}]},
    "moong dal": {"category": "Grains & Lentils", "price_inr": 75, "shelf_days": 365, "jain_safe": True, "allergen": None, "flavors": ["earthy", "mild", "comforting"], "subs": [{"name": "masoor dal", "ratio": "1:1", "impact": "faster cooking, slightly sweeter"}, {"name": "toor dal", "ratio": "1:1", "impact": "richer nutty broth"}]},
    "chickpeas": {"category": "Grains & Lentils", "price_inr": 70, "shelf_days": 365, "jain_safe": True, "allergen": None, "flavors": ["nutty", "earthy"], "subs": [{"name": "black beans", "ratio": "1:1", "impact": "darker, earthier flavor"}, {"name": "white cannellini beans", "ratio": "1:1", "impact": "creamier mash"}]},
    "pasta": {"category": "Grains & Lentils", "price_inr": 85, "shelf_days": 365, "jain_safe": True, "allergen": "gluten", "flavors": ["mild", "starchy"], "subs": [{"name": "zucchini noodles", "ratio": "1:1", "impact": "keto & gluten-free"}, {"name": "chickpea pasta", "ratio": "1:1", "impact": "gluten-free, high protein"}]},
    "whole wheat flour": {"category": "Grains & Lentils", "price_inr": 50, "shelf_days": 180, "jain_safe": True, "allergen": "gluten", "flavors": ["nutty", "earthy"], "subs": [{"name": "almond flour", "ratio": "1:1", "impact": "keto & gluten-free"}, {"name": "jowar (sorghum) flour", "ratio": "1:1", "impact": "gluten-free Indian flatbread"}]},
    "besan": {"category": "Grains & Lentils", "price_inr": 55, "shelf_days": 180, "jain_safe": True, "allergen": None, "flavors": ["nutty", "savory"], "subs": [{"name": "moong dal batter", "ratio": "1:1", "impact": "lighter protein pancake"}]},
    "rice noodles": {"category": "Grains & Lentils", "price_inr": 95, "shelf_days": 365, "jain_safe": True, "allergen": None, "flavors": ["mild", "chewy"], "subs": [{"name": "soba noodles", "ratio": "1:1", "impact": "nuttier buckwheat flavor"}]},
    "bread": {"category": "Bakery & Bread", "price_inr": 45, "shelf_days": 4, "jain_safe": True, "allergen": "gluten", "flavors": ["toasty", "mild"], "subs": [{"name": "lettuce wraps", "ratio": "2 leaves per slice", "impact": "keto & gluten-free crunch"}]},
    "tortilla": {"category": "Bakery & Bread", "price_inr": 75, "shelf_days": 10, "jain_safe": True, "allergen": "gluten", "flavors": ["mild", "toasty"], "subs": [{"name": "corn tortilla", "ratio": "1:1", "impact": "gluten-free authentic flavor"}, {"name": "roti / chapati", "ratio": "1:1", "impact": "easy Indian pantry swap"}]},
    "olive oil": {"category": "Oils & Condiments", "price_inr": 120, "shelf_days": 365, "jain_safe": True, "allergen": None, "flavors": ["fruity", "rich"], "subs": [{"name": "avocado oil", "ratio": "1:1", "impact": "higher smoke point"}, {"name": "cold-pressed sesame oil", "ratio": "1:1", "impact": "nuttier Asian/Ayurvedic note"}]},
    "soy sauce": {"category": "Oils & Condiments", "price_inr": 75, "shelf_days": 365, "jain_safe": True, "allergen": "soy", "flavors": ["umami", "salty"], "subs": [{"name": "tamari", "ratio": "1:1", "impact": "gluten-free umami"}, {"name": "coconut aminos", "ratio": "1:1", "impact": "soy-free, lower sodium"}]},
    "coconut milk": {"category": "Oils & Condiments", "price_inr": 85, "shelf_days": 180, "jain_safe": True, "allergen": None, "flavors": ["creamy", "sweet"], "subs": [{"name": "almond milk + 1 tsp oil", "ratio": "1:1", "impact": "lighter calorie profile"}]},
    "bell pepper": {"category": "Produce", "price_inr": 50, "shelf_days": 7, "jain_safe": True, "allergen": None, "flavors": ["sweet", "crunchy", "fresh"], "subs": [{"name": "zucchini", "ratio": "1:1 sliced", "impact": "milder, softer crunch"}]},
    "broccoli": {"category": "Produce", "price_inr": 65, "shelf_days": 5, "jain_safe": True, "allergen": None, "flavors": ["earthy", "crunchy"], "subs": [{"name": "cauliflower", "ratio": "1:1", "impact": "milder nutty flavor"}]},
    "cucumber": {"category": "Produce", "price_inr": 25, "shelf_days": 6, "jain_safe": True, "allergen": None, "flavors": ["fresh", "crunchy", "cooling"], "subs": [{"name": "zucchini", "ratio": "1:1", "impact": "slightly firmer"}]},
    "avocado": {"category": "Produce", "price_inr": 130, "shelf_days": 3, "jain_safe": True, "allergen": None, "flavors": ["creamy", "rich", "fresh"], "subs": [{"name": "hung curd (Greek yogurt)", "ratio": "1:1", "impact": "higher protein, tangier"}]},
    "lemon": {"category": "Produce", "price_inr": 15, "shelf_days": 14, "jain_safe": True, "allergen": None, "flavors": ["tangy", "fresh", "bright"], "subs": [{"name": "amchur (dry mango powder)", "ratio": "1/2 tsp per tbsp juice", "impact": "fruity Indian tang"}, {"name": "apple cider vinegar", "ratio": "1:1", "impact": "sharper acidity"}]},
    "turmeric": {"category": "Spices & Herbs", "price_inr": 20, "shelf_days": 365, "jain_safe": True, "allergen": None, "flavors": ["earthy", "warm", "aromatic"], "subs": [{"name": "saffron strands", "ratio": "pinch", "impact": "floral luxury color"}]},
    "cumin": {"category": "Spices & Herbs", "price_inr": 25, "shelf_days": 365, "jain_safe": True, "allergen": None, "flavors": ["earthy", "warm", "aromatic"], "subs": [{"name": "coriander powder", "ratio": "1:1", "impact": "brighter citrusy spice"}]},
    "garam masala": {"category": "Spices & Herbs", "price_inr": 40, "shelf_days": 365, "jain_safe": True, "allergen": None, "flavors": ["spicy", "warm", "aromatic"], "subs": [{"name": "cumin + cinnamon + black pepper", "ratio": "1:1 mix", "impact": "homemade aromatic blend"}]},
    "asafoetida (hing)": {"category": "Spices & Herbs", "price_inr": 35, "shelf_days": 365, "jain_safe": True, "allergen": None, "flavors": ["savory", "umami", "aromatic"], "subs": [{"name": "onion powder", "ratio": "1/2 tsp per pinch", "impact": "non-Jain savory swap"}]},
    "basil": {"category": "Spices & Herbs", "price_inr": 35, "shelf_days": 4, "jain_safe": True, "allergen": None, "flavors": ["fresh", "aromatic", "sweet"], "subs": [{"name": "oregano", "ratio": "1/2 tsp dried per 2 tbsp fresh", "impact": "earthier Mediterranean note"}]},
    "coriander": {"category": "Spices & Herbs", "price_inr": 15, "shelf_days": 5, "jain_safe": True, "allergen": None, "flavors": ["fresh", "citrusy"], "subs": [{"name": "parsley", "ratio": "1:1", "impact": "milder fresh herb"}]},
    "peanuts": {"category": "Grains & Lentils", "price_inr": 45, "shelf_days": 180, "jain_safe": True, "allergen": "peanuts", "flavors": ["nutty", "crunchy"], "subs": [{"name": "sunflower seeds", "ratio": "1:1 roasted", "impact": "nut-free crunch"}]},
    "cashews": {"category": "Grains & Lentils", "price_inr": 110, "shelf_days": 180, "jain_safe": True, "allergen": "tree_nuts", "flavors": ["creamy", "sweet", "nutty"], "subs": [{"name": "melon seeds (magaz)", "ratio": "1:1 soaked", "impact": "nut-free silky gravy base"}]},
    "mushroom": {"category": "Produce", "price_inr": 65, "shelf_days": 4, "jain_safe": False, "allergen": None, "flavors": ["umami", "earthy"], "subs": [{"name": "eggplant", "ratio": "1:1 cubed", "impact": "Jain-friendly meaty bite"}]},
    "zucchini": {"category": "Produce", "price_inr": 55, "shelf_days": 6, "jain_safe": True, "allergen": None, "flavors": ["fresh", "mild"], "subs": [{"name": "bottle gourd (lauki)", "ratio": "1:1", "impact": "Ayurvedic cooling swap"}]},
    "salmon": {"category": "Proteins & Tofu", "price_inr": 320, "shelf_days": 2, "jain_safe": False, "allergen": "fish", "flavors": ["rich", "umami"], "subs": [{"name": "mackerel", "ratio": "1:1", "impact": "budget omega-3 rich"}, {"name": "marinated tofu", "ratio": "1:1", "impact": "vegan swap"}]},
    "banana": {"category": "Produce", "price_inr": 30, "shelf_days": 5, "jain_safe": True, "allergen": None, "flavors": ["sweet", "creamy"], "subs": [{"name": "applesauce", "ratio": "1/2 cup per banana", "impact": "lighter sweetness"}]},
    "cocoa powder": {"category": "Bakery & Bread", "price_inr": 75, "shelf_days": 365, "jain_safe": True, "allergen": None, "flavors": ["rich", "sweet", "bitter"], "subs": [{"name": "carob powder", "ratio": "1:1", "impact": "caffeine-free sweeter"}]},
    "honey": {"category": "Oils & Condiments", "price_inr": 90, "shelf_days": 730, "jain_safe": False, "allergen": None, "flavors": ["sweet", "floral"], "subs": [{"name": "maple syrup", "ratio": "1:1", "impact": "vegan & Jain-friendly"}, {"name": "jaggery", "ratio": "1:1 melted", "impact": "earthy mineral sweetness"}]},
}

# ---------------------------------------------------------------------------
# 2. Supermarket 2D Grid for A* vs BFS vs Greedy Search Pathfinding
# ---------------------------------------------------------------------------
# 10 rows x 12 cols: 0 = walkable aisle, 1 = shelf obstacle
STORE_GRID: List[List[int]] = [
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
]

STORE_SECTIONS: Dict[str, Dict[str, Any]] = {
    "Entrance": {"pos": [9, 0], "aisle": "Main Entry", "color": "#10b981"},
    "Produce": {"pos": [6, 0], "aisle": "Aisle 1 (Fresh Produce)", "color": "#22c55e"},
    "Bakery & Bread": {"pos": [3, 0], "aisle": "Aisle 2 (Bakery)", "color": "#f59e0b"},
    "Grains & Lentils": {"pos": [3, 3], "aisle": "Aisle 3 (Grains & Pulses)", "color": "#eab308"},
    "Spices & Herbs": {"pos": [0, 3], "aisle": "Aisle 4 (Spices & Masalas)", "color": "#ef4444"},
    "Oils & Condiments": {"pos": [3, 6], "aisle": "Aisle 5 (Oils & Sauces)", "color": "#f97316"},
    "Dairy & Eggs": {"pos": [0, 9], "aisle": "Aisle 6 (Chilled Dairy)", "color": "#3b82f6"},
    "Proteins & Tofu": {"pos": [6, 9], "aisle": "Aisle 7 (Proteins)", "color": "#8b5cf6"},
    "Frozen & Beverages": {"pos": [6, 6], "aisle": "Aisle 8 (Frozen & Drinks)", "color": "#06b6d4"},
    "Checkout": {"pos": [9, 11], "aisle": "Express Checkout", "color": "#ec4899"},
}

# ---------------------------------------------------------------------------
# 3. Cooking Mistake-Fixer Expert System Rules
# ---------------------------------------------------------------------------
MISTAKE_FIXES: List[Dict[str, Any]] = [
    {
        "id": "too_salty",
        "keywords": ["salty", "too much salt", "oversalted", "salt"],
        "problem": "Dish is Too Salty",
        "science": "Salt concentration is perceived strongly when unbalanced by acid, fat, or starch.",
        "fixes": [
            "Dilute with unsalted liquid (water, unsalted stock, coconut milk, or tomato puree).",
            "Add a splash of acid (lemon juice or vinegar) + a pinch of sugar/jaggery to counter-balance salt perception.",
            "For Indian curries/dals: simmer 2 raw peeled potato quarters (or dough balls) for 10 mins, then remove—they absorb excess brine.",
            "Add unsalted fat/dairy (cream, yogurt, butter, or cashew paste) to coat the palate."
        ],
    },
    {
        "id": "too_spicy",
        "keywords": ["spicy", "too hot", "chili", "chilli", "heat", "burning"],
        "problem": "Dish is Too Spicy / Hot",
        "science": "Capsaicin is fat-soluble and neutralized by casein protein in dairy and mild acidity.",
        "fixes": [
            "Stir in dairy (yogurt, cream, butter, milk, or coconut milk for vegan dishes)—fat binds capsaicin.",
            "Add natural sweetness (1 tsp honey, jaggery, maple syrup, or grated carrot).",
            "Brighten with lime/lemon juice or tamarind.",
            "Bulk up the dish with neutral starch (extra rice, noodles, potatoes, or bread on the side)."
        ],
    },
    {
        "id": "burnt_bottom",
        "keywords": ["burnt", "burned", "scorched", "charred", "smoky", "stuck"],
        "problem": "Burnt Bottom / Scorched Smell",
        "science": "Scraping the bottom releases bitter carbonized compounds into the entire pot.",
        "fixes": [
            "DO NOT scrape the bottom! Immediately transfer only the unburnt top portion to a clean pot.",
            "Add a splash of water/broth and a pinch of cinnamon, roasted cumin, or cream to mask smoky bitterness.",
            "For burnt rice: place a slice of white bread or half a raw onion on top, cover for 5 minutes to absorb burnt steam."
        ],
    },
    {
        "id": "curdled_gravy",
        "keywords": ["curdled", "split", "separated", "yogurt split", "broken sauce"],
        "problem": "Curdled Yogurt / Split Sauce",
        "science": "High heat + acid causes milk proteins to coagulate rapidly and separate from whey.",
        "fixes": [
            "Remove pan from heat immediately.",
            "Blend the gravy smooth with an immersion blender or whisk vigorously with 1 tsp cornstarch slurry.",
            "Prevention: always whisk yogurt with 1/2 tsp besan/cornstarch and add on LOW heat."
        ],
    },
    {
        "id": "watery_sauce",
        "keywords": ["watery", "runny", "thin", "too much water", "soup"],
        "problem": "Gravy or Sauce is Too Watery",
        "science": "Excess free water dilutes flavor molecules and reduces mouthfeel.",
        "fixes": [
            "Simmer uncovered on medium-high heat for 5–8 minutes to evaporate moisture.",
            "Whisk in a slurry (1 tsp cornstarch or roasted besan + 2 tbsp cold water) and simmer 2 minutes.",
            "Mash a spoonful of the dish's own beans/potatoes/lentils back into the sauce for natural thickening."
        ],
    },
    {
        "id": "undercooked_rice",
        "keywords": ["undercooked rice", "crunchy rice", "hard rice", "raw rice"],
        "problem": "Undercooked / Crunchy Rice",
        "science": "Starch granules ran out of steam before complete gelatinization.",
        "fixes": [
            "Sprinkle 3–4 tbsp hot water evenly across the rice.",
            "Cover tightly with a lid (place a clean cloth under lid to trap steam) and steam on lowest heat for 6–8 minutes.",
            "Rest covered off-heat for 5 minutes before fluffing with a fork."
        ],
    },
    {
        "id": "mushy_rice",
        "keywords": ["mushy", "sticky rice", "overcooked rice", "soggy rice"],
        "problem": "Mushy / Overcooked Rice",
        "science": "Excess amylopectin leached out from over-agitation or excess water.",
        "fixes": [
            "Spread immediately in a thin layer on a wide baking tray to vent steam for 5 minutes.",
            "Crisp it in a hot pan with a little oil as fried rice, or repurpose into rice cutlets, khichdi, or arancini."
        ],
    },
    {
        "id": "rubbery_paneer",
        "keywords": ["rubbery", "chewy paneer", "hard paneer", "tough"],
        "problem": "Hard / Rubbery Paneer or Tofu",
        "science": "Overcooking squeezes moisture out of protein matrices.",
        "fixes": [
            "Soak cooked paneer cubes in warm salted water (with a pinch of turmeric) for 10 minutes—they rehydrate and turn pillowy soft.",
            "Next time, add paneer only in the final 3 minutes of simmering."
        ],
    },
    {
        "id": "soggy_stirfry",
        "keywords": ["soggy", "steamed", "not crispy", "wet veggies"],
        "problem": "Soggy Stir-Fry Vegetables",
        "science": "Overcrowding the wok drops surface temperature, causing vegetables to steam instead of sear.",
        "fixes": [
            "Drain excess liquid into a bowl, crank heat to max, and flash-sear veggies in 1 tsp oil for 60 seconds.",
            "Thicken the drained liquid with cornstarch and toss back in right before serving."
        ],
    },
    {
        "id": "bitter_taste",
        "keywords": ["bitter", "burnt garlic", "methi bitter", "karela"],
        "problem": "Unexpected Bitterness",
        "science": "Burnt aromatics or bitter alkaloids dominate taste receptors.",
        "fixes": [
            "Add a pinch of salt + a touch of sweetness (sugar/jaggery) + acid (lemon)—sweet and salt directly suppress bitter receptors.",
            "If garlic burnt in oil at the start, discard that oil and restart the tempering—burnt garlic cannot be fully masked."
        ],
    },
]

# ---------------------------------------------------------------------------
# 4. Offline Fallback Barcode Nutri-Score Database (supplementing OpenFoodFacts)
# ---------------------------------------------------------------------------
BARCODE_FALLBACK_DB: Dict[str, Dict[str, Any]] = {
    "8901058851441": {"name": "Maggi 2-Minute Masala Noodles", "brand": "Nestlé", "nutriscore": "D", "health_verdict": "Moderate / Occasional", "calories_100g": 427, "protein_100g": 8.0, "carbs_100g": 63.5, "fat_100g": 15.7, "sugar_100g": 1.8, "sodium_mg_100g": 1028, "nova_group": 4, "tip": "High sodium & refined flour; boost nutrition by adding spinach, peas, and an egg or tofu."},
    "8901262010016": {"name": "Amul Taaza Toned Milk", "brand": "Amul", "nutriscore": "A", "health_verdict": "Good / Everyday Choice", "calories_100g": 58, "protein_100g": 3.0, "carbs_100g": 4.7, "fat_100g": 3.0, "sugar_100g": 4.7, "sodium_mg_100g": 45, "nova_group": 1, "tip": "Minimally processed protein & calcium source."},
    "8901491101837": {"name": "Quaker Rolled Oats", "brand": "Quaker", "nutriscore": "A", "health_verdict": "Good / Everyday Choice", "calories_100g": 389, "protein_100g": 11.8, "carbs_100g": 68.5, "fat_100g": 7.0, "sugar_100g": 1.1, "sodium_mg_100g": 5, "nova_group": 1, "tip": "Rich in beta-glucan soluble fiber—great for heart health and steady blood sugar."},
    "8901725121211": {"name": "Aashirvaad Whole Wheat Atta", "brand": "ITC Aashirvaad", "nutriscore": "A", "health_verdict": "Good / Everyday Choice", "calories_100g": 364, "protein_100g": 10.5, "carbs_100g": 76.8, "fat_100g": 1.4, "sugar_100g": 5.3, "sodium_mg_100g": 2, "nova_group": 1, "tip": "100% whole grain complex carbs with natural fiber."},
    "5449000000996": {"name": "Coca-Cola Original", "brand": "Coca-Cola", "nutriscore": "E", "health_verdict": "Bad / Limit Intake", "calories_100g": 42, "protein_100g": 0.0, "carbs_100g": 10.6, "fat_100g": 0.0, "sugar_100g": 10.6, "sodium_mg_100g": 10, "nova_group": 4, "tip": "High added sugar with zero fiber or protein. Swap with sparkling lime mint water."},
    "3017620422003": {"name": "Nutella Hazelnut Spread", "brand": "Ferrero", "nutriscore": "E", "health_verdict": "Bad / Limit Intake", "calories_100g": 539, "protein_100g": 6.3, "carbs_100g": 57.5, "fat_100g": 30.9, "sugar_100g": 56.3, "sodium_mg_100g": 41, "nova_group": 4, "tip": "Over 56% sugar + palm oil. Try unsweetened peanut/almond butter with cocoa."},
    "8901063092617": {"name": "Britannia NutriChoice Digestive", "brand": "Britannia", "nutriscore": "C", "health_verdict": "Moderate / Occasional", "calories_100g": 481, "protein_100g": 7.5, "carbs_100g": 68.0, "fat_100g": 20.5, "sugar_100g": 18.0, "sodium_mg_100g": 420, "nova_group": 4, "tip": "Contains whole wheat fiber, but watch portion size due to added sugar and palm oil."},
}

# ---------------------------------------------------------------------------
# 5. Excess Food Donation NGO Directory (Anti-Waste Network)
# ---------------------------------------------------------------------------
FOOD_DONATION_NGOS: List[Dict[str, Any]] = [
    {"id": "ngo-1", "name": "No Food Waste — Chennai Chapter", "city": "Chennai", "lat": 13.0827, "lon": 80.2707, "accepts": ["Fresh Cooked Meals", "Packaged Grains", "Surplus Event Food"], "min_servings": 10, "hours": "8:00 AM – 10:00 PM", "helpline": "+91-90877-90877", "website": "https://nofoodwaste.org"},
    {"id": "ngo-2", "name": "Robin Hood Army — Kattankulathur & Tambaram", "city": "Chennai", "lat": 12.8230, "lon": 80.0444, "accepts": ["Fresh Cooked Veg/Non-Veg Meals", "Dry Rations", "Bakery Surplus"], "min_servings": 5, "hours": "9:00 AM – 9:30 PM", "helpline": "Volunteer Pickup via Web", "website": "https://robinhoodarmy.com"},
    {"id": "ngo-3", "name": "Feeding India by Zomato — South Hub", "city": "Chennai", "lat": 13.0067, "lon": 80.2206, "accepts": ["Dry Staples", "Bulk Cooked Food", "Packaged Groceries"], "min_servings": 15, "hours": "9:00 AM – 8:00 PM", "helpline": "App & Web Dispatch", "website": "https://www.feedingindia.org"},
    {"id": "ngo-4", "name": "Akshaya Patra Community Kitchen", "city": "Bengaluru / Pan-India", "lat": 12.9716, "lon": 77.5946, "accepts": ["Unopened Dry Grains", "Lentils", "Cooking Oil"], "min_servings": 20, "hours": "7:00 AM – 6:00 PM", "helpline": "+91-80-3014-3400", "website": "https://www.akshayapatra.org"},
    {"id": "ngo-5", "name": "Roti Bank Mumbai Foundation", "city": "Mumbai", "lat": 19.0760, "lon": 72.8777, "accepts": ["Fresh Cooked Meals", "Packaged Snacks", "Fruits"], "min_servings": 10, "hours": "8:00 AM – 11:00 PM", "helpline": "+91-86555-80001", "website": "https://rotibankfoundation.org"},
    {"id": "ngo-6", "name": "Delhi FoodBanking Network", "city": "New Delhi", "lat": 28.6139, "lon": 77.2090, "accepts": ["Packaged Food", "Dry Rations", "Fresh Produce"], "min_servings": 15, "hours": "9:00 AM – 6:30 PM", "helpline": "+91-11-4104-9522", "website": "https://www.delhifoodbanking.org"},
]
