# Changelog — CulinaMind AI

## [3.0.0] — 2026-12-11
### Added
- **Regional Indian & Global Corpus (`40` recipes)**: Added 12 curated regional recipes (`backend/data/regional_recipes_ext.py`, `backend/data/corpus.py`) including Maharashtrian Poha, Chettinad Pepper Mushroom, Kerala Coconut Ishtu, Gujarati Khaman Dhokla, Bengali Begun Shorshe, Punjabi Baingan Bharta, Rajasthani Gatte ki Sabzi, South Indian Rava Upma, Andhra Bendakaya Pulusu, Middle Eastern Cauliflower Tahini Bowl, Kashmiri Chaman, and Hostel Electric-Kettle Oats Khichdi, plus `data/dataset_registry.json`.
- **Multilingual & Hinglish Lexicon (`backend/data/multilingual_lexicon.py`)**: 70+ regional aliases (`pyaaz`, `kanda`, `batata`, `palak`, `dahi`, `haldi`, `lehsun`, `kaju`), 59 culinary functions, preparation-state rules, and 50+ IFCT-2017/USDA-FDC food composition entries.
- **Culinary IR Compiler, Deterministic Validator & Non-Linear Scaler (`backend/ai/recipe_compiler.py`)**: Typed `culinamind.ir.v1` DAG compiler, deterministic dietary/allergen/equipment validator, locked-ingredient non-linear scaling ($\text{factor}^{0.75}$ for spices/acids), and contextual substitution reasoning.
- **Parallel RCPSP Multi-Recipe Cooking Scheduler (`backend/ai/parallel_scheduler.py`)**: Critical-path list scheduler coordinating multi-dish cooking across burners and hands with dynamic delay rescheduling (50.5% makespan reduction in 3-dish benchmark).
- **Deterministic Nutrition Engine (`backend/ai/nutrition_engine.py`)**: IFCT/USDA per-serving macro and sodium calculator with provenance and uncertainty propagation.
- **Project-Owned Trained ML Models (`ml/train_models.py`, `ml/artifacts/*.joblib`)**:
  - `mistake_classifier.joblib` (Test Macro-F1 `0.823` vs `0.517` keyword baseline, `+0.306`).
  - `function_classifier.joblib` (4-fold CV Macro-F1 `0.747 ± 0.074`).
  - `duration_regressor.joblib` (Test MAE `6.74 min` vs `7.98 min` mean baseline, `-15.5%`).
- **Held-Karp Exact DP TSP & Dijkstra Benchmark (`backend/ai/astar_router.py`)**: Exact optimal stop ordering for $\le 9$ stops alongside A\*, Dijkstra, BFS, and Greedy Best-First.
- **Household Multi-Diet CSP Meal Planner (`backend/ai/meal_planner_csp.py`)**: 1–14 day horizon, hard dietary intersection across household members, and explicit infeasibility explanations with zero silent hard-constraint violations.
- **Multi-View Vision + Clarifying QA (`backend/ai/vision_analyzer.py`)**: Multi-angle HSV fusion, image-quality gate, complex-gravy disambiguation, and explicit microbiological safety limitation disclaimer.
- **Optional PiattoAI Interoperability Contract (`backend/integrations/piattoai_adapter.py`)**: Strictly optional `piattoai.v1` Pydantic contract and ingestion endpoint (`POST /api/integrations/piattoai/ingest`) keeping CulinaMind 100% independent.
- **Security, Privacy & Lifecycle Persistence (`backend/database.py`, `backend/main.py`)**: PBKDF2-HMAC-SHA256 user auth, household isolation, multi-location pantry, idempotent cooked-recipe reconciliation + leftover logging, recipe version history, culinary science experiment log, and GDPR-style export/deletion.
- **Google AI Studio Reproducible Fixtures (`ai_studio/prompts_and_schemas.json`)**.
- **Editorial Culinary Studio Frontend (`frontend/src/`)**: High-Contrast + Light/Dark themes, Account/Privacy modal, Non-Linear Scaling with ingredient locks, Validator & IFCT/USDA Nutrition cards, Parallel RCPSP burner timeline, Multi-View Vision QA, PiattoAI contract tester, 2D SVG Knowledge Graph, and Experiment Lab.
- **Documentation & Testing**: Expanded `pytest` suite to 17 automated tests and added `docs/REQUIREMENTS_TRACEABILITY.md`, `docs/MODEL_CARDS.md`, `docs/DATASET_CARDS.md`, `docs/SECURITY_AND_PRIVACY.md`, and `docs/ACADEMIC_REPORT.md`.

## [2.0.0] — Baseline
- Initial full-stack CulinaMind AI implementation (`86aec57`) with 28 recipes, TF-IDF + Rocchio recommender, 7-day CSP planner, A\*/BFS/Greedy router, HSV vision analyzer, voice/TTS cooking mode, barcode scanner, pantry expiry tracker, NGO finder, and community verification.
