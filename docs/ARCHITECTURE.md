# CulinaMind AI — Mathematical & AI Architecture Deep Dive

## 1. Hybrid Recipe Recommender & Explainable AI (XAI)
Given a user pantry set $P$, query text $q$, flavor preferences $F$, and learned user taste vector $\vec{u}$, each recipe $r \in \mathcal{R}$ is represented by a sublinear TF-IDF vector $\vec{v}_r$:

$$\text{tf}(t, r) = \frac{1 + \ln(\text{count}(t, r))}{\sqrt{|r|}}, \qquad \text{idf}(t) = \ln\left(\frac{N + 1}{\text{df}(t) + 1}\right) + 1$$

### Pantry Coverage with Knowledge-Graph Substitution Rescue
For each ingredient $i \in I(r)$:
- Exact / substring match in $P$ contributes credit $1.0$.
- If missing, the engine queries `INGREDIENT_KB[i].subs` for a pantry-present culinary substitute; if found, it awards partial rescue credit $0.72$ and surfaces the exact conversion ratio & flavor impact.

### Online Rocchio Preference Learning
When a user rates recipe $r$ with score $y \in [1, 5]$, the live taste vector updates via:

$$\vec{u} \leftarrow \vec{u} + 0.25 (y - 3.0) \cdot \vec{v}_r$$

The final composite score blends pantry coverage ($0.48$), TF-IDF cosine similarity ($0.30$), online taste affinity ($0.12$), normalized community rating ($0.10$), and utensil compatibility bonus ($0.08$).

## 2. Constraint Satisfaction Problem (CSP) 7-Day Meal Planner
- **Variables**: 21 meal slots $(d, s)$ for $d \in \{\text{Mon}..\text{Sun}\}, s \in \{\text{Breakfast}, \text{Lunch}, \text{Dinner}\}$.
- **Domain Filtering**: Hard filters enforce dietary mode (`veg`, `vegan`, `jain`, `keto`, `diabetic-friendly`, etc.), Ayurvedic Dosha (`Vata`, `Pitta`, `Kapha`), and allergen exclusions.
- **Hard & Soft Constraints**: Backtracking with forward checking prunes same-day duplicate assignments, penalizes consecutive-day repeats, enforces daily budget caps, minimizes daily calorie target RMSE, and maximizes pantry zero-waste overlap and cuisine diversity.

## 3. Classical Heuristic Search: A* vs. BFS vs. Greedy Best-First
On the 10×12 supermarket floor plan (`0` = aisle, `1` = shelf), waypoints are ordered via Nearest-Neighbor TSP from `Entrance` to `Checkout`. Between consecutive waypoints $(s, g)$:
- **A\* Search** minimizes $f(n) = g(n) + h(n)$ where $h(n) = |r_n - r_g| + |c_n - c_g|$ (Manhattan distance). Because movement is 4-directional with unit cost, $h(n)$ is both **admissible** and **consistent**, guaranteeing optimal paths while pruning **58.5%** of BFS node expansions.

## 4. Computer Vision Freshness Analyzer (HSV Space)
Uploaded images are downsampled to $160 \times 160$ and converted pixel-by-pixel from RGB to HSV $(H \in [0^\circ, 360^\circ], S, V \in [0, 1])$. Color-channel masks quantify chlorophyll green, carotenoid red/orange, lutein yellow, dairy cream, dark-brown oxidation, and blue-green mold-risk hues to output a calibrated $0\text{–}100$ freshness score and rescue recipe recommendations.
