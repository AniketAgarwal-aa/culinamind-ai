import React, { useState, useEffect } from 'react';
import { ShoppingBag, Route, Barcode, ExternalLink, Navigation, Zap } from 'lucide-react';
import { api } from '../api';

const SAMPLE_BARCODES = [
  { code: '8901491101837', label: 'Quaker Oats (A)' },
  { code: '8901262010016', label: 'Amul Milk (A)' },
  { code: '8901058851441', label: 'Maggi Noodles (D)' },
  { code: '3017620422003', label: 'Nutella (E)' },
  { code: '5449000000996', label: 'Coca-Cola (E)' },
];

export default function GroceryAndRoute({ groceryQueue, onNotify }) {
  const [customGrocery, setCustomGrocery] = useState(
    groceryQueue.length ? groceryQueue.join(', ') : 'tomato, paneer, spinach, basmati rice, olive oil, garam masala'
  );
  const [groceryData, setGroceryData] = useState(null);
  const [routeData, setRouteData] = useState(null);
  const [barcodeInput, setBarcodeInput] = useState('8901491101837');
  const [barcodeRes, setBarcodeRes] = useState(null);
  const [scanning, setScanning] = useState(false);

  useEffect(() => {
    if (groceryQueue.length) {
      setCustomGrocery(groceryQueue.join(', '));
      computeGroceryAndRoute(groceryQueue);
    } else {
      computeGroceryAndRoute(['tomato', 'paneer', 'spinach', 'basmati rice', 'olive oil', 'garam masala']);
    }
  }, [groceryQueue]);

  const computeGroceryAndRoute = async (itemsArr) => {
    try {
      const g = await api.smartGrocery(itemsArr);
      setGroceryData(g);
      const r = await api.optimizeRoute(g.store_categories);
      setRouteData(r);
    } catch (e) {
      onNotify(e.message, 'error');
    }
  };

  const handleComputeClick = () => {
    const arr = customGrocery.split(',').map((s) => s.trim()).filter(Boolean);
    computeGroceryAndRoute(arr);
  };

  const handleScanBarcode = async (codeOverride) => {
    const code = codeOverride || barcodeInput;
    if (!code.trim()) return;
    setScanning(true);
    try {
      const res = await api.scanBarcode(code);
      setBarcodeRes(res);
    } catch (e) {
      onNotify(e.message, 'error');
    } finally {
      setScanning(false);
    }
  };

  const pathSet = new Map();
  if (routeData?.path) {
    routeData.path.forEach(([r, c], idx) => {
      pathSet.set(`${r},${c}`, idx);
    });
  }

  const sectionAt = {};
  if (routeData?.sections) {
    Object.entries(routeData.sections).forEach(([name, info]) => {
      sectionAt[`${info.pos[0]},${info.pos[1]}`] = { name, ...info };
    });
  }

  const gradeColors = {
    A: 'bg-emerald-600 text-white',
    B: 'bg-lime-500 text-white',
    C: 'bg-amber-500 text-white',
    D: 'bg-orange-600 text-white',
    E: 'bg-rose-600 text-white',
  };

  return (
    <div className="space-y-6">
      {/* Smart Grocery + 10-Min Delivery Links */}
      <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-lg font-bold flex items-center gap-2">
              <ShoppingBag className="w-5 h-5 text-amber-500" />
              Smart Grocery Budget & 10-Minute Delivery Optimizer
            </h2>
            <p className="text-xs text-slate-500">Compare estimated costs and order missing items instantly on Blinkit, Zepto, or Swiggy Instamart</p>
          </div>
          {groceryData && (
            <div className="px-3 py-1.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 text-sm font-extrabold">
              Total Est: ₹{groceryData.estimated_total_inr} (${groceryData.estimated_total_usd})
            </div>
          )}
        </div>

        <div className="flex gap-2">
          <input
            value={customGrocery}
            onChange={(e) => setCustomGrocery(e.target.value)}
            placeholder="Comma-separated ingredients..."
            className="flex-1 px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950"
          />
          <button onClick={handleComputeClick} className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold">
            Optimize List & Route
          </button>
        </div>

        {groceryData && (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-2.5">
            {groceryData.items.map((item) => (
              <div key={item.name} className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200/70 dark:border-slate-800 flex items-center justify-between gap-2">
                <div>
                  <div className="font-bold text-sm">{item.name}</div>
                  <div className="text-[11px] text-slate-500">{item.category} • ~₹{item.est_price_inr}</div>
                </div>
                <div className="flex gap-1">
                  <a href={item.quick_delivery.blinkit} target="_blank" rel="noreferrer" className="px-2 py-1 text-[10px] font-bold rounded-md bg-yellow-400 text-slate-950 hover:opacity-90 flex items-center gap-0.5">
                    Blinkit <ExternalLink className="w-2.5 h-2.5" />
                  </a>
                  <a href={item.quick_delivery.zepto} target="_blank" rel="noreferrer" className="px-2 py-1 text-[10px] font-bold rounded-md bg-purple-600 text-white hover:opacity-90 flex items-center gap-0.5">
                    Zepto <ExternalLink className="w-2.5 h-2.5" />
                  </a>
                  <a href={item.quick_delivery.instamart} target="_blank" rel="noreferrer" className="px-2 py-1 text-[10px] font-bold rounded-md bg-orange-500 text-white hover:opacity-90 flex items-center gap-0.5">
                    Instamart <ExternalLink className="w-2.5 h-2.5" />
                  </a>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* A* Search Supermarket Route Visualizer + Benchmark */}
      {routeData && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          <div className="lg:col-span-2 bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h3 className="font-bold text-base flex items-center gap-2">
                  <Route className="w-5 h-5 text-indigo-500" />
                  A* Search In-Store Route Visualizer (10×12 Grid)
                </h3>
                <p className="text-xs text-slate-500">
                  Manhattan Heuristic A* vs BFS — Est. Walk Time: <strong>{routeData.estimated_walk_time_min} mins</strong>
                </p>
              </div>
              <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-indigo-100 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300 flex items-center gap-1">
                <Zap className="w-3.5 h-3.5" /> {routeData.benchmark.astar_vs_bfs_node_reduction_pct}% Fewer Nodes than BFS
              </span>
            </div>

            {/* 2D Grid */}
            <div className="overflow-x-auto">
              <div className="grid gap-1 min-w-[420px]" style={{ gridTemplateColumns: `repeat(${routeData.grid[0].length}, minmax(0, 1fr))` }}>
                {routeData.grid.map((row, rIdx) =>
                  row.map((cell, cIdx) => {
                    const key = `${rIdx},${cIdx}`;
                    const sec = sectionAt[key];
                    const stepNum = pathSet.get(key);
                    const isStop = sec && routeData.ordered_waypoints.includes(sec.name);
                    return (
                      <div
                        key={key}
                        title={sec ? `${sec.name} (${sec.aisle})` : cell === 1 ? 'Store Shelf' : 'Walkable Aisle'}
                        className={`h-8 rounded-md flex items-center justify-center text-[10px] font-bold transition ${
                          cell === 1
                            ? 'bg-slate-700 dark:bg-slate-800 text-slate-500'
                            : isStop
                            ? 'bg-emerald-600 text-white ring-2 ring-emerald-300 shadow'
                            : stepNum !== undefined
                            ? 'bg-indigo-500/80 text-white'
                            : 'bg-slate-100 dark:bg-slate-950 text-slate-400'
                        }`}
                      >
                        {isStop ? sec.name.slice(0, 3).toUpperCase() : stepNum !== undefined ? '•' : cell === 1 ? '▪' : ''}
                      </div>
                    );
                  })
                )}
              </div>
            </div>

            {/* Ordered Waypoints */}
            <div className="flex flex-wrap items-center gap-1.5 text-xs">
              {routeData.ordered_waypoints.map((wp, idx) => (
                <React.Fragment key={wp}>
                  <span className="px-2.5 py-1 rounded-lg bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 font-semibold">
                    {idx + 1}. {wp}
                  </span>
                  {idx < routeData.ordered_waypoints.length - 1 && <span className="text-slate-400">→</span>}
                </React.Fragment>
              ))}
            </div>
          </div>

          {/* Search Algorithm Comparison Card */}
          <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4">
            <h3 className="font-bold text-sm flex items-center gap-2">
              <Navigation className="w-4 h-4 text-emerald-500" /> AI Search & Held-Karp Exact TSP Benchmark
            </h3>
            {[
              { name: 'A* Search (Manhattan)', data: routeData.benchmark.astar, color: 'bg-emerald-500' },
              ...(routeData.benchmark.dijkstra ? [{ name: 'Dijkstra Uniform-Cost', data: routeData.benchmark.dijkstra, color: 'bg-sky-500' }] : []),
              { name: 'Breadth-First Search (BFS)', data: routeData.benchmark.bfs, color: 'bg-rose-500' },
              { name: 'Greedy Best-First', data: routeData.benchmark.greedy_best_first, color: 'bg-amber-500' },
            ].map((algo) => {
              const maxNodes = Math.max(
                routeData.benchmark.bfs.nodes_expanded,
                routeData.benchmark.dijkstra?.nodes_expanded || 0,
                1
              );
              const pct = Math.round((algo.data.nodes_expanded / maxNodes) * 100);
              return (
                <div key={algo.name} className="space-y-1">
                  <div className="flex justify-between text-xs">
                    <span className="font-semibold">{algo.name}</span>
                    <span className="font-mono">{algo.data.nodes_expanded} nodes • {algo.data.path_steps} steps</span>
                  </div>
                  <div className="w-full h-2.5 bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                    <div className={`h-full ${algo.color}`} style={{ width: `${pct}%` }} />
                  </div>
                </div>
              );
            })}
            <p className="text-[11px] text-slate-500 pt-2 border-t border-slate-100 dark:border-slate-800">
              {routeData.tsp_solver || 'Held-Karp Exact DP TSP'} orders stops optimally; A* prunes {routeData.benchmark.astar_vs_bfs_node_reduction_pct}% of expansions vs BFS. {routeData.simulation_note || 'Simulated 10×12 reference store layout.'}
            </p>
          </div>
        </div>
      )}

      {/* OpenFoodFacts Barcode Health Scanner */}
      <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4">
        <div>
          <h3 className="font-bold text-base flex items-center gap-2">
            <Barcode className="w-5 h-5 text-sky-500" /> Barcode Health Rating Scanner (OpenFoodFacts Live API)
          </h3>
          <p className="text-xs text-slate-500">Enter any EAN/UPC barcode or click a sample Indian/global product to inspect Nutri-Score (A–E) & NOVA rating</p>
        </div>

        <div className="flex flex-wrap gap-2">
          <input
            value={barcodeInput}
            onChange={(e) => setBarcodeInput(e.target.value)}
            placeholder="Enter barcode (e.g. 8901491101837)..."
            className="flex-1 min-w-[200px] px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 font-mono"
          />
          <button onClick={() => handleScanBarcode()} disabled={scanning} className="px-4 py-2 rounded-xl bg-sky-600 hover:bg-sky-700 text-white text-xs font-bold">
            {scanning ? 'Scanning...' : 'Check Nutri-Score'}
          </button>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {SAMPLE_BARCODES.map((b) => (
            <button
              key={b.code}
              onClick={() => { setBarcodeInput(b.code); handleScanBarcode(b.code); }}
              className="px-2.5 py-1 text-xs rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-sky-100 dark:hover:bg-sky-950 transition"
            >
              {b.label}
            </button>
          ))}
        </div>

        {barcodeRes && (
          <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 flex flex-wrap items-center justify-between gap-4">
            <div className="space-y-1 max-w-xl">
              <div className="flex items-center gap-2">
                <span className={`px-2.5 py-0.5 rounded-lg text-sm font-black ${gradeColors[barcodeRes.nutriscore] || 'bg-slate-500 text-white'}`}>
                  Nutri-Score {barcodeRes.nutriscore}
                </span>
                <span className="font-bold text-base">{barcodeRes.name}</span>
                <span className="text-xs text-slate-400">({barcodeRes.brand})</span>
              </div>
              <div className="text-xs font-semibold text-emerald-600 dark:text-emerald-400">{barcodeRes.health_verdict} • Source: {barcodeRes.source}</div>
              <p className="text-xs text-slate-600 dark:text-slate-300">{barcodeRes.tip}</p>
            </div>
            <div className="grid grid-cols-3 gap-2 text-center text-xs">
              <div className="p-2 rounded-lg bg-white dark:bg-slate-900"><strong>{barcodeRes.calories_100g}</strong><div className="text-[10px] text-slate-400">kcal/100g</div></div>
              <div className="p-2 rounded-lg bg-white dark:bg-slate-900"><strong>{barcodeRes.protein_100g}g</strong><div className="text-[10px] text-slate-400">Protein</div></div>
              <div className="p-2 rounded-lg bg-white dark:bg-slate-900"><strong>{barcodeRes.sugar_100g}g</strong><div className="text-[10px] text-slate-400">Sugar</div></div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
