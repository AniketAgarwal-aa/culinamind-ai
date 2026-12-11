import React, { useState, useEffect } from 'react';
import { CalendarDays, Cpu, ShoppingCart, Sparkles, CheckCircle2, AlertTriangle } from 'lucide-react';
import { api } from '../api';

export default function MealPlanner({ pantryList, onExportGrocery, onNotify }) {
  const [calories, setCalories] = useState(1600);
  const [budget, setBudget] = useState(650);
  const [days, setDays] = useState(7);
  const [diet, setDiet] = useState('veg');
  const [householdDiets, setHouseholdDiets] = useState([]);
  const [dosha, setDosha] = useState('all');
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(false);

  const toggleHouseholdDiet = (d) => {
    setHouseholdDiets((prev) => (prev.includes(d) ? prev.filter((x) => x !== d) : [...prev, d]));
  };

  const solvePlan = async () => {
    setLoading(true);
    try {
      const res = await api.generateMealPlan({
        daily_calorie_target: Number(calories),
        daily_budget_inr: Number(budget),
        num_days: Number(days),
        diet_filter: diet,
        household_diets: householdDiets,
        ayurvedic_dosha: dosha,
        pantry_ingredients: pantryList.map((p) => p.name),
      });
      setPlan(res);
    } catch (e) {
      onNotify(`CSP Solver error: ${e.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    solvePlan();
  }, []);

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 shadow-sm border border-slate-200 dark:border-slate-800 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-lg font-bold font-editorial flex items-center gap-2">
              <CalendarDays className="w-5 h-5 text-emerald-500" />
              Household CSP Meal Planner & Zero-Waste Optimizer
            </h2>
            <p className="text-xs text-slate-500">
              Strict hard/soft Constraint Satisfaction solver with multi-member household diets, custom 1–14 day horizon & explicit infeasibility explanations
            </p>
          </div>
          <button
            onClick={solvePlan}
            disabled={loading}
            className="px-4 py-2 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-xs font-bold flex items-center gap-1.5"
          >
            <Sparkles className="w-4 h-4" /> {loading ? 'Solving CSP...' : `Solve ${days}-Day Plan`}
          </button>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
          <div>
            <label className="text-xs font-semibold text-slate-500 block mb-1">Daily Calorie Target</label>
            <input type="number" value={calories} onChange={(e) => setCalories(e.target.value)} className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
          </div>
          <div>
            <label className="text-xs font-semibold text-slate-500 block mb-1">Daily Budget Cap (₹)</label>
            <input type="number" value={budget} onChange={(e) => setBudget(e.target.value)} className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
          </div>
          <div>
            <label className="text-xs font-semibold text-slate-500 block mb-1">Plan Horizon ({days} days)</label>
            <input type="range" min={1} max={14} value={days} onChange={(e) => setDays(Number(e.target.value))} className="w-full mt-2 accent-emerald-600" />
          </div>
          <div>
            <label className="text-xs font-semibold text-slate-500 block mb-1">Primary Diet</label>
            <select value={diet} onChange={(e) => setDiet(e.target.value)} className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
              <option value="all">All</option>
              <option value="veg">Vegetarian</option>
              <option value="vegan">Vegan</option>
              <option value="jain">Jain</option>
              <option value="non-veg">Non-Veg</option>
              <option value="keto">Keto</option>
              <option value="diabetic-friendly">Diabetic-Friendly</option>
            </select>
          </div>
          <div>
            <label className="text-xs font-semibold text-slate-500 block mb-1">Ayurvedic Dosha</label>
            <select value={dosha} onChange={(e) => setDosha(e.target.value)} className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
              <option value="all">All Doshas</option>
              <option value="Vata">Vata</option>
              <option value="Pitta">Pitta</option>
              <option value="Kapha">Kapha</option>
            </select>
          </div>
        </div>

        {/* Multi-member Household Intersection */}
        <div className="flex flex-wrap items-center gap-2 text-xs pt-2 border-t border-slate-100 dark:border-slate-800">
          <span className="font-semibold text-slate-500">Additional Household Member Constraints (Hard Intersection):</span>
          {['jain', 'vegan', 'gluten-free', 'diabetic-friendly', 'high-protein'].map((hd) => (
            <button
              key={hd}
              onClick={() => toggleHouseholdDiet(hd)}
              className={`px-2.5 py-1 rounded-full font-semibold border transition ${
                householdDiets.includes(hd)
                  ? 'bg-emerald-700 text-white border-emerald-700'
                  : 'bg-slate-100 dark:bg-slate-800 border-slate-200 dark:border-slate-700'
              }`}
            >
              {householdDiets.includes(hd) ? '✓ ' : '+ '}{hd}
            </button>
          ))}
        </div>
      </div>

      {/* Explicit Infeasibility Explanation (Hard Constraint Guarantee) */}
      {plan && plan.feasible === false && (
        <div className="p-5 rounded-2xl bg-rose-50 dark:bg-rose-950/40 border border-rose-300 dark:border-rose-800 space-y-2 text-xs">
          <div className="font-bold text-sm text-rose-700 dark:text-rose-300 flex items-center gap-2">
            <AlertTriangle className="w-5 h-5" /> Hard Constraints Infeasible — Zero Silent Violations
          </div>
          <p className="text-rose-800 dark:text-rose-200">{plan.infeasibility_explanation}</p>
        </div>
      )}

      {plan && plan.feasible !== false && (
        <>
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
            {[
              { label: 'Solve Time', value: `${plan.solver_telemetry.solve_time_ms} ms` },
              { label: 'Calorie RMSE', value: `±${plan.solver_telemetry.calorie_target_rmse} kcal` },
              { label: 'Avg Protein/Day', value: `${plan.solver_telemetry.avg_daily_protein_g} g` },
              { label: 'Total Cost', value: `₹${plan.solver_telemetry.weekly_cost_inr}` },
              { label: 'Pantry Reuse', value: `${plan.solver_telemetry.pantry_utilization_pct}%` },
              { label: 'Pruned Branches', value: plan.solver_telemetry.backtracks_pruned },
            ].map((m) => (
              <div key={m.label} className="bg-white dark:bg-slate-900 rounded-xl p-3 border border-slate-200 dark:border-slate-800 text-center">
                <div className="text-lg font-extrabold text-emerald-600 dark:text-emerald-400">{m.value}</div>
                <div className="text-[11px] text-slate-500">{m.label}</div>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3.5">
            {plan.days.map((d) => (
              <div key={d.day} className="bg-white dark:bg-slate-900 rounded-2xl p-4 border border-slate-200 dark:border-slate-800 space-y-2.5">
                <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-2">
                  <span className="font-bold text-sm">{d.day}</span>
                  <span className="text-[11px] px-2 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300 font-semibold">
                    {d.daily_totals.calories} kcal • ₹{d.daily_totals.cost_inr}
                  </span>
                </div>
                {['Breakfast', 'Lunch', 'Dinner'].map((slot) => (
                  <div key={slot} className="p-2 rounded-xl bg-slate-50 dark:bg-slate-950 text-xs">
                    <div className="text-[10px] font-bold uppercase text-slate-400">{slot}</div>
                    <div className="font-semibold leading-snug">{d.meals[slot].name}</div>
                    <div className="text-[11px] text-slate-500 mt-0.5">
                      {d.meals[slot].cuisine} • {d.meals[slot].calories} kcal • {d.meals[slot].protein_g}g P
                    </div>
                  </div>
                ))}
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="font-bold text-sm flex items-center gap-2">
                  <ShoppingCart className="w-4 h-4 text-amber-500" />
                  Missing Groceries ({plan.weekly_grocery_list.length} items)
                </h3>
                <button
                  onClick={() => onExportGrocery(plan.weekly_grocery_list.map((g) => g.name))}
                  className="px-3 py-1.5 rounded-lg bg-amber-500 hover:bg-amber-600 text-white text-xs font-bold"
                >
                  Optimize in Route Lab →
                </button>
              </div>
              <div className="flex flex-wrap gap-1.5">
                {plan.weekly_grocery_list.slice(0, 18).map((g) => (
                  <span key={g.name} className="px-2.5 py-1 text-xs rounded-lg bg-slate-100 dark:bg-slate-800 capitalize">
                    {g.name} <span className="text-slate-400">(₹{g.est_price_inr})</span>
                  </span>
                ))}
              </div>
            </div>

            <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-2.5">
              <h3 className="font-bold text-sm flex items-center gap-2">
                <Cpu className="w-4 h-4 text-indigo-500" /> AI Batch Meal-Prep & Storage Tips
              </h3>
              <ul className="space-y-2 text-xs text-slate-600 dark:text-slate-300">
                {plan.batch_prep_tips.map((tip, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-500 shrink-0 mt-0.5" />
                    <span>{tip}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
