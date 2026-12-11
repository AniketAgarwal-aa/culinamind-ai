const API_BASE = import.meta.env.VITE_API_BASE || '';

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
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
  recommend: (payload) => request('/api/recipes/recommend', { method: 'POST', body: JSON.stringify(payload) }),
  getRecipe: (id, servings) => request(`/api/recipes/${id}${servings ? `?servings=${servings}` : ''}`),
  adaptRecipe: (id, target) => request(`/api/recipes/${id}/adapt?target_cuisine=${encodeURIComponent(target)}`),
  generateMealPlan: (payload) => request('/api/meal-plan/generate', { method: 'POST', body: JSON.stringify(payload) }),
  smartGrocery: (missing) => request('/api/grocery/smart-list', { method: 'POST', body: JSON.stringify({ missing_ingredients: missing }) }),
  optimizeRoute: (categories) => request('/api/grocery/optimize-route', { method: 'POST', body: JSON.stringify({ categories }) }),
  scanBarcode: (code) => request(`/api/barcode/${encodeURIComponent(code)}`),
  analyzeImage: async (file) => {
    const fd = new FormData();
    fd.append('file', file);
    const res = await fetch(`${API_BASE}/api/vision/analyze`, { method: 'POST', body: fd });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },
  chatChef: (payload) => request('/api/assistant/chat', { method: 'POST', body: JSON.stringify(payload) }),
  fixMistake: (problem) => request('/api/assistant/fix-mistake', { method: 'POST', body: JSON.stringify({ problem }) }),
  substitutions: (ingredient, dietMode) =>
    request(`/api/substitutions/${encodeURIComponent(ingredient)}${dietMode ? `?diet_mode=${encodeURIComponent(dietMode)}` : ''}`),
  getPantry: () => request('/api/pantry'),
  addPantry: (item) => request('/api/pantry', { method: 'POST', body: JSON.stringify(item) }),
  deletePantry: (id) => request(`/api/pantry/${id}`, { method: 'DELETE' }),
  getCommunity: () => request('/api/community/recipes'),
  submitCommunity: (payload) => request('/api/community/recipes', { method: 'POST', body: JSON.stringify(payload) }),
  verifyCommunity: (id, action, note) =>
    request(`/api/community/recipes/${id}/verify`, { method: 'POST', body: JSON.stringify({ action, note }) }),
  submitFeedback: (payload) => request('/api/feedback', { method: 'POST', body: JSON.stringify(payload) }),
  getFeedback: () => request('/api/feedback'),
  getNgos: (lat, lon, servings) => request(`/api/donation/ngos?lat=${lat}&lon=${lon}&servings=${servings}`),
  getBenchmarks: () => request('/api/ai/benchmarks'),
};
