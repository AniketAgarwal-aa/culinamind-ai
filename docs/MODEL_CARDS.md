# Model Cards — CulinaMind AI v3.0

All project-owned machine learning models are trained reproducibly via `.venv/bin/python ml/train_models.py` and persisted under `ml/artifacts/`. Metrics below reflect actual executed runs recorded in `ml/training_report.json` and `ml/benchmark_results.json`.

## 1. Cooking Mistake Recovery Intent Classifier (`ml/artifacts/mistake_classifier.joblib`)
- **Task**: Classify free-text English and Hinglish cooking mishaps (e.g., *"namak zyada ho gaya"*, *"dahi phat gaya"*, *"dal jal gayi"*) into 10 actionable food-science rescue categories.
- **Architecture**: `FeatureUnion` combining Word TF-IDF `(1, 2)` and Character-WB TF-IDF `(3, 5)` followed by `CalibratedClassifierCV(LinearSVC(C=1.2, random_state=42), cv=3)`.
- **Dataset & Split**: 120 curated English + Hinglish utterances across 10 balanced classes, evaluated on a 75/25 stratified train/test split (`seed=42`).
- **Executed Metrics**:
  - **ML Test Accuracy**: `0.833` vs. Keyword Baseline `0.533`
  - **ML Test Macro-F1**: `0.823` vs. Keyword Baseline `0.517` (**`+0.306` Macro-F1 improvement**)
  - **Mean Calibrated Confidence**: `0.544`
  - **Training Time**: `55.0 ms`
- **Limitations**: Trained on 120 domain utterances; unseen regional dialects or multi-fault descriptions fall back safely to deterministic keyword matching and chef guidance.

## 2. Culinary Ingredient Function Classifier (`ml/artifacts/function_classifier.joblib`)
- **Task**: Predict the primary culinary role (`aromatic_seasoning`, `protein_binder`, `starch_structure`, `fat_emulsifier`, `acid_umami_sweet`, `produce_body`) of an ingredient to support function-preserving substitutions.
- **Architecture**: Char-WB TF-IDF `(1, 2)` + `CalibratedClassifierCV(LinearSVC(C=1.5, random_state=42), cv=3)`.
- **Dataset & Evaluation**: 59 canonical culinary ingredients across 6 functional classes, evaluated with 4-fold Stratified Cross-Validation (`seed=42`).
- **Executed Metrics**:
  - **4-Fold CV Macro-F1**: `0.747 ± 0.074`
- **Limitations**: Small curated vocabulary; unknown packaged or novel ingredients should be verified against `INGREDIENT_KB` before allergen-sensitive substitution.

## 3. Cooking Duration Estimator (`ml/artifacts/duration_regressor.joblib`)
- **Task**: Predict realistic total recipe preparation + cooking duration (minutes) from 6 engineered recipe complexity features (ingredient count, step count, difficulty encoding, slow-heat verb indicator, no-cook flag, calorie density).
- **Architecture**: `Ridge(alpha=1.0)` linear regression.
- **Dataset & Evaluation**: 40 canonical recipes, 75/25 train/test split (`seed=42`).
- **Executed Metrics**:
  - **Ridge Test MAE**: `6.74 min` vs. Mean Baseline `7.98 min` (**`15.5%` MAE reduction**)
  - **Ridge Test RMSE**: `7.75 min` vs. Mean Baseline `9.32 min`
- **Limitations**: Does not model individual chef knife speed or stovetop BTU variance.

## 4. Classical AI, Optimization & Vision Subsystems
- **Hybrid Recipe Recommender (`backend/ai/recommender.py`)**: TF-IDF Cosine Similarity + Knowledge-Graph Substitution Rescue + Online Rocchio Taste Learning. Evaluated across 15 personas (including Hinglish/Marathi queries): `Precision@5 = 0.967`, `Recall@5 = 0.967`, `NDCG@5 = 0.952`, `MRR = 1.0`, `median_latency_ms = 0.45 ms`.
- **Held-Karp Exact TSP + A\* Store Router (`backend/ai/astar_router.py`)**: Exact DP TSP for $\le 9$ stops + Manhattan-heuristic A\* vs. Dijkstra, BFS, and Greedy Best-First on a simulated 10×12 store grid: `122` optimal steps across 4 scenarios, `228` A\* nodes vs. `577` BFS nodes (**`60.5%` node reduction**).
- **Household CSP Meal Planner (`backend/ai/meal_planner_csp.py`)**: Backtracking + forward checking with strict hard/soft constraint separation and explicit infeasibility reporting (`5.63 ms` solve time, `343` backtracks pruned, `0` hard violations).
- **Parallel RCPSP Cooking Scheduler (`backend/ai/parallel_scheduler.py`)**: Critical-Path + Longest Remaining Path list scheduler coordinating 3 simultaneous dishes on 2 burners: `27.0 min` parallel makespan vs. `54.5 min` sequential (**`27.5 min` saved, `50.5%` efficiency gain, `0` resource conflicts**).
- **Multi-View HSV Vision Analyzer (`backend/ai/vision_analyzer.py`)**: Evaluates visible surface color, browning/oxidation ratios, and exposure/blur quality across 1–N views with interactive clarifying QA for complex gravies. **Scientific Limitation**: Photographs cannot verify microbiological safety, internal cooking temperature, or absence of hidden allergens.
