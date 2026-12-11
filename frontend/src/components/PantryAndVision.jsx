import React, { useState, useEffect } from 'react';
import { Package, Camera, Trash2, Plus, HeartHandshake, AlertTriangle, ExternalLink, Plug } from 'lucide-react';
import { api } from '../api';

const SAMPLE_PIATTO_PAYLOAD = JSON.stringify({
  schema_version: 'piattoai.v1',
  source_app: 'PiattoAI',
  dish_candidates: [{ dish_name: 'Palak Paneer', cuisine: 'Indian', confidence: 0.89 }],
  recognized_ingredients: [
    { name: 'palak', estimated_grams_min: 180, estimated_grams_max: 220, confidence: 0.92, evidence_type: 'visual_hypothesis' },
    { name: 'paneer', estimated_grams_min: 160, estimated_grams_max: 200, confidence: 0.88, evidence_type: 'visual_hypothesis' },
  ],
  declared_allergens: ['dairy'],
  nutrition_estimate: { calories: 340, protein_g: 18, carbs_g: 12, fat_g: 24 },
  provenance_notes: 'Sample piattoai.v1 contract test payload',
}, null, 2);

export default function PantryAndVision({ pantryList, onRefreshPantry, onNotify }) {
  const [name, setName] = useState('');
  const [qty, setQty] = useState('250 g');
  const [location, setLocation] = useState('Fridge');
  const [expiry, setExpiry] = useState(() => {
    const d = new Date(Date.now() + 4 * 86400000);
    return d.toISOString().slice(0, 10);
  });

  // Multi-view Vision + Clarifying QA
  const [visionFiles, setVisionFiles] = useState([]);
  const [textureHint, setTextureHint] = useState('');
  const [dairyHint, setDairyHint] = useState('');
  const [visionResult, setVisionResult] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);

  // Optional PiattoAI Interop Contract
  const [piattoJson, setPiattoJson] = useState(SAMPLE_PIATTO_PAYLOAD);
  const [piattoRes, setPiattoRes] = useState(null);

  const [ngos, setNgos] = useState([]);
  const [servings, setServings] = useState(12);

  useEffect(() => {
    api.getNgos(12.823, 80.0444, servings).then((d) => setNgos(d.ngos || [])).catch(() => {});
  }, [servings]);

  const handleAddPantry = async (e) => {
    e.preventDefault();
    if (!name.trim()) return;
    await api.addPantry({ name, quantity: qty, category: 'Produce', location, expiry_date: expiry });
    setName('');
    onRefreshPantry();
    onNotify(`Added "${name}" to ${location}!`);
  };

  const handleDelete = async (id) => {
    await api.deletePantry(id);
    onRefreshPantry();
  };

  const runVision = async (filesOverride, tex = textureHint, dairy = dairyHint) => {
    const files = filesOverride || visionFiles;
    if (!files.length) return;
    setAnalyzing(true);
    try {
      const res = files.length > 1 || tex || dairy
        ? await api.analyzeMultiview(files, tex, dairy)
        : await api.analyzeImage(files[0]);
      setVisionResult(res);
      onNotify(`Vision scan complete (${files.length} view${files.length > 1 ? 's' : ''}): Visible freshness ${res.freshness_score}/100`);
    } catch (err) {
      onNotify(`Vision error: ${err.message}`, 'error');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleImageUpload = (e) => {
    const files = Array.from(e.target.files || []);
    if (!files.length) return;
    setVisionFiles(files);
    runVision(files, '', '');
  };

  const handleIngestPiatto = async () => {
    try {
      const parsed = JSON.parse(piattoJson);
      const res = await api.ingestPiattoAI(parsed);
      setPiattoRes(res);
      onNotify('Ingested optional PiattoAI v1 contract payload into CulinaMind workflow!');
    } catch (err) {
      onNotify(`PiattoAI contract error: ${err.message}`, 'error');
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
        {/* Multi-Location Pantry Inventory & Expiry Alerts */}
        <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4">
          <h2 className="text-lg font-bold font-editorial flex items-center gap-2">
            <Package className="w-5 h-5 text-emerald-500" /> Multi-Location Pantry & Expiry Tracker
          </h2>

          <form onSubmit={handleAddPantry} className="grid grid-cols-2 sm:grid-cols-5 gap-2">
            <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Item (e.g. palak, tofu)" className="px-2.5 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
            <input value={qty} onChange={(e) => setQty(e.target.value)} placeholder="Qty" className="px-2.5 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
            <select value={location} onChange={(e) => setLocation(e.target.value)} className="px-2 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
              <option>Fridge</option>
              <option>Freezer</option>
              <option>Pantry</option>
              <option>Spice Cabinet</option>
              <option>Counter</option>
            </select>
            <input type="date" value={expiry} onChange={(e) => setExpiry(e.target.value)} className="px-2 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
            <button type="submit" className="px-3 py-2 rounded-xl bg-emerald-700 text-white text-xs font-bold flex items-center justify-center gap-1">
              <Plus className="w-3.5 h-3.5" /> Add
            </button>
          </form>

          <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
            {pantryList.map((item) => (
              <div key={item.id} className={`p-2.5 rounded-xl border flex items-center justify-between text-xs ${urgencyStyles[item.urgency] || urgencyStyles.fresh}`}>
                <div>
                  <span className="font-bold capitalize">{item.name}</span> ({item.quantity})
                  <span className="ml-2 px-1.5 py-0.5 rounded bg-black/10 text-[10px] font-semibold">{item.location || 'Pantry'}</span>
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

        {/* Multi-View Computer Vision & Complex Gravy Clarifying QA */}
        <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4">
          <div>
            <h2 className="text-lg font-bold font-editorial flex items-center gap-2">
              <Camera className="w-5 h-5 text-indigo-500" /> Multi-View Visible-Quality & Dish Vision
            </h2>
            <p className="text-xs text-slate-500">Upload 1–4 photos for HSV multi-view fusion, image-quality gate, complex curry/gravy disambiguation & recipe rescue</p>
          </div>

          <label className="block border-2 border-dashed border-slate-300 dark:border-slate-700 rounded-2xl p-5 text-center cursor-pointer hover:border-indigo-500 transition">
            <input type="file" accept="image/*" multiple onChange={handleImageUpload} className="hidden" />
            <Camera className="w-7 h-7 text-indigo-500 mx-auto mb-1.5" />
            <div className="text-sm font-bold">{analyzing ? 'Running Multi-View HSV Vision Fusion...' : 'Upload 1–4 Produce / Dish Photos'}</div>
            <div className="text-xs text-slate-400">JPG, PNG, WEBP — local baseline vision with zero API quota limits</div>
          </label>

          {/* Interactive Clarifying QA for Complex Curries / Gravies */}
          {visionFiles.length > 0 && (
            <div className="flex flex-wrap items-center gap-2 text-xs bg-indigo-50/60 dark:bg-indigo-950/30 p-2.5 rounded-xl">
              <span className="font-semibold">Refine Complex Gravy:</span>
              <select value={textureHint} onChange={(e) => { setTextureHint(e.target.value); runVision(visionFiles, e.target.value, dairyHint); }} className="px-2 py-1 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900">
                <option value="">Texture: Auto</option>
                <option value="smooth_creamy">Smooth / Creamy</option>
                <option value="chunky_masala">Chunky / Dry Masala</option>
                <option value="brothy_dal">Brothy / Dal</option>
              </select>
              <select value={dairyHint} onChange={(e) => { setDairyHint(e.target.value); runVision(visionFiles, textureHint, e.target.value); }} className="px-2 py-1 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900">
                <option value="">Dairy: Unknown</option>
                <option value="yes">Contains Dairy/Paneer</option>
                <option value="no">Dairy-Free / Vegan</option>
              </select>
            </div>
          )}

          {visionResult && (
            <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-2.5 text-xs">
              <div className="flex items-center justify-between">
                <div>
                  <div className="font-bold text-sm">{visionResult.freshness_status}</div>
                  <div className="text-[11px] text-slate-500">{visionResult.engine}</div>
                </div>
                <div className="text-2xl font-black text-emerald-600">{visionResult.freshness_score}/100</div>
              </div>
              {visionResult.dish_hypotheses?.candidates?.length > 0 && (
                <div>
                  <span className="font-bold">Top Dish Candidates: </span>
                  {visionResult.dish_hypotheses.candidates.map((c) => `${c.dish} (${Math.round(c.confidence * 100)}%)`).join(' • ')}
                </div>
              )}
              <div className="flex flex-wrap gap-1.5">
                {(visionResult.detected_ingredients || []).map((ing) => (
                  <span key={ing} className="px-2 py-0.5 rounded-full bg-indigo-100 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300 font-semibold capitalize">
                    {ing}
                  </span>
                ))}
              </div>
              <div className="text-[10px] text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/40 p-2 rounded-lg flex items-start gap-1.5">
                <AlertTriangle className="w-3.5 h-3.5 shrink-0 mt-0.5" />
                <span>{visionResult.scientific_limitation || visionResult.disclaimer}</span>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Optional PiattoAI Interoperability Contract (piattoai.v1) */}
      <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-3 text-xs">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="font-bold text-sm flex items-center gap-2">
              <Plug className="w-4 h-4 text-teal-500" /> Optional PiattoAI Interoperability Adapter (<code>piattoai.v1</code>)
            </h3>
            <p className="text-[11px] text-slate-500">
              CulinaMind AI operates 100% independently. When structured PiattoAI analysis JSON is available, ingest it here to normalize ingredients and unlock culinary adaptations.
            </p>
          </div>
          <button onClick={handleIngestPiatto} className="px-3.5 py-1.5 rounded-xl bg-teal-600 hover:bg-teal-700 text-white font-bold">
            Test Contract Ingestion
          </button>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">
          <textarea
            rows={6}
            value={piattoJson}
            onChange={(e) => setPiattoJson(e.target.value)}
            className="w-full p-2.5 rounded-xl font-mono text-[11px] border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950"
          />
          <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-1.5">
            {piattoRes ? (
              <>
                <div className="font-bold text-emerald-600">Contract Status: {piattoRes.integration_status} ({piattoRes.adapter_version})</div>
                <div>Canonical Ingredients: <strong>{piattoRes.normalized_ingredients?.map((i) => i.canonical_id).join(', ')}</strong></div>
                <div>Matched CulinaMind Recipes: <strong>{piattoRes.executable_recipe_matches?.map((r) => r.name).join(', ') || 'None'}</strong></div>
                <div className="text-[10px] text-slate-400">{piattoRes.safety_note}</div>
              </>
            ) : (
              <div className="text-slate-400">Click "Test Contract Ingestion" to validate a sample <code>piattoai.v1</code> payload without any live dependency on PiattoAI.</div>
            )}
          </div>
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
