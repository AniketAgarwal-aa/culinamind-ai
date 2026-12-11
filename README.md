# CulinaMind AI — Intelligent Culinary & Recipe Engineering Platform

**Repository Slug**: `culinamind-ai` | **Version**: `3.0.0`  
**Stack**: FastAPI • React + Vite + Tailwind CSS • SQLite • Scikit-Learn • Classical AI (CSP, Held-Karp TSP, A\*, RCPSP) • Multi-View HSV Vision

CulinaMind AI is a full-stack, research-oriented culinary intelligence platform that connects the complete kitchen lifecycle—from pantry inventory and multilingual/Hinglish recipe discovery to deterministic recipe compilation, non-linear scaling, parallel multi-dish burner scheduling, household meal planning, optimal grocery routing, and idempotent post-cooking pantry reconciliation.

> **Strict Separation from PiattoAI**: CulinaMind AI operates 100% independently with zero dependency on PiattoAI. An optional versioned interoperability contract (`piattoai.v1` at `POST /api/integrations/piattoai/ingest`) is provided to consume structured PiattoAI payloads when available.

---

## Key Capabilities (v3.0)

- **Multilingual & Regional Hybrid Recommender**: 40 curated regional Indian & global recipes (`backend/data/corpus.py`) + 70+ Hindi/Hinglish/Marathi/South Indian ingredient aliases (`pyaaz`, `kanda`, `batata`, `palak`, `dahi`, `haldi`, `lehsun`) with TF-IDF cosine similarity, Knowledge-Graph substitution rescue, online Rocchio taste learning, and Explainable AI (XAI) breakdowns.
- **Culinary IR Compiler, Deterministic Validator & Non-Linear Scaler (`backend/ai/recipe_compiler.py`)**:
  - Compiles recipes into a typed `culinamind.ir.v1` DAG separating active-hand vs. passive-heat operations.
  - Deterministically catches Jain, vegan, allergen, and equipment violations.
  - Scales bulk ingredients linearly, spices/acids sub-linearly ($\text{factor}^{0.75}$), and supports user-locked ingredients.
- **Parallel Multi-Recipe Cooking Scheduler (`backend/ai/parallel_scheduler.py`)**: Critical-Path RCPSP list scheduler coordinating simultaneous dishes across burners and hands with dynamic delay rescheduling.
- **Household Multi-Diet CSP Meal Planner (`backend/ai/meal_planner_csp.py`)**: Backtracking + forward checking across 1–14 days with strict hard/soft constraint separation and explicit infeasibility explanations (zero silent hard-constraint violations).
- **Exact Held-Karp DP TSP + A\* / Dijkstra / BFS / Greedy Store Router (`backend/ai/astar_router.py`)**: Optimal aisle sequencing and pathfinding benchmarked on a simulated 10×12 supermarket layout.
- **Project-Owned Trained ML Models (`ml/train_models.py`, `ml/artifacts/*.joblib`)**:
  - `mistake_classifier.joblib`: Dual Word+Char TF-IDF + Calibrated LinearSVC classifying English/Hinglish cooking mishaps.
  - `function_classifier.joblib`: Char-WB TF-IDF + Calibrated LinearSVC predicting culinary ingredient roles.
  - `duration_regressor.joblib`: Ridge Regression predicting realistic total cooking duration.
- **Deterministic IFCT-2017 / USDA-FDC Nutrition Engine (`backend/ai/nutrition_engine.py`)**: Per-serving macros and sodium with explicit provenance and propagated uncertainty bounds ($\pm\%$).
- **Multi-View Visible-Quality Vision & Complex-Gravy QA (`backend/ai/vision_analyzer.py`)**: Multi-angle HSV fusion, exposure/blur quality gate, interactive clarifying questions (`texture`, `is_dairy`), and explicit scientific limitations (never claims microbiological safety or allergen absence from a photo).
- **Security, Privacy & Kitchen Lifecycle (`backend/database.py`)**: PBKDF2-HMAC-SHA256 user auth, household isolation, multi-location pantry (`Fridge`, `Freezer`, `Pantry`, `Spice Cabinet`, `Counter`), idempotent cooked-recipe reconciliation + leftover logging, recipe version history, culinary science experiment log, and GDPR-style JSON export/deletion.
- **Editorial Culinary Studio UI (`frontend/src/`)**: Light / Dark / High-Contrast accessibility themes, font scaling, visual flash alerts, Web Speech hands-free voice/TTS copilot, 2D SVG Culinary Knowledge Graph, and live AI Research Lab.

---

## Verified Benchmark Results (`ml/benchmark_results.json`)

| Subsystem | Metric | Executed Result | Baseline Comparison |
| :--- | :--- | :--- | :--- |
| **Hybrid Recommender** (15 personas incl. Hinglish) | Precision@5 / NDCG@5 / MRR | `0.967` / `0.952` / `1.000` | Median latency `0.45 ms` |
| **Mistake Classifier** (`mistake_classifier.joblib`) | Test Accuracy / Macro-F1 | `0.833` / `0.823` | Keyword baseline `0.533` / `0.517` (**`+0.306` F1**) |
| **Function Classifier** (`function_classifier.joblib`) | 4-Fold CV Macro-F1 | `0.747 ± 0.074` | 6 culinary roles |
| **Duration Regressor** (`duration_regressor.joblib`) | Test MAE / RMSE | `6.74` / `7.75 min` | Mean baseline `7.98` / `9.32 min` (**`-15.5%` MAE**) |
| **Held-Karp Exact TSP + A\*** (4 scenarios) | Optimal Steps / Nodes | `122` steps / `228` nodes | BFS `577` nodes (**`60.5%` node reduction**) |
| **Parallel RCPSP Scheduler** (3 dishes, 2 burners) | Parallel Makespan | `27.0 min` (`0` conflicts) | Sequential `54.5 min` (**`50.5%` time saved**) |
| **Household CSP Meal Planner** | Solve Time / Hard Violations | `5.63 ms` / `0` violations | `343` backtracks pruned |
| **Automated Test Suite** (`pytest -v`) | Unit + ML + API + Security | **17 / 17 passed** (`2.25s`) | 100% pass rate |

---

## Quick Start (Local Development)

### 1. Backend & ML Pipeline
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Train ML checkpoints & run reproducible benchmarks
python ml/evaluate_ai.py
python ml/train_models.py

# Run all 17 automated tests
pytest -v

# Start FastAPI server (serves API + built React SPA at http://localhost:8000)
uvicorn backend.main:app --reload --port 8000
```

### 2. Frontend (React + Vite + Tailwind)
```bash
cd frontend
npm install
npm run build   # Builds production bundle into frontend/dist
npm run dev     # Optional Vite dev server on http://localhost:5173
```

### 3. Docker Deployment
```bash
docker build -t culinamind-ai .
docker run -p 8000:8000 culinamind-ai
```

---

## Documentation Index
- [`docs/ACADEMIC_REPORT.md`](docs/ACADEMIC_REPORT.md) — Formal technical & academic research report
- [`docs/REQUIREMENTS_TRACEABILITY.md`](docs/REQUIREMENTS_TRACEABILITY.md) — End-to-end requirements-to-code traceability matrix
- [`docs/MODEL_CARDS.md`](docs/MODEL_CARDS.md) — Model cards, baselines, calibration & limitations
- [`docs/DATASET_CARDS.md`](docs/DATASET_CARDS.md) — Dataset provenance, lexicon & food composition tables
- [`docs/SECURITY_AND_PRIVACY.md`](docs/SECURITY_AND_PRIVACY.md) — Auth, isolation, idempotency, privacy & PiattoAI decoupling
- [`ai_studio/prompts_and_schemas.json`](ai_studio/prompts_and_schemas.json) — Reproducible Google AI Studio prompt & schema fixtures
- [`CHANGELOG.md`](CHANGELOG.md) — Version history
