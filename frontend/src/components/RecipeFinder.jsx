import React, { useState, useEffect } from 'react';
import {
  Search, Mic, MicOff, Sparkles, Clock, Flame, IndianRupee,
  ChefHat, Youtube, Star, ShoppingCart, ArrowRightLeft, Users, Utensils, Info
} from 'lucide-react';
import { api } from '../api';

const QUICK_INGREDIENTS = [
  'tomato', 'paneer', 'spinach', 'moong dal', 'basmati rice', 'oats', 'banana',
  'chickpeas', 'tofu', 'eggs', 'chicken breast', 'broccoli', 'bell pepper',
  'avocado', 'quinoa', 'pasta', 'mushroom', 'coconut milk', 'lemon', 'cumin'
];

export default function RecipeFinder({
  pantryList,
  onStartCooking,
  onSendToGrocery,
  onNotify,
}) {
  const [selectedIngredients, setSelectedIngredients] = useState(['tomato', 'spinach', 'paneer', 'cumin']);
  const [customInput, setCustomInput] = useState('');
  const [query, setQuery] = useState('');
  const [dietFilter, setDietFilter] = useState('all');
  const [cuisine, setCuisine] = useState('all');
  const [dosha, setDosha] = useState('all');
  const [difficulty, setDifficulty] = useState('all');
  const [maxTime, setMaxTime] = useState('');
  const [excludeAllergens, setExcludeAllergens] = useState([]);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [listening, setListening] = useState(false);
  const [activeDetail, setActiveDetail] = useState(null);
  const [servings, setServings] = useState(2);
  const [scaledRecipe, setScaledRecipe] = useState(null);
  const [scaleMeta, setScaleMeta] = useState(null);
  const [lockedIngs, setLockedIngs] = useState([]);
  const [validationInfo, setValidationInfo] = useState(null);
  const [nutritionInfo, setNutritionInfo] = useState(null);
  const [adaptedInfo, setAdaptedInfo] = useState(null);

  const runSearch = async (overrideIngredients) => {
    setLoading(true);
    try {
      const res = await api.recommend({
        pantry_ingredients: overrideIngredients ?? selectedIngredients,
        query,
        diet_filter: dietFilter,
        cuisine,
        difficulty,
        max_time_min: maxTime ? Number(maxTime) : null,
        ayurvedic_dosha: dosha,
        exclude_allergens: excludeAllergens,
        top_k: 12,
      });
      setResults(res.results || []);
    } catch (e) {
      onNotify(`Search error: ${e.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runSearch();
  }, [dietFilter, cuisine, dosha, difficulty, excludeAllergens]);

  const toggleIngredient = (ing) => {
    const next = selectedIngredients.includes(ing)
      ? selectedIngredients.filter((x) => x !== ing)
      : [...selectedIngredients, ing];
    setSelectedIngredients(next);
  };

  const addCustomIngredient = (e) => {
    e.preventDefault();
    const cleaned = customInput.trim().toLowerCase();
    if (cleaned && !selectedIngredients.includes(cleaned)) {
      setSelectedIngredients([...selectedIngredients, cleaned]);
    }
    setCustomInput('');
  };

  const syncFromPantry = () => {
    const names = pantryList.map((p) => p.name.toLowerCase());
    setSelectedIngredients(names);
    runSearch(names);
    onNotify(`Synced ${names.length} items from your Pantry Inventory!`);
  };

  const startVoiceInput = () => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      onNotify('Web Speech API is not supported in this browser. Try Chrome or Edge.', 'error');
      return;
    }
    const rec = new SR();
    rec.lang = 'en-US';
    rec.onstart = () => setListening(true);
    rec.onend = () => setListening(false);
    rec.onresult = (evt) => {
      const transcript = evt.results[0][0].transcript;
      setQuery(transcript);
      const words = transcript.toLowerCase().split(/[\s,]+/);
      const matched = QUICK_INGREDIENTS.filter((q) => words.some((w) => q.includes(w) && w.length > 2));
      if (matched.length) {
        const merged = Array.from(new Set([...selectedIngredients, ...matched]));
        setSelectedIngredients(merged);
        runSearch(merged);
      } else {
        runSearch();
      }
      onNotify(`Voice heard: "${transcript}"`);
    };
    rec.start();
  };

  const openRecipeDetail = async (item) => {
    setActiveDetail(item);
    setServings(item.recipe.servings);
    setScaledRecipe(item.recipe);
    setScaleMeta(null);
    setLockedIngs([]);
    setAdaptedInfo(null);
    setValidationInfo(null);
    setNutritionInfo(null);
    try {
      const [val, nut] = await Promise.all([
        api.validateRecipe(item.recipe.id, {
          required_diet: dietFilter === 'all' ? null : dietFilter,
          forbidden_allergens: excludeAllergens,
        }),
        api.getNutrition(item.recipe.id),
      ]);
      setValidationInfo(val);
      setNutritionInfo(nut);
    } catch {
      // ignore optional enrichment failure
    }
  };

  const handleScaleChange = async (newServings, nextLocked = lockedIngs) => {
    setServings(newServings);
    if (!activeDetail) return;
    try {
      const data = await api.scaleRecipe(activeDetail.recipe.id, {
        target_servings: newServings,
        locked_ingredients: nextLocked,
      });
      setScaledRecipe(data);
      setScaleMeta(data);
    } catch {
      // fallback
    }
  };

  const toggleLockIngredient = (ingName) => {
    const next = lockedIngs.includes(ingName)
      ? lockedIngs.filter((x) => x !== ingName)
      : [...lockedIngs, ingName];
    setLockedIngs(next);
    handleScaleChange(servings, next);
  };

  const handleSaveVersion = async () => {
    if (!scaledRecipe) return;
    try {
      await api.saveVersion({
        recipe_id: scaledRecipe.id,
        label: `${scaledRecipe.name} (${servings} srv${lockedIngs.length ? ', locked' : ''})`,
        notes: scaleMeta?.scaling_notes?.join(' | ') || 'Saved from Recipe Studio',
        snapshot: scaledRecipe,
      });
      onNotify('Saved recipe adaptation to Version History!');
    } catch (e) {
      onNotify(e.message, 'error');
    }
  };

  const handleAdaptCuisine = async (target) => {
    if (!activeDetail) return;
    const data = await api.adaptRecipe(activeDetail.recipe.id, target);
    setAdaptedInfo(data);
  };

  const handleRate = async (recipeId, stars) => {
    try {
      const res = await api.submitFeedback({
        category: 'rating',
        recipe_id: recipeId,
        rating: stars,
        message: `Rated ${stars} stars from Recipe Finder`,
      });
      onNotify(`Rated ${stars}★ — Rocchio Online Taste Learner updated (${res.taste_vector_terms} flavor features)!`);
      runSearch();
    } catch (e) {
      onNotify(e.message, 'error');
    }
  };

  return (
    <div className="space-y-6">
      {/* Control Panel */}
      <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 shadow-sm border border-slate-200 dark:border-slate-800 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-bold flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-emerald-500" />
              Hybrid AI Pantry & Recipe Matcher
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Combines TF-IDF Cosine Similarity, Culinary Substitution Knowledge Graph & Online Rocchio Taste Learning
            </p>
          </div>
          <div className="flex gap-2">
            <button
              onClick={syncFromPantry}
              className="px-3 py-1.5 text-xs font-semibold rounded-lg bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800 hover:bg-emerald-100 transition"
            >
              Sync My Pantry ({pantryList.length})
            </button>
            <button
              onClick={startVoiceInput}
              className={`px-3 py-1.5 text-xs font-semibold rounded-lg flex items-center gap-1.5 border transition ${
                listening
                  ? 'bg-red-500 text-white border-red-600 animate-pulse'
                  : 'bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 border-slate-200 dark:border-slate-700 hover:bg-slate-200'
              }`}
            >
              {listening ? <MicOff className="w-3.5 h-3.5" /> : <Mic className="w-3.5 h-3.5" />}
              {listening ? 'Listening...' : 'Voice Input'}
            </button>
          </div>
        </div>

        {/* Search + Custom Ingredient */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <div className="flex gap-2">
            <div className="relative flex-1">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && runSearch()}
                placeholder="Search flavors, dishes, goals (e.g. creamy jain high-protein)..."
                className="w-full pl-9 pr-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 focus:ring-2 focus:ring-emerald-500 outline-none"
              />
            </div>
            <button
              onClick={() => runSearch()}
              className="px-4 py-2 text-sm font-semibold rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white transition"
            >
              Match
            </button>
          </div>

          <form onSubmit={addCustomIngredient} className="flex gap-2">
            <input
              value={customInput}
              onChange={(e) => setCustomInput(e.target.value)}
              placeholder="Add custom pantry ingredient (e.g. raw banana, cashews)..."
              className="flex-1 px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 focus:ring-2 focus:ring-emerald-500 outline-none"
            />
            <button
              type="submit"
              className="px-3 py-2 text-sm font-medium rounded-xl bg-slate-800 dark:bg-slate-700 text-white hover:bg-slate-700"
            >
              + Add
            </button>
          </form>
        </div>

        {/* Quick Ingredient Chips */}
        <div>
          <div className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">
            Active Pantry Ingredients ({selectedIngredients.length})
          </div>
          <div className="flex flex-wrap gap-1.5">
            {Array.from(new Set([...selectedIngredients, ...QUICK_INGREDIENTS])).map((ing) => {
              const active = selectedIngredients.includes(ing);
              return (
                <button
                  key={ing}
                  onClick={() => toggleIngredient(ing)}
                  className={`px-2.5 py-1 rounded-full text-xs font-medium transition border ${
                    active
                      ? 'bg-emerald-600 text-white border-emerald-600 shadow-sm'
                      : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 border-slate-200 dark:border-slate-700 hover:border-emerald-400'
                  }`}
                >
                  {active ? '✓ ' : '+ '}
                  {ing}
                </button>
              );
            })}
          </div>
        </div>

        {/* Multi-Dimensional Filters */}
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5 pt-2 border-t border-slate-100 dark:border-slate-800">
          <select value={dietFilter} onChange={(e) => setDietFilter(e.target.value)} className="px-2.5 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
            <option value="all">Diet: All Modes</option>
            <option value="veg">Vegetarian</option>
            <option value="vegan">Vegan</option>
            <option value="jain">Jain (No Onion/Garlic/Root)</option>
            <option value="non-onion-garlic">Non-Onion / Garlic</option>
            <option value="eggetarian">Eggetarian</option>
            <option value="non-veg">Non-Veg</option>
            <option value="keto">Keto / Low-Carb</option>
            <option value="gluten-free">Gluten-Free</option>
            <option value="diabetic-friendly">Diabetic-Friendly</option>
            <option value="heart-healthy">Heart-Healthy</option>
            <option value="high-protein">High-Protein</option>
            <option value="quick">Quick (&lt;20 min)</option>
            <option value="budget-friendly">Budget-Friendly</option>
          </select>

          <select value={cuisine} onChange={(e) => setCuisine(e.target.value)} className="px-2.5 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
            <option value="all">Cuisine: All</option>
            <option value="Indian">Indian</option>
            <option value="Italian">Italian</option>
            <option value="Mediterranean">Mediterranean</option>
            <option value="Pan-Asian">Pan-Asian</option>
            <option value="Mexican">Mexican</option>
            <option value="American">American</option>
          </select>

          <select value={dosha} onChange={(e) => setDosha(e.target.value)} className="px-2.5 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
            <option value="all">Ayurveda: All Doshas</option>
            <option value="Vata">Balances Vata</option>
            <option value="Pitta">Balances Pitta</option>
            <option value="Kapha">Balances Kapha</option>
          </select>

          <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)} className="px-2.5 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
            <option value="all">Level: Any</option>
            <option value="Beginner">Beginner</option>
            <option value="Intermediate">Intermediate</option>
            <option value="Expert">Expert</option>
          </select>

          <input
            type="number"
            value={maxTime}
            onChange={(e) => setMaxTime(e.target.value)}
            placeholder="Max Time (min)"
            className="px-2.5 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950"
          />

          <select
            value={excludeAllergens[0] || ''}
            onChange={(e) => setExcludeAllergens(e.target.value ? [e.target.value] : [])}
            className="px-2.5 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950"
          >
            <option value="">Exclude Allergen: None</option>
            <option value="dairy">No Dairy</option>
            <option value="gluten">No Gluten</option>
            <option value="peanuts">No Peanuts</option>
            <option value="tree_nuts">No Tree Nuts</option>
            <option value="soy">No Soy</option>
            <option value="egg">No Egg</option>
            <option value="fish">No Fish</option>
          </select>
        </div>
      </div>

      {/* Results Grid */}
      {loading ? (
        <div className="text-center py-12 text-slate-500">Computing TF-IDF & Substitution Graph scores...</div>
      ) : results.length === 0 ? (
        <div className="text-center py-12 bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800">
          <p className="text-slate-500">No recipes matched those strict filters. Try relaxing one dietary or allergen filter.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {results.map((item) => {
            const { recipe: r, ai_score, xai_breakdown: xai } = item;
            return (
              <div
                key={r.id}
                className="bg-white dark:bg-slate-900 rounded-2xl p-4 shadow-sm border border-slate-200 dark:border-slate-800 flex flex-col justify-between hover:border-emerald-400 transition"
              >
                <div className="space-y-3">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <div className="flex flex-wrap gap-1 mb-1">
                        <span className="px-2 py-0.5 text-[10px] font-bold uppercase rounded-md bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300">
                          {r.cuisine}
                        </span>
                        <span className="px-2 py-0.5 text-[10px] font-bold uppercase rounded-md bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300">
                          {r.diet_type}
                        </span>
                        {r.ayurvedic_dosha.map((d) => (
                          <span key={d} className="px-1.5 py-0.5 text-[10px] rounded-md bg-amber-50 dark:bg-amber-950/60 text-amber-700 dark:text-amber-300">
                            {d}
                          </span>
                        ))}
                      </div>
                      <h3 className="font-bold text-base leading-snug">{r.name}</h3>
                    </div>
                    <div className="shrink-0 text-right">
                      <div className="px-2.5 py-1 rounded-xl bg-emerald-600 text-white text-xs font-extrabold">
                        {ai_score}% AI
                      </div>
                      <div className="text-[10px] text-slate-400 mt-0.5">{r.difficulty}</div>
                    </div>
                  </div>

                  {/* Macros & Meta */}
                  <div className="grid grid-cols-4 gap-1.5 text-center bg-slate-50 dark:bg-slate-950 p-2 rounded-xl text-[11px]">
                    <div>
                      <div className="font-bold flex items-center justify-center gap-0.5"><Clock className="w-3 h-3 text-sky-500" />{r.prep_time_min + r.cook_time_min}m</div>
                      <div className="text-slate-400 text-[10px]">Time</div>
                    </div>
                    <div>
                      <div className="font-bold flex items-center justify-center gap-0.5"><Flame className="w-3 h-3 text-orange-500" />{r.calories}</div>
                      <div className="text-slate-400 text-[10px]">kcal</div>
                    </div>
                    <div>
                      <div className="font-bold text-emerald-600 dark:text-emerald-400">{r.protein_g}g</div>
                      <div className="text-slate-400 text-[10px]">Protein</div>
                    </div>
                    <div>
                      <div className="font-bold flex items-center justify-center"><IndianRupee className="w-3 h-3" />{r.estimated_cost_inr}</div>
                      <div className="text-slate-400 text-[10px]">Est. Cost</div>
                    </div>
                  </div>

                  {/* XAI Attribution */}
                  <div className="p-2.5 rounded-xl bg-indigo-50/60 dark:bg-indigo-950/30 border border-indigo-100 dark:border-indigo-900/50 text-xs space-y-1">
                    <div className="font-semibold text-indigo-700 dark:text-indigo-300 flex items-center gap-1">
                      <Info className="w-3.5 h-3.5" /> Explainable AI Match
                    </div>
                    <div className="text-slate-600 dark:text-slate-300 text-[11px]">{xai.explanation}</div>
                    {xai.smart_substitutions.length > 0 && (
                      <div className="text-[11px] text-amber-700 dark:text-amber-300 pt-1">
                        <strong>Smart Swap:</strong> Use <em>{xai.smart_substitutions[0].substitute}</em> for <em>{xai.smart_substitutions[0].missing}</em> ({xai.smart_substitutions[0].ratio})
                      </div>
                    )}
                    {xai.missing_ingredients.length > 0 && (
                      <div className="text-[11px] text-rose-600 dark:text-rose-400">
                        Missing ({xai.missing_ingredients.length}): {xai.missing_ingredients.slice(0, 4).join(', ')}
                      </div>
                    )}
                  </div>
                </div>

                {/* Action Row */}
                <div className="mt-4 pt-3 border-t border-slate-100 dark:border-slate-800 flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-0.5" title="Rate to train online Rocchio taste model">
                    {[1, 2, 3, 4, 5].map((s) => (
                      <button key={s} onClick={() => handleRate(r.id, s)} className="text-amber-400 hover:scale-125 transition">
                        <Star className={`w-3.5 h-3.5 ${s <= Math.round(r.rating) ? 'fill-amber-400' : ''}`} />
                      </button>
                    ))}
                    <span className="text-[11px] text-slate-500 ml-1">{r.rating}</span>
                  </div>
                  <div className="flex gap-1.5">
                    {xai.missing_ingredients.length > 0 && (
                      <button
                        onClick={() => onSendToGrocery(xai.missing_ingredients)}
                        className="px-2.5 py-1.5 text-xs font-medium rounded-lg bg-amber-100 dark:bg-amber-950 text-amber-800 dark:text-amber-200 hover:bg-amber-200 flex items-center gap-1"
                        title="Send missing ingredients to Smart Grocery & A* Router"
                      >
                        <ShoppingCart className="w-3.5 h-3.5" /> Shop
                      </button>
                    )}
                    <button
                      onClick={() => openRecipeDetail(item)}
                      className="px-2.5 py-1.5 text-xs font-semibold rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700"
                    >
                      Details
                    </button>
                    <button
                      onClick={() => onStartCooking(r)}
                      className="px-3 py-1.5 text-xs font-semibold rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white flex items-center gap-1"
                    >
                      <ChefHat className="w-3.5 h-3.5" /> Cook
                    </button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Recipe Detail Modal (Scaling, Cuisine Adaptation, Plating, Utensils, YouTube) */}
      {activeDetail && scaledRecipe && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white dark:bg-slate-900 rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto p-6 shadow-2xl border border-slate-200 dark:border-slate-700 space-y-5">
            <div className="flex items-start justify-between gap-4">
              <div>
                <h3 className="text-xl font-bold">{scaledRecipe.name}</h3>
                <p className="text-xs text-slate-500">
                  {scaledRecipe.cuisine} • {scaledRecipe.difficulty} • {scaledRecipe.calories} kcal • {scaledRecipe.protein_g}g protein • ₹{scaledRecipe.estimated_cost_inr}
                </p>
              </div>
              <button onClick={() => setActiveDetail(null)} className="px-3 py-1 rounded-lg bg-slate-100 dark:bg-slate-800 text-sm font-semibold">
                Close
              </button>
            </div>

            {/* Deterministic Validator & IFCT/USDA Nutrition Provenance */}
            {(validationInfo || nutritionInfo) && (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                {validationInfo && (
                  <div className={`p-3 rounded-xl border ${validationInfo.valid ? 'bg-emerald-50 dark:bg-emerald-950/40 border-emerald-200 dark:border-emerald-800' : 'bg-rose-50 dark:bg-rose-950/40 border-rose-300 dark:border-rose-800'}`}>
                    <div className="font-bold mb-1">
                      Deterministic Validator: {validationInfo.valid ? '✓ Passed All Checks' : '⚠ Issues Detected'}
                    </div>
                    {validationInfo.errors?.length > 0 ? (
                      <ul className="list-disc pl-4 space-y-0.5 text-rose-700 dark:text-rose-300">
                        {validationInfo.errors.map((iss, i) => <li key={i}>{iss}</li>)}
                      </ul>
                    ) : (
                      <div className="text-emerald-700 dark:text-emerald-300">Zero dietary, allergen, or IR DAG consistency violations.</div>
                    )}
                  </div>
                )}
                {nutritionInfo && (
                  <div className="p-3 rounded-xl bg-sky-50 dark:bg-sky-950/40 border border-sky-200 dark:border-sky-800">
                    <div className="font-bold text-sky-800 dark:text-sky-200 mb-1">
                      IFCT/USDA Deterministic Nutrition (±{nutritionInfo.uncertainty_band_pct}%)
                    </div>
                    <div>
                      {nutritionInfo.per_serving.kcal} kcal • {nutritionInfo.per_serving.protein_g}g P • {nutritionInfo.per_serving.carbs_g}g C • {nutritionInfo.per_serving.fat_g}g F • {nutritionInfo.per_serving.sodium_mg}mg Na
                    </div>
                    <div className="text-[10px] text-slate-500 mt-0.5">
                      DB coverage: {nutritionInfo.ingredient_coverage_pct}% matched ({nutritionInfo.provenance_sources?.join(', ')})
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Dynamic Non-Linear Scaling + Cuisine Adaptation */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl">
              <div>
                <label className="text-xs font-semibold flex items-center gap-1.5 mb-1.5">
                  <Users className="w-4 h-4 text-emerald-500" /> Non-Linear Culinary Scaling: {servings} servings
                </label>
                <input
                  type="range"
                  min={1}
                  max={10}
                  value={servings}
                  onChange={(e) => handleScaleChange(Number(e.target.value))}
                  className="w-full accent-emerald-600"
                />
                {scaleMeta?.scaling_notes?.length > 0 && (
                  <div className="text-[10px] text-emerald-700 dark:text-emerald-300 mt-1">
                    {scaleMeta.scaling_notes[0]}
                  </div>
                )}
              </div>
              <div>
                <label className="text-xs font-semibold flex items-center gap-1.5 mb-1.5">
                  <ArrowRightLeft className="w-4 h-4 text-indigo-500" /> Multi-Cuisine Fusion Adaptation
                </label>
                <div className="flex flex-wrap gap-1">
                  {['Indian', 'Italian', 'Mexican', 'Pan-Asian', 'Mediterranean'].map((c) => (
                    <button
                      key={c}
                      onClick={() => handleAdaptCuisine(c)}
                      className="px-2 py-1 text-[11px] rounded-md bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 hover:border-indigo-500"
                    >
                      {c}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {adaptedInfo && (
              <div className="p-3 rounded-xl bg-indigo-50 dark:bg-indigo-950/50 border border-indigo-200 dark:border-indigo-800 text-xs space-y-1">
                <div className="font-bold text-indigo-700 dark:text-indigo-300">{adaptedInfo.adapted_name}</div>
                <p>{adaptedInfo.adaptation_note}</p>
              </div>
            )}

            {/* Ingredients (with Lock toggle) & Utensils */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <h4 className="font-bold text-sm mb-2">Scaled Ingredients ({servings} servings — click to lock)</h4>
                <ul className="space-y-1 text-xs">
                  {scaledRecipe.ingredients.map((ing, idx) => {
                    const isLocked = lockedIngs.includes(ing.name);
                    return (
                      <li key={idx} className="flex justify-between items-center py-1 border-b border-slate-100 dark:border-slate-800">
                        <button
                          type="button"
                          onClick={() => toggleLockIngredient(ing.name)}
                          className={`capitalize font-medium text-left hover:text-emerald-600 ${isLocked ? 'text-amber-600 font-bold' : ''}`}
                          title="Click to lock this ingredient quantity during scaling"
                        >
                          {isLocked ? '🔒 ' : ''}{ing.name}
                        </button>
                        <span className="text-slate-500">{ing.qty} {ing.unit}</span>
                      </li>
                    );
                  })}
                </ul>
              </div>
              <div className="space-y-3">
                <div>
                  <h4 className="font-bold text-sm mb-1 flex items-center gap-1.5"><Utensils className="w-4 h-4 text-emerald-500" /> Required Utensils</h4>
                  <div className="flex flex-wrap gap-1.5">
                    {scaledRecipe.utensils.map((u) => (
                      <span key={u} className="px-2 py-1 text-xs rounded-md bg-slate-100 dark:bg-slate-800">{u}</span>
                    ))}
                  </div>
                </div>
                <div className="p-3 rounded-xl bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-900 text-xs">
                  <div className="font-bold text-amber-800 dark:text-amber-300 mb-0.5">Chef Plating Guide</div>
                  <p>{scaledRecipe.plating_guide}</p>
                </div>
                <a
                  href={`https://www.youtube.com/results?search_query=${encodeURIComponent(scaledRecipe.youtube_query)}`}
                  target="_blank"
                  rel="noreferrer"
                  className="w-full py-2 px-3 rounded-xl bg-red-600 hover:bg-red-700 text-white text-xs font-semibold flex items-center justify-center gap-2"
                >
                  <Youtube className="w-4 h-4" /> Watch YouTube Cooking Tutorial
                </a>
              </div>
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                onClick={handleSaveVersion}
                className="px-4 py-2.5 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 text-xs font-bold"
              >
                Save Version
              </button>
              <button
                onClick={() => {
                  const r = scaledRecipe;
                  setActiveDetail(null);
                  onStartCooking(r);
                }}
                className="px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-bold flex items-center gap-2"
              >
                <ChefHat className="w-4 h-4" /> Launch Hands-Free Cooking Mode
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
