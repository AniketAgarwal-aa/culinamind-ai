import React, { useState, useEffect } from 'react';
import { Package, Camera, Trash2, Plus, HeartHandshake, AlertTriangle, ExternalLink } from 'lucide-react';
import { api } from '../api';

export default function PantryAndVision({ pantryList, onRefreshPantry, onNotify }) {
  const [name, setName] = useState('');
  const [qty, setQty] = useState('250 g');
  const [cat, setCat] = useState('Produce');
  const [expiry, setExpiry] = useState(() => {
    const d = new Date(Date.now() + 4 * 86400000);
    return d.toISOString().slice(0, 10);
  });

  const [visionResult, setVisionResult] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [ngos, setNgos] = useState([]);
  const [servings, setServings] = useState(12);

  useEffect(() => {
    api.getNgos(12.823, 80.0444, servings).then((d) => setNgos(d.ngos || [])).catch(() => {});
  }, [servings]);

  const handleAddPantry = async (e) => {
    e.preventDefault();
    if (!name.trim()) return;
    await api.addPantry({ name, quantity: qty, category: cat, expiry_date: expiry });
    setName('');
    onRefreshPantry();
    onNotify(`Added "${name}" to Pantry Inventory!`);
  };

  const handleDelete = async (id) => {
    await api.deletePantry(id);
    onRefreshPantry();
  };

  const handleImageUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setAnalyzing(true);
    try {
      const res = await api.analyzeImage(file);
      setVisionResult(res);
      onNotify(`Vision scan complete: Freshness ${res.freshness_score}/100`);
    } catch (err) {
      onNotify(`Vision error: ${err.message}`, 'error');
    } finally {
      setAnalyzing(false);
    }
  };

  const urgencyStyles = {
    expired: 'bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-200 border-rose-300',
    critical: 'bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-200 border-amber-300',
    soon: 'bg-yellow-50 text-yellow-800 dark:bg-yellow-950/60 dark:text-yellow-200 border-yellow-300',
    fresh: 'bg-emerald-50 text-emerald-800 dark:bg-emerald-950/50 dark:text-emerald-200 border-emerald-200',
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* Pantry Inventory & Expiry Alerts */}
        <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4">
          <h2 className="text-lg font-bold flex items-center gap-2">
            <Package className="w-5 h-5 text-emerald-500" /> Smart Pantry & Spoilage Expiry Tracker
          </h2>

          <form onSubmit={handleAddPantry} className="grid grid-cols-2 sm:grid-cols-4 gap-2">
            <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Item (e.g. tofu)" className="px-2.5 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
            <input value={qty} onChange={(e) => setQty(e.target.value)} placeholder="Qty" className="px-2.5 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
            <input type="date" value={expiry} onChange={(e) => setExpiry(e.target.value)} className="px-2.5 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
            <button type="submit" className="px-3 py-2 rounded-xl bg-emerald-600 text-white text-xs font-bold flex items-center justify-center gap-1">
              <Plus className="w-3.5 h-3.5" /> Add
            </button>
          </form>

          <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
            {pantryList.map((item) => (
              <div key={item.id} className={`p-2.5 rounded-xl border flex items-center justify-between text-xs ${urgencyStyles[item.urgency] || urgencyStyles.fresh}`}>
                <div>
                  <span className="font-bold capitalize">{item.name}</span> ({item.quantity})
                  <div className="text-[11px] opacity-80">
                    Expires: {item.expiry_date} • {item.days_left < 0 ? 'EXPIRED' : `${item.days_left} days left`}
                  </div>
                </div>
                <button onClick={() => handleDelete(item.id)} className="p-1.5 rounded-lg hover:bg-black/10">
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* Computer Vision Fridge & Freshness Scanner */}
        <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4">
          <div>
            <h2 className="text-lg font-bold flex items-center gap-2">
              <Camera className="w-5 h-5 text-indigo-500" /> AI Vision Fridge & Freshness Analyzer
            </h2>
            <p className="text-xs text-slate-500">Upload any produce or fridge photo for HSV color-space freshness scoring, spoilage/browning detection & recipe rescue</p>
          </div>

          <label className="block border-2 border-dashed border-slate-300 dark:border-slate-700 rounded-2xl p-6 text-center cursor-pointer hover:border-indigo-500 transition">
            <input type="file" accept="image/*" onChange={handleImageUpload} className="hidden" />
            <Camera className="w-8 h-8 text-indigo-500 mx-auto mb-2" />
            <div className="text-sm font-bold">{analyzing ? 'Running HSV Vision Analysis...' : 'Click to Upload Fridge / Produce Photo'}</div>
            <div className="text-xs text-slate-400">JPG, PNG, WEBP — analyzed locally with zero API quota limits</div>
          </label>

          {visionResult && (
            <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-3 text-xs">
              <div className="flex items-center justify-between">
                <div>
                  <div className="font-bold text-sm">{visionResult.freshness_status}</div>
                  <div className="text-[11px] text-slate-500">{visionResult.engine}</div>
                </div>
                <div className="text-2xl font-black text-emerald-600">{visionResult.freshness_score}/100</div>
              </div>
              <p>{visionResult.storage_and_usage_advice}</p>
              <div className="flex flex-wrap gap-1.5">
                {visionResult.detected_ingredients.map((ing) => (
                  <span key={ing} className="px-2 py-0.5 rounded-full bg-indigo-100 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300 font-semibold capitalize">
                    {ing}
                  </span>
                ))}
              </div>
              {visionResult.suggested_recipes?.length > 0 && (
                <div className="pt-2 border-t border-slate-200 dark:border-slate-800">
                  <div className="font-bold mb-1">Rescue Recipes for Detected Ingredients:</div>
                  {visionResult.suggested_recipes.map((r) => (
                    <div key={r.id} className="flex justify-between py-0.5">
                      <span>{r.name} ({r.cuisine})</span>
                      <span className="font-bold text-emerald-600">{r.ai_score}% AI</span>
                    </div>
                  ))}
                </div>
              )}
              <div className="text-[10px] text-slate-400 flex items-center gap-1">
                <AlertTriangle className="w-3 h-3" /> {visionResult.disclaimer}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Excess Food Donation NGO Finder */}
      <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="font-bold text-base flex items-center gap-2">
              <HeartHandshake className="w-5 h-5 text-rose-500" /> Zero-Waste Excess Food Donation & NGO Finder
            </h3>
            <p className="text-xs text-slate-500">Ranked by Haversine distance to donate surplus event/hostel meals safely</p>
          </div>
          <div className="flex items-center gap-2 text-xs">
            <span>Surplus Servings:</span>
            <input type="number" min={1} value={servings} onChange={(e) => setServings(Number(e.target.value))} className="w-20 px-2 py-1 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {ngos.map((ngo) => (
            <div key={ngo.id} className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1.5 text-xs">
              <div className="flex items-start justify-between gap-2">
                <div className="font-bold text-sm">{ngo.name}</div>
                <span className="px-2 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300 font-bold shrink-0">
                  {ngo.distance_km} km
                </span>
              </div>
              <div className="text-slate-500">{ngo.city} • {ngo.hours} • Min {ngo.min_servings} servings</div>
              <div className="text-[11px]">Accepts: {ngo.accepts.join(', ')}</div>
              <div className="flex items-center justify-between pt-1">
                <span className="font-mono text-[11px]">{ngo.helpline}</span>
                <a href={ngo.website} target="_blank" rel="noreferrer" className="text-emerald-600 font-bold flex items-center gap-1 hover:underline">
                  Donate <ExternalLink className="w-3 h-3" />
                </a>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
