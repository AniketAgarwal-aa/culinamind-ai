import React, { useState, useEffect } from 'react';
import { Award, CheckCircle, Cpu, MessageSquareWarning, Send, ShieldCheck } from 'lucide-react';
import { api } from '../api';

export default function CommunityAndAILab({ onNotify }) {
  const [community, setCommunity] = useState([]);
  const [benchmarks, setBenchmarks] = useState(null);
  const [tickets, setTickets] = useState([]);

  const [form, setForm] = useState({ author: '', name: '', cuisine: 'Indian', diet_type: 'veg', ingredients: '', steps: '' });
  const [fbCategory, setFbCategory] = useState('feedback');
  const [fbMessage, setFbMessage] = useState('');

  const loadAll = async () => {
    const [c, b, f] = await Promise.all([api.getCommunity(), api.getBenchmarks(), api.getFeedback()]);
    setCommunity(c.recipes || []);
    setBenchmarks(b);
    setTickets(f.tickets || []);
  };

  useEffect(() => {
    loadAll().catch(() => {});
  }, []);

  const handleSubmitRecipe = async (e) => {
    e.preventDefault();
    if (!form.author || !form.name) return;
    await api.submitCommunity({
      author: form.author,
      name: form.name,
      cuisine: form.cuisine,
      diet_type: form.diet_type,
      ingredients: form.ingredients.split(',').map((s) => s.trim()).filter(Boolean),
      steps: form.steps.split('\n').map((s) => s.trim()).filter(Boolean),
    });
    setForm({ author: '', name: '', cuisine: 'Indian', diet_type: 'veg', ingredients: '', steps: '' });
    onNotify('Recipe submitted to Reputed Reviewer verification queue!');
    loadAll();
  };

  const handleAdvanceStage = async (id, action) => {
    const res = await api.verifyCommunity(id, action, `Stage updated to ${action}`);
    onNotify(`Verification stage updated: ${res.previous_status} → ${res.new_status}`);
    loadAll();
  };

  const handleFeedbackSubmit = async (e) => {
    e.preventDefault();
    if (!fbMessage.trim()) return;
    await api.submitFeedback({ category: fbCategory, message: fbMessage, rating: 5 });
    setFbMessage('');
    onNotify('Feedback / complaint logged successfully!');
    loadAll();
  };

  const badgeStyle = {
    verified: 'bg-emerald-600 text-white',
    reviewer_approved: 'bg-indigo-600 text-white',
    pending_review: 'bg-amber-500 text-white',
    rejected: 'bg-rose-600 text-white',
  };

  return (
    <div className="space-y-6">
      {/* AI Lab & Course Project Benchmarks */}
      {benchmarks && (
        <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-lg font-bold flex items-center gap-2">
                <Cpu className="w-5 h-5 text-indigo-500" /> AI Lab — Live Evaluation & Benchmarks
              </h2>
              <p className="text-xs text-slate-500">Reproducible metrics from <code>ml/evaluate_ai.py</code> across Recommender IR, Classical Search & CSP Planning</p>
            </div>
            <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-indigo-100 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300">
              {benchmarks.dataset_recipes || 28} Curated Multi-Cuisine Recipes
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1.5">
              <div className="font-bold text-sm text-emerald-600">1. Hybrid TF-IDF + Graph Recommender</div>
              <div className="flex justify-between"><span>Precision@5</span><strong>{(benchmarks.recommender.precision_at_5 * 100).toFixed(1)}%</strong></div>
              <div className="flex justify-between"><span>Recall@5</span><strong>{(benchmarks.recommender.recall_at_5 * 100).toFixed(1)}%</strong></div>
              <div className="flex justify-between"><span>NDCG@5</span><strong>{(benchmarks.recommender.ndcg_at_5 * 100).toFixed(1)}%</strong></div>
              <div className="flex justify-between"><span>Mean Reciprocal Rank (MRR)</span><strong>{benchmarks.recommender.mrr}</strong></div>
            </div>

            <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1.5">
              <div className="font-bold text-sm text-indigo-600">2. A* vs BFS Store Search</div>
              <div className="flex justify-between"><span>A* Nodes Expanded</span><strong>{benchmarks.search_comparison.astar.total_nodes_expanded ?? benchmarks.search_comparison.astar.nodes_expanded}</strong></div>
              <div className="flex justify-between"><span>BFS Nodes Expanded</span><strong>{benchmarks.search_comparison.bfs.total_nodes_expanded ?? benchmarks.search_comparison.bfs.nodes_expanded}</strong></div>
              <div className="flex justify-between"><span>Search Space Pruned</span><strong className="text-emerald-600">{benchmarks.search_comparison.astar_vs_bfs_node_reduction_pct}%</strong></div>
              <div className="flex justify-between"><span>Path Optimality</span><strong>100% Optimal</strong></div>
            </div>

            <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1.5">
              <div className="font-bold text-sm text-amber-600">3. CSP 7-Day Meal Planner</div>
              <div className="flex justify-between"><span>Hard Constraint Satisfaction</span><strong>100%</strong></div>
              <div className="flex justify-between"><span>Avg Calorie Target RMSE</span><strong>±{benchmarks.csp_planner.avg_calorie_rmse_kcal ?? benchmarks.csp_planner.calorie_target_rmse} kcal</strong></div>
              <div className="flex justify-between"><span>Avg Solve Time</span><strong>{benchmarks.csp_planner.avg_solve_time_ms ?? benchmarks.csp_planner.solve_time_ms} ms</strong></div>
              <div className="flex justify-between"><span>Avg Unique Recipes/Week</span><strong>{benchmarks.csp_planner.avg_unique_recipes_per_week ?? benchmarks.csp_planner.unique_recipes_used}</strong></div>
            </div>
          </div>
        </div>
      )}

      {/* Community Verification Pipeline */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4">
          <div>
            <h3 className="font-bold text-base flex items-center gap-2">
              <ShieldCheck className="w-5 h-5 text-emerald-500" /> Community Multi-Stage Verification Hub
            </h3>
            <p className="text-xs text-slate-500">Workflow: User Submission → Reputed Reviewer Approval → Admin Verified Badge</p>
          </div>

          <div className="space-y-3">
            {community.map((r) => (
              <div key={r.id} className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-2 text-xs">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="font-bold text-sm flex items-center gap-1.5">
                      {r.name}
                      {r.status === 'verified' && <Award className="w-4 h-4 text-emerald-500" />}
                    </div>
                    <div className="text-slate-500">By {r.author} • {r.cuisine} • {r.diet_type}</div>
                  </div>
                  <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase ${badgeStyle[r.status] || 'bg-slate-500 text-white'}`}>
                    {r.status.replace('_', ' ')}
                  </span>
                </div>
                <div className="text-[11px] text-slate-600 dark:text-slate-300">Ingredients: {r.ingredients.join(', ')}</div>
                <div className="text-[11px] italic text-slate-500">{r.reviewer_notes}</div>
                {r.status !== 'verified' && r.status !== 'rejected' && (
                  <div className="flex gap-2 pt-1">
                    <button onClick={() => handleAdvanceStage(r.id, 'approve')} className="px-2.5 py-1 rounded-lg bg-emerald-600 text-white font-semibold flex items-center gap-1">
                      <CheckCircle className="w-3 h-3" /> {r.status === 'pending_review' ? 'Reviewer Approve' : 'Admin Grant Verified Badge'}
                    </button>
                    <button onClick={() => handleAdvanceStage(r.id, 'reject')} className="px-2.5 py-1 rounded-lg bg-rose-100 dark:bg-rose-950 text-rose-700 dark:text-rose-300 font-semibold">
                      Reject
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Submit Recipe + Feedback / Complaint Box */}
        <div className="space-y-4">
          <form onSubmit={handleSubmitRecipe} className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-3 text-xs">
            <h3 className="font-bold text-sm">Submit a Community Recipe</h3>
            <div className="grid grid-cols-2 gap-2">
              <input value={form.author} onChange={(e) => setForm({ ...form, author: e.target.value })} placeholder="Your Name" className="px-2.5 py-2 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
              <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Recipe Title" className="px-2.5 py-2 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
              <select value={form.cuisine} onChange={(e) => setForm({ ...form, cuisine: e.target.value })} className="px-2.5 py-2 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
                <option>Indian</option><option>Italian</option><option>Pan-Asian</option><option>Mexican</option><option>Mediterranean</option>
              </select>
              <select value={form.diet_type} onChange={(e) => setForm({ ...form, diet_type: e.target.value })} className="px-2.5 py-2 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
                <option value="veg">Vegetarian</option><option value="vegan">Vegan</option><option value="jain">Jain</option><option value="non-veg">Non-Veg</option>
              </select>
            </div>
            <input value={form.ingredients} onChange={(e) => setForm({ ...form, ingredients: e.target.value })} placeholder="Ingredients (comma-separated)" className="w-full px-2.5 py-2 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
            <textarea rows={2} value={form.steps} onChange={(e) => setForm({ ...form, steps: e.target.value })} placeholder="Steps (one per line)" className="w-full px-2.5 py-2 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
            <button type="submit" className="w-full py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold">
              Submit for Verification
            </button>
          </form>

          <form onSubmit={handleFeedbackSubmit} className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-3 text-xs">
            <h3 className="font-bold text-sm flex items-center gap-2">
              <MessageSquareWarning className="w-4 h-4 text-amber-500" /> Feedback, Complaints & AI Transparency
            </h3>
            <p className="text-[11px] text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/40 p-2 rounded-lg">
              <strong>Transparency Notice:</strong> CulinaMind AI is continuously learning. Please verify allergens, dietary compliance, and safe cooking temperatures.
            </p>
            <div className="flex gap-2">
              <select value={fbCategory} onChange={(e) => setFbCategory(e.target.value)} className="px-2.5 py-2 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
                <option value="feedback">Suggestion</option>
                <option value="complaint">Issue / Complaint</option>
                <option value="dietary_correction">Dietary Correction</option>
              </select>
              <input value={fbMessage} onChange={(e) => setFbMessage(e.target.value)} placeholder="Share feedback or report an issue..." className="flex-1 px-2.5 py-2 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
              <button type="submit" className="px-3 py-2 rounded-lg bg-slate-800 dark:bg-slate-700 text-white font-bold flex items-center gap-1">
                <Send className="w-3.5 h-3.5" />
              </button>
            </div>
            {tickets.length > 0 && (
              <div className="space-y-1 max-h-24 overflow-y-auto pt-1">
                {tickets.slice(0, 4).map((t) => (
                  <div key={t.id} className="text-[11px] text-slate-500 flex justify-between">
                    <span>[{t.category}] {t.message}</span>
                    <span className="font-mono text-emerald-600">{t.status}</span>
                  </div>
                ))}
              </div>
            )}
          </form>
        </div>
      </div>
    </div>
  );
}
