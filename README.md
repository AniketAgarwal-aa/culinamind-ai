# CulinaMind AI — Intelligent Culinary & Recipe Engineering Platform

**CulinaMind AI** is a full-stack Artificial Intelligence platform that unifies **Information Retrieval (TF-IDF + Cosine Similarity)**, **Online Preference Learning (Rocchio Algorithm)**, **Knowledge-Graph Substitution Reasoning**, **Constraint Satisfaction Planning (CSP)**, **Classical Heuristic Search (A\* vs. BFS vs. Greedy Best-First)**, and **Computer Vision Freshness Analysis (HSV Color-Space Segmentation)** into a cohesive, zero-key-required culinary copilot.

Built with **FastAPI**, **React + Vite + Tailwind CSS**, **SQLite**, and optional **Gemini 2.0 Flash** multimodal/LLM upgrades—designed to run **100% offline/locally with zero paid API keys** and deploy cleanly to **Vercel**, **Docker**, or **Hugging Face Spaces**.

---

## Core AI & Engineering Highlights

| AI Domain | Algorithm / Technique | Real-World Capability |
|---|---|---|
| **Hybrid Recommender & XAI** | TF-IDF + Cosine Similarity + Substitution Graph + Online Rocchio Taste Vector | Pantry-first recipe matching with explainable score attribution, automatic ingredient swap rescue, and live preference learning from 1–5★ ratings |
| **Constraint Satisfaction (CSP)** | Backtracking + Forward Checking + Multi-Objective Heuristic | Generates 7-day Breakfast/Lunch/Dinner plans respecting Veg, Vegan, **Jain (no onion/garlic/root)**, **Ayurvedic (Vata/Pitta/Kapha)**, Keto, Diabetic, Allergen, Calorie, and Budget constraints |
| **Classical Graph Search** | **A\* Search (Manhattan Heuristic)** vs. BFS vs. Greedy Best-First + Nearest-Neighbor TSP | Plans optimal in-store grocery pickup routes across a 10×12 supermarket grid and benchmarks node-expansion savings live |
| **Computer Vision** | Pillow HSV Color-Space Segmentation + Oxidation/Mold Heuristics (+ optional Gemini Vision) | Scores food/fridge photo freshness (0–100), flags spoilage risk, infers visible ingredients, and suggests zero-waste rescue recipes |
| **Culinary Expert System** | Rule-Based + Food-Science Knowledge Graph (+ optional Gemini 2.0 Flash) | Real-time cooking mistake recovery (*too salty, burnt bottom, curdled gravy, rubbery paneer*), Jain/Ayurvedic adaptation, and utensil-aware guidance |
| **Accessibility & Hands-Free UX** | Web Speech API Voice Commands, Text-to-Speech (TTS), Visual Flash Alerts, Web Audio Rhythm | Full hands-free cooking mode for busy, visually impaired, and hearing-impaired cooks, plus Kitchen Safety & Emergency panel |
| **Smart Commerce & Anti-Waste** | OpenFoodFacts Live Barcode Nutri-Score (A–E), 10-Min Quick-Commerce Deep Links, Haversine NGO Finder | Instant Blinkit / Zepto / Swiggy Instamart search links, live barcode health grading, pantry expiry alerts, and excess food donation NGO ranking |

---

## Verified AI Benchmarks (`ml/evaluate_ai.py`)

Reproducible metrics generated directly from `python3 ml/evaluate_ai.py`:

| Module | Metric | Result |
|---|---|---|
| **Hybrid Recommender (10 Personas)** | Precision@5 / Recall@5 | **95.0% / 95.0%** |
| **Hybrid Recommender** | NDCG@5 / MRR | **0.961 / 1.000** |
| **A\* vs. BFS Store Search (5 Routes)** | Total Path Length (Optimality) | **151 steps (100% Optimal)** |
| **A\* vs. BFS Store Search** | Nodes Expanded (A\* vs. BFS) | **299 vs. 720 (58.5% Reduction)** |
| **CSP 7-Day Meal Planner (5 Profiles)** | Hard Constraint Satisfaction | **100%** |
| **CSP 7-Day Meal Planner** | Avg Calorie Target RMSE / Solve Time | **±64.4 kcal / 1.97 ms** |

---

## System Architecture

```mermaid
flowchart LR
    UI["React + Vite + Tailwind SPA\n(Voice, TTS, Flash Alerts, A* Grid)"] --> API["FastAPI REST Layer\n(/api/* + Vercel Serverless)"]
    API --> REC["Hybrid Recommender\n(TF-IDF + Rocchio + Sub Graph)"]
    API --> CSP["7-Day Meal Planner\n(CSP Forward Checking)"]
    API --> ASTAR["Store Route Engine\n(A* vs BFS vs Greedy)"]
    API --> CV["Vision Analyzer\n(HSV Freshness + Gemini Opt.)"]
    API --> EXP["Culinary Expert System\n(Mistake Fixer + LLM Bridge)"]
    API --> DB[("SQLite Persistence\n(Pantry, Community, Feedback)")]
    API --> EXT["External APIs\n(OpenFoodFacts, Blinkit/Zepto/Instamart)"]
```

---

## Quick Start (Local Development)

```bash
# 1. Clone repository
git clone https://github.com/<your-username>/culinamind-ai.git
cd culinamind-ai

# 2. Backend setup
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Run AI benchmarks & tests
python3 ml/evaluate_ai.py
pytest -v backend/tests/

# 4. Build frontend & launch full-stack server
cd frontend && npm install && npm run build && cd ..
uvicorn backend.main:app --reload --port 8000
```

Open **http://localhost:8000** in your browser.

---

## Deployment Options

1. **Vercel (Full-Stack React + Python Serverless)**:
   - Pre-configured via `vercel.json` and `api/index.py`. Run `vercel --prod` or connect the GitHub repo directly in Vercel.
2. **Docker / Hugging Face Spaces (Docker Space)**:
   - Multi-stage `Dockerfile` builds the React frontend and serves everything via Uvicorn on port `7860`.
   - `docker build -t culinamind-ai . && docker run -p 7860:7860 culinamind-ai`
3. **Kaggle / Google Colab**:
   - Upload `data/recipes_dataset.csv` and `notebooks/culinamind_ai_experiments.ipynb` to run all IR, CSP, and A\* search experiments interactively.

---

## Project Structure

```text
culinamind-ai/
├── api/index.py                     # Vercel Python Serverless entry point
├── backend/
│   ├── main.py                      # FastAPI app + SPA static serving
│   ├── database.py                  # SQLite persistence (Pantry, Community, Feedback)
│   ├── ai/
│   │   ├── recommender.py           # TF-IDF + Substitution Graph + Rocchio Learning
│   │   ├── meal_planner_csp.py      # CSP 7-Day Meal Planner with Forward Checking
│   │   ├── astar_router.py          # A* vs BFS vs Greedy Best-First Store Router
│   │   ├── vision_analyzer.py       # HSV Computer Vision Freshness Analyzer
│   │   ├── cooking_assistant.py     # Mistake-Fixer Expert System + Optional Gemini
│   │   └── grocery_engine.py        # Cost Optimizer, OpenFoodFacts & NGO Finder
│   ├── data/
│   │   ├── recipes_seed.py          # 28 curated multi-cuisine/Jain/Ayurvedic recipes
│   │   └── culinary_knowledge.py    # 50+ ingredient ontology, 10x12 store grid, fixes
│   └── tests/test_ai_and_api.py     # Automated pytest suite
├── frontend/                        # React 18 + Vite + Tailwind CSS SPA
├── ml/
│   ├── evaluate_ai.py               # Reproducible AI benchmark & CSV exporter
│   └── benchmark_results.json       # Verified evaluation metrics
├── data/recipes_dataset.csv         # Kaggle-ready structured dataset
├── notebooks/culinamind_ai_experiments.ipynb
├── docs/
│   ├── ARCHITECTURE.md              # Mathematical & AI design documentation
│   └── PRESENTATION_OUTLINE.md      # 12-slide course presentation outline
├── Dockerfile
└── vercel.json
```
