import React, { useState, useEffect } from 'react';
import {
  ChefHat, Sparkles, CalendarDays, ShoppingCart, Package, ShieldCheck,
  Sun, Moon, MessageCircle, X, Send, Eye, Type
} from 'lucide-react';
import { api } from './api';
import RecipeFinder from './components/RecipeFinder';
import CookingMode from './components/CookingMode';
import MealPlanner from './components/MealPlanner';
import GroceryAndRoute from './components/GroceryAndRoute';
import PantryAndVision from './components/PantryAndVision';
import CommunityAndAILab from './components/CommunityAndAILab';

const TABS = [
  { id: 'finder', label: 'AI Recipe Finder', icon: Sparkles },
  { id: 'cook', label: 'Hands-Free Cook', icon: ChefHat },
  { id: 'planner', label: '7-Day CSP Planner', icon: CalendarDays },
  { id: 'grocery', label: 'Grocery & A* Route', icon: ShoppingCart },
  { id: 'pantry', label: 'Pantry, Vision & NGO', icon: Package },
  { id: 'lab', label: 'Community & AI Lab', icon: ShieldCheck },
];

export default function App() {
  const [activeTab, setActiveTab] = useState('finder');
  const [darkMode, setDarkMode] = useState(true);
  const [fontSize, setFontSize] = useState(16);
  const [visualFlash, setVisualFlash] = useState(true);
  const [pantryList, setPantryList] = useState([]);
  const [activeRecipe, setActiveRecipe] = useState(null);
  const [groceryQueue, setGroceryQueue] = useState([]);
  const [toast, setToast] = useState(null);

  // Floating AI Chef Chat
  const [chatOpen, setChatOpen] = useState(false);
  const [chatInput, setChatInput] = useState('');
  const [chatHistory, setChatHistory] = useState([
    {
      role: 'assistant',
      text: "Hi! I'm CulinaMind AI Chef. Ask me to fix a cooking mistake ('too salty'), swap an ingredient ('substitute paneer'), or suggest Ayurvedic/Jain adaptations!",
    },
  ]);

  useEffect(() => {
    document.documentElement.classList.toggle('dark', darkMode);
  }, [darkMode]);

  useEffect(() => {
    document.documentElement.style.fontSize = `${fontSize}px`;
  }, [fontSize]);

  const refreshPantry = () => {
    api.getPantry().then((d) => setPantryList(d.items || [])).catch(() => {});
  };

  useEffect(() => {
    refreshPantry();
  }, []);

  const notify = (msg, type = 'info') => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3600);
  };

  const handleStartCooking = (recipe) => {
    setActiveRecipe(recipe);
    setActiveTab('cook');
    notify(`Launched Hands-Free Cooking Mode for ${recipe.name}`);
  };

  const handleSendToGrocery = (missing) => {
    setGroceryQueue(missing);
    setActiveTab('grocery');
    notify(`Sent ${missing.length} items to Smart Grocery & A* Store Router!`);
  };

  const handleChatSend = async (e) => {
    e.preventDefault();
    if (!chatInput.trim()) return;
    const msg = chatInput.trim();
    setChatInput('');
    setChatHistory((h) => [...h, { role: 'user', text: msg }]);
    try {
      const res = await api.chatChef({
        message: msg,
        recipe_id: activeRecipe?.id || null,
        pantry: pantryList.map((p) => p.name),
      });
      setChatHistory((h) => [...h, { role: 'assistant', text: res.reply, provider: res.provider }]);
    } catch (err) {
      setChatHistory((h) => [...h, { role: 'assistant', text: `Error: ${err.message}` }]);
    }
  };

  const expiringCount = pantryList.filter((p) => p.urgency === 'expired' || p.urgency === 'critical').length;

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="sticky top-0 z-40 backdrop-blur-md bg-white/85 dark:bg-slate-950/85 border-b border-slate-200 dark:border-slate-800">
        <div className="max-w-7xl mx-auto px-4 py-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center text-white shadow-md">
              <ChefHat className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-lg font-extrabold tracking-tight leading-none">
                CulinaMind <span className="text-emerald-500">AI</span>
              </h1>
              <p className="text-[11px] text-slate-500">Hybrid AI Recommender • CSP Planner • A* Search • Vision</p>
            </div>
          </div>

          {/* Accessibility & Theme Bar */}
          <div className="flex items-center gap-2">
            <div className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-xl bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-xs" title="Accessibility Font Size">
              <Type className="w-3.5 h-3.5 text-slate-500" />
              <button onClick={() => setFontSize((f) => Math.max(13, f - 1))} className="px-1 font-bold hover:text-emerald-500">A-</button>
              <button onClick={() => setFontSize((f) => Math.min(20, f + 1))} className="px-1 font-bold hover:text-emerald-500">A+</button>
            </div>
            <button
              onClick={() => setVisualFlash((v) => !v)}
              title="Visual Flash Alerts for Hearing-Impaired Accessibility"
              className={`px-2.5 py-1.5 rounded-xl text-xs font-semibold border flex items-center gap-1 ${
                visualFlash
                  ? 'bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800'
                  : 'bg-slate-100 dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-500'
              }`}
            >
              <Eye className="w-3.5 h-3.5" /> Flash Alert
            </button>
            <button
              onClick={() => setDarkMode((d) => !d)}
              className="p-2 rounded-xl bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 hover:border-emerald-500 transition"
              title="Toggle Dark / Light Theme"
            >
              {darkMode ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-slate-700" />}
            </button>
          </div>
        </div>

        {/* Navigation Tabs */}
        <div className="max-w-7xl mx-auto px-4 pb-2 flex gap-1.5 overflow-x-auto">
          {TABS.map((t) => {
            const Icon = t.icon;
            const active = activeTab === t.id;
            return (
              <button
                key={t.id}
                onClick={() => setActiveTab(t.id)}
                className={`px-3.5 py-2 rounded-xl text-xs font-bold flex items-center gap-1.5 whitespace-nowrap transition ${
                  active
                    ? 'bg-emerald-600 text-white shadow-sm'
                    : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-900'
                }`}
              >
                <Icon className="w-4 h-4" />
                {t.label}
                {t.id === 'pantry' && expiringCount > 0 && (
                  <span className="ml-1 px-1.5 py-0.2 rounded-full bg-rose-500 text-white text-[10px]">{expiringCount}</span>
                )}
              </button>
            );
          })}
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 py-6">
        {activeTab === 'finder' && (
          <RecipeFinder
            pantryList={pantryList}
            onStartCooking={handleStartCooking}
            onSendToGrocery={handleSendToGrocery}
            onNotify={notify}
          />
        )}
        {activeTab === 'cook' && (
          <CookingMode recipe={activeRecipe} visualFlashEnabled={visualFlash} onNotify={notify} />
        )}
        {activeTab === 'planner' && (
          <MealPlanner pantryList={pantryList} onExportGrocery={handleSendToGrocery} onNotify={notify} />
        )}
        {activeTab === 'grocery' && (
          <GroceryAndRoute groceryQueue={groceryQueue} onNotify={notify} />
        )}
        {activeTab === 'pantry' && (
          <PantryAndVision pantryList={pantryList} onRefreshPantry={refreshPantry} onNotify={notify} />
        )}
        {activeTab === 'lab' && <CommunityAndAILab onNotify={notify} />}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-200 dark:border-slate-800 py-4 text-center text-xs text-slate-500">
        CulinaMind AI v2.0 • Built with FastAPI, React, Tailwind CSS, TF-IDF + Rocchio ML, CSP Solver, A* Search & HSV Computer Vision
      </footer>

      {/* Toast Notification */}
      {toast && (
        <div className={`fixed bottom-5 left-5 z-50 px-4 py-2.5 rounded-xl shadow-lg text-xs font-bold text-white ${
          toast.type === 'error' ? 'bg-rose-600' : 'bg-emerald-600'
        }`}>
          {toast.msg}
        </div>
      )}

      {/* Floating AI Chef Chat Button & Drawer */}
      <button
        onClick={() => setChatOpen((o) => !o)}
        className="fixed bottom-5 right-5 z-50 px-4 py-3 rounded-2xl bg-gradient-to-r from-emerald-600 to-teal-600 text-white shadow-xl font-bold text-xs flex items-center gap-2 hover:scale-105 transition"
      >
        {chatOpen ? <X className="w-4 h-4" /> : <MessageCircle className="w-4 h-4" />}
        {chatOpen ? 'Close AI Chef' : 'Ask AI Chef'}
      </button>

      {chatOpen && (
        <div className="fixed bottom-20 right-5 z-50 w-80 sm:w-96 bg-white dark:bg-slate-900 rounded-2xl shadow-2xl border border-slate-200 dark:border-slate-700 flex flex-col overflow-hidden">
          <div className="px-4 py-3 bg-emerald-600 text-white font-bold text-sm flex justify-between items-center">
            <span>CulinaMind AI Chef Assistant</span>
            <span className="text-[10px] opacity-80">Expert System + LLM</span>
          </div>
          <div className="p-3 space-y-2.5 h-72 overflow-y-auto text-xs">
            {chatHistory.map((m, i) => (
              <div key={i} className={`p-2.5 rounded-xl whitespace-pre-line ${
                m.role === 'user'
                  ? 'bg-emerald-600 text-white ml-8'
                  : 'bg-slate-100 dark:bg-slate-800 mr-6'
              }`}>
                {m.text}
                {m.provider && <div className="text-[9px] opacity-60 mt-1">{m.provider}</div>}
              </div>
            ))}
          </div>
          <form onSubmit={handleChatSend} className="p-2.5 border-t border-slate-200 dark:border-slate-800 flex gap-1.5">
            <input
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              placeholder="Ask about mistakes, swaps, Ayurveda..."
              className="flex-1 px-2.5 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950"
            />
            <button type="submit" className="px-3 py-2 rounded-xl bg-emerald-600 text-white">
              <Send className="w-3.5 h-3.5" />
            </button>
          </form>
        </div>
      )}
    </div>
  );
}
