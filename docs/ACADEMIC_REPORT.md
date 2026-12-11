# CulinaMind AI v3.0 — Technical & Academic Research Report

**Project Title**: CulinaMind AI — Intelligent Culinary & Recipe Engineering Platform  
**Repository Slug**: `culinamind-ai`  
**Version**: 3.0.0  

## Abstract
Generic LLM recipe wrappers frequently hallucinate allergen safety, fail to scale seasonings non-linearly, ignore household dietary intersections, and cannot coordinate multi-dish stove schedules or pantry reconciliation. **CulinaMind AI** addresses these gaps through a unified, offline-first culinary intelligence platform combining classical artificial intelligence (Constraint Satisfaction, Exact Dynamic Programming TSP, A\*/Dijkstra/BFS heuristic search, and Resource-Constrained Project Scheduling), domain-specific compilation (a Culinary Intermediate Representation DAG with deterministic validation), and project-owned calibrated scikit-learn machine learning models. Across 40 curated multi-regional recipes and 70+ Indian/Hinglish ingredient aliases, CulinaMind AI achieves `0.967` Precision@5 (`1.0` MRR, `0.45 ms` median latency), `60.5%` A\* search-space reduction over BFS, `50.5%` multi-dish makespan reduction via RCPSP parallel scheduling, `0.823` Macro-F1 on English/Hinglish cooking-mistake classification (`+0.306` over keyword baseline), and `15.5%` MAE reduction on cooking-time estimation—verified end-to-end by 17 automated pytest suites.

## 1. System Architecture
CulinaMind AI connects the full kitchen lifecycle (`Acquisition -> Multi-Location Pantry -> Multilingual Discovery -> IR Compilation & Validation -> Non-Linear Scaling -> Parallel RCPSP Cooking -> Idempotent Reconciliation & Leftovers -> Household CSP Planning`):
- **Backend**: FastAPI (`backend/main.py`) + SQLite (`backend/database.py`) with PBKDF2-HMAC-SHA256 bearer authentication, household isolation, idempotent pantry reconciliation, version history, and GDPR-style data export/deletion.
- **Frontend**: React + Vite + Tailwind CSS Editorial Culinary Studio (`frontend/src/`) with Light, Dark, and High-Contrast accessibility themes, font scaling, visual flash timer alerts, Web Speech voice/TTS copilot, 2D SVG Knowledge Graph, and RCPSP burner timeline.
- **Optional Interoperability**: Strictly decoupled from PiattoAI, exposing an optional versioned Pydantic contract (`piattoai.v1`) at `POST /api/integrations/piattoai/ingest`.

## 2. Core AI & Culinary Engineering Algorithms
1. **Multilingual Hybrid Recommender (`backend/ai/recommender.py`)**: Normalizes Hindi/Hinglish/Marathi/South Indian aliases (`pyaaz`, `kanda`, `batata`, `palak`, `dahi`, `haldi`, `lehsun`) to canonical IDs before scoring recipes via TF-IDF cosine similarity, Knowledge-Graph substitution rescue (`0.72` credit), and online Rocchio preference updates.
2. **Culinary IR Compiler & Deterministic Validator (`backend/ai/recipe_compiler.py`)**: Compiles recipes into a typed Directed Acyclic Graph (`culinamind.ir.v1`) separating active-hand vs. passive-heat operations and burner requirements. The validator deterministically catches Jain (onion/garlic/root), vegan, allergen, and equipment violations without relying on probabilistic LLM judgment.
3. **Non-Linear Culinary Scaling**: Bulk ingredients scale linearly ($s = N_{\text{target}} / N_{\text{base}}$), spices/acids scale sub-linearly ($s^{0.75}$), cook times adjust logarithmically for vessel thermal mass, and user-locked ingredients remain fixed.
4. **Parallel RCPSP Cooking Scheduler (`backend/ai/parallel_scheduler.py`)**: Uses Critical-Path Longest Remaining Path (LRP) list scheduling at 0.5-minute resolution across $B$ burners and $H$ chef hands with dynamic delay rescheduling.
5. **Household CSP Meal Planner (`backend/ai/meal_planner_csp.py`)**: Enforces hard dietary intersections (e.g., multi-member `veg` + `jain` + `gluten-free`) and allergen exclusions via backtracking + forward checking, returning `feasible: false` with an explicit `infeasibility_explanation` whenever constraints conflict rather than silently violating safety rules.
6. **Held-Karp Exact TSP + A\* Store Routing (`backend/ai/astar_router.py`)**: Computes exact minimum-walk aisle ordering via Held-Karp DP TSP ($\le 9$ stops) and benchmarks Manhattan-heuristic A\* against Dijkstra, BFS, and Greedy Best-First on a simulated 10×12 store grid.
7. **Project-Owned Calibrated ML Models (`ml/train_models.py`)**:
   - `mistake_classifier.joblib`: Dual Word `(1,2)` + Char-WB `(3,5)` TF-IDF + Calibrated LinearSVC (120 English/Hinglish utterances, 10 classes).
   - `function_classifier.joblib`: Char-WB TF-IDF + Calibrated LinearSVC (59 ingredients, 6 culinary roles, 4-fold CV).
   - `duration_regressor.joblib`: Ridge Regression on 6 engineered complexity features (40 recipes).

## 3. Executed Experimental Results (`ml/benchmark_results.json`)

| Subsystem | Metric | CulinaMind AI v3.0 | Baseline | Improvement |
| :--- | :--- | :---: | :---: | :---: |
| Hybrid Recommender (15 personas incl. Hinglish) | Precision@5 / NDCG@5 / MRR | `0.967` / `0.952` / `1.000` | — | Median `0.45 ms` |
| Mistake Classifier (`mistake_classifier.joblib`) | Test Accuracy / Macro-F1 | `0.833` / `0.823` | `0.533` / `0.517` (Keyword) | **`+0.306` Macro-F1** |
| Function Classifier (`function_classifier.joblib`) | 4-Fold CV Macro-F1 | `0.747 ± 0.074` | — | 6 culinary roles |
| Duration Estimator (`duration_regressor.joblib`) | Test MAE / RMSE | `6.74` / `7.75 min` | `7.98` / `9.32 min` (Mean) | **`-15.5%` MAE** |
| Held-Karp Exact TSP + A\* (4 scenarios) | Optimal Steps / Nodes Expanded | `122` steps / `228` nodes | `122` steps / `577` BFS nodes | **`-60.5%` nodes** |
| Parallel RCPSP Scheduler (3 dishes, 2 burners) | Makespan / Conflicts | `27.0 min` / `0` conflicts | `54.5 min` (Sequential) | **`-27.5 min` (50.5%)** |
| Household CSP Meal Planner | Solve Time / Hard Violations | `5.63 ms` / `0` violations | — | `343` backtracks pruned |

## 4. Scientific Limitations & Ethics
- **Vision Safety Boundary**: HSV multi-view analysis (`backend/ai/vision_analyzer.py`) estimates visible surface cues and dish hypotheses with clarifying QA; photographs cannot verify microbiological safety, internal temperature, or hidden allergens.
- **Nutrition Disclaimer**: Deterministic IFCT-2017 / USDA-FDC nutrition estimates (`backend/ai/nutrition_engine.py`) carry propagated uncertainty bounds ($\pm 8\%$ to $\pm 35\%$) and are informational, not medical advice.
- **Simulated Store Layout**: Store routing benchmarks operate on a simulated 10×12 reference supermarket grid rather than live third-party store maps.

## 5. Reproducibility
```bash
.venv/bin/python ml/evaluate_ai.py
.venv/bin/python ml/train_models.py
.venv/bin/pytest -v
cd frontend && npm run build
```
