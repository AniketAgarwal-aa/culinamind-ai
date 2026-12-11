const API_BASE = import.meta.env.VITE_API_BASE || '';

async function request(path, options = {}) {
  const token = localStorage.getItem('culinamind_token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(errText || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  health: () => request('/api/health'),
  meta: () => request('/api/meta'),

  // Auth & Privacy
  register: (payload) => request('/api/auth/register', { method: 'POST', body: JSON.stringify(payload) }),
  login: (payload) => request('/api/auth/login', { method: 'POST', body: JSON.stringify(payload) }),
  exportPrivacyData: () => request('/api/privacy/export'),
  deletePrivacyData: () => request('/api/privacy/delete', { method: 'DELETE' }),

  // Recipe Discovery & Culinary Engineering
  recommend: (payload) => request('/api/recipes/recommend', { method: 'POST', body: JSON.stringify(payload) }),
  getRecipe: (id, servings) => request(`/api/recipes/${id}${servings ? `?servings=${servings}` : ''}`),
  adaptRecipe: (id, target) => request(`/api/recipes/${id}/adapt?target_cuisine=${encodeURIComponent(target)}`),
  compileRecipe: (id) => request(`/api/recipes/${id}/compile`),
  validateRecipe: (id, payload) => request(`/api/recipes/${id}/validate`, { method: 'POST', body: JSON.stringify(payload) }),
  scaleRecipe: (id, payload) => request(`/api/recipes/${id}/scale`, { method: 'POST', body: JSON.stringify(payload) }),
  getNutrition: (id) => request(`/api/recipes/${id}/nutrition`),

  // Parallel RCPSP Cooking Scheduler
  scheduleParallel: (payload) => request('/api/cooking/schedule-parallel', { method: 'POST', body: JSON.stringify(payload) }),

  // Meal Planning & Store Routing
  generateMealPlan: (payload) => request('/api/meal-plan/generate', { method: 'POST', body: JSON.stringify(payload) }),
  smartGrocery: (missing) => request('/api/grocery/smart-list', { method: 'POST', body: JSON.stringify({ missing_ingredients: missing }) }),
  optimizeRoute: (categories) => request('/api/grocery/optimize-route', { method: 'POST', body: JSON.stringify({ categories }) }),
  scanBarcode: (code) => request(`/api/barcode/${encodeURIComponent(code)}`),

  // Vision (Single & Multi-View + Clarifying QA)
  analyzeImage: async (file) => {
    const fd = new FormData();
    fd.append('file', file);
    const res = await fetch(`${API_BASE}/api/vision/analyze`, { method: 'POST', body: fd });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },
  analyzeMultiview: async (files, texture = '', isDairy = '') => {
    const fd = new FormData();
    files.forEach((f) => fd.append('files', f));
    if (texture) fd.append('texture', texture);
    if (isDairy) fd.append('is_dairy', isDairy);
    const res = await fetch(`${API_BASE}/api/vision/analyze-multiview`, { method: 'POST', body: fd });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },

  // Optional PiattoAI Interoperability Contract (piattoai.v1)
  ingestPiattoAI: (payload) => request('/api/integrations/piattoai/ingest', { method: 'POST', body: JSON.stringify(payload) }),

  // AI Chef, Mistake Fixer, Knowledge Graph & Substitutions
  chatChef: (payload) => request('/api/assistant/chat', { method: 'POST', body: JSON.stringify(payload) }),
  fixMistake: (problem) => request('/api/assistant/fix-mistake', { method: 'POST', body: JSON.stringify({ problem }) }),
  substitutions: (ingredient, dietMode) =>
    request(`/api/substitutions/${encodeURIComponent(ingredient)}${dietMode ? `?diet_mode=${encodeURIComponent(dietMode)}` : ''}`),
  contextualSubstitutions: (ingredient, dietMode = 'all', context = 'general') =>
    request(`/api/substitutions/contextual?ingredient=${encodeURIComponent(ingredient)}&diet_mode=${encodeURIComponent(dietMode)}&context=${encodeURIComponent(context)}`),
  getKnowledgeGraph: () => request('/api/knowledge-graph'),

  // Pantry & Idempotent Reconciliation
  getPantry: () => request('/api/pantry'),
  addPantry: (item) => request('/api/pantry', { method: 'POST', body: JSON.stringify(item) }),
  deletePantry: (id) => request(`/api/pantry/${id}`, { method: 'DELETE' }),
  reconcilePantry: (payload) => request('/api/pantry/reconcile', { method: 'POST', body: JSON.stringify(payload) }),

  // Recipe Version History & Culinary Science Experiments
  getVersions: (recipeId) => request(`/api/versions${recipeId ? `?recipe_id=${encodeURIComponent(recipeId)}` : ''}`),
  saveVersion: (payload) => request('/api/versions', { method: 'POST', body: JSON.stringify(payload) }),
  getExperiments: () => request('/api/experiments'),
  saveExperiment: (payload) => request('/api/experiments', { method: 'POST', body: JSON.stringify(payload) }),

  // Community, Feedback, NGOs & Benchmarks
  getCommunity: () => request('/api/community/recipes'),
  submitCommunity: (payload) => request('/api/community/recipes', { method: 'POST', body: JSON.stringify(payload) }),
  verifyCommunity: (id, action, note) =>
    request(`/api/community/recipes/${id}/verify`, { method: 'POST', body: JSON.stringify({ action, note }) }),
  submitFeedback: (payload) => request('/api/feedback', { method: 'POST', body: JSON.stringify(payload) }),
  getFeedback: () => request('/api/feedback'),
  getNgos: (lat, lon, servings) => request(`/api/donation/ngos?lat=${lat}&lon=${lon}&servings=${servings}`),
  getBenchmarks: () => request('/api/ai/benchmarks'),
};
