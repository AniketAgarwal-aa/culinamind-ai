import React, { useState, useEffect } from 'react';
import {
  ChefHat, Sparkles, CalendarDays, ShoppingCart, Package, ShieldCheck,
  Sun, Moon, Contrast, MessageCircle, X, Send, Eye, Type, User, Download
} from 'lucide-react';
import { api } from './api';
import RecipeFinder from './components/RecipeFinder';
import CookingMode from './components/CookingMode';
import MealPlanner from './components/MealPlanner';
import GroceryAndRoute from './components/GroceryAndRoute';
import PantryAndVision from './components/PantryAndVision';
import CommunityAndAILab from './components/CommunityAndAILab';

const TABS = [
  { id: 'finder', label: 'Recipe Studio', icon: Sparkles },
  { id: 'cook', label: 'Cooking Copilot & RCPSP', icon: ChefHat },
  { id: 'planner', label: 'Household CSP Planner', icon: CalendarDays },
  { id: 'grocery', label: 'Grocery & Route Lab', icon: ShoppingCart },
  { id: 'pantry', label: 'Pantry, Vision & NGO', icon: Package },
  { id: 'lab', label: 'Knowledge Graph & AI Lab', icon: ShieldCheck },
];

export default function App() {
  const [activeTab, setActiveTab] = useState('finder');
  const [theme, setTheme] = useState('dark'); // light | dark | high-contrast
  const [fontSize, setFontSize] = useState(16);
  const [visualFlash, setVisualFlash] = useState(true);
  const [pantryList, setPantryList] = useState([]);
  const [activeRecipe, setActiveRecipe] = useState(null);
  const [groceryQueue, setGroceryQueue] = useState([]);
  const [toast, setToast] = useState(null);

  // Auth & Privacy Drawer
  const [authOpen, setAuthOpen] = useState(false);
  const [authMode, setAuthMode] = useState('login');
  const [authUser, setAuthUser] = useState(() => localStorage.getItem('culinamind_user') || '');
  const [usernameInput, setUsernameInput] = useState('');
  const [passwordInput, setPasswordInput] = useState('');

  // Floating AI Chef Chat
  const [chatOpen, setChatOpen] = useState(false);
  const [chatInput, setChatInput] = useState('');
  const [chatHistory, setChatHistory] = useState([
    {
      role: 'assistant',
      text: "Hi! I'm CulinaMind AI Chef v3.0. Ask me in English or Hinglish to fix a cooking mishap ('dal jal gayi' / 'too salty'), swap an ingredient ('substitute paneer'), or suggest Ayurvedic/Jain adaptations!",
    },
  ]);

  useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark' || theme === 'high-contrast');
    document.documentElement.classList.toggle('high-contrast', theme === 'high-contrast');
  }, [theme]);

  useEffect(() => {
    document.documentElement.style.fontSize = `${fontSize}px`;
  }, [fontSize]);

  const refreshPantry = () => {
    api.getPantry().then((d) => setPantryList(d.items || [])).catch(() => {});
  };

  useEffect(() => {
    refreshPantry();
  }, [authUser]);

  const notify = (msg, type = 'info') => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3800);
  };

  const cycleTheme = () => {
    setTheme((t) => (t === 'dark' ? 'light' : t === 'light' ? 'high-contrast' : 'dark'));
  };

  const handleStartCooking = (recipe) => {
    setActiveRecipe(recipe);
    setActiveTab('cook');
    notify(`Launched Cooking Copilot for ${recipe.name}`);
  };

  const handleSendToGrocery = (missing) => {
    setGroceryQueue(missing);
    setActiveTab('grocery');
    notify(`Sent ${missing.length} items to Grocery & Held-Karp/A* Route Lab!`);
  };

  const handleAuthSubmit = async (e) => {
    e.preventDefault();
    try {
      const fn = authMode === 'register' ? api.register : api.login;
      const res = await fn({ username: usernameInput, password: passwordInput });
      localStorage.setItem('culinamind_token', res.token);
      localStorage.setItem('culinamind_user', res.username);
      setAuthUser(res.username);
      setAuthOpen(false);
      setPasswordInput('');
      notify(`Signed in as ${res.username} (isolated household pantry active)`);
    } catch (err) {
      notify(`Auth error: ${err.message}`, 'error');
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('culinamind_token');
    localStorage.removeItem('culinamind_user');
    setAuthUser('');
    notify('Switched to default local workspace');
  };

  const handleExportData = async () => {
    try {
      const data = await api.exportPrivacyData();
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `culinamind-export-${authUser || 'default'}.json`;
      a.click();
      URL.revokeObjectURL(url);
      notify('Exported your household data as JSON');
    } catch (err) {
      notify(err.message, 'error');
    }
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
    <div className="min-h-screen flex flex-col bg-stone-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      {/* Header */}
      <header className="sticky top-0 z-40 backdrop-blur-md bg-stone-50/90 dark:bg-slate-950/90 border-b border-stone-200 dark:border-slate-800">
        <div className="max-w-7xl mx-auto px-4 py-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-2xl bg-gradient-to-br from-emerald-600 to-teal-700 flex items-center justify-center text-white shadow-md">
              <ChefHat className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-xl font-bold font-editorial tracking-tight leading-none">
                CulinaMind <span className="text-emerald-600 dark:text-emerald-400">AI</span>
                <span className="ml-2 px-1.5 py-0.5 text-[10px] font-sans font-bold rounded-md bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300 align-middle">
                  v3.0
                </span>
              </h1>
              <p className="text-[11px] text-slate-500 mt-0.5">
                Intelligent Culinary & Recipe Engineering Platform • IR Compiler • RCPSP • Household CSP • Held-Karp/A*
              </p>
            </div>
          </div>

          {/* Accessibility, Auth & Theme Bar */}
          <div className="flex items-center gap-2">
            <div className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 text-xs" title="Accessibility Font Size">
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
                  : 'bg-white dark:bg-slate-900 border-stone-200 dark:border-slate-800 text-slate-500'
              }`}
            >
              <Eye className="w-3.5 h-3.5" /> Flash
            </button>
            <button
              onClick={cycleTheme}
              className="px-2.5 py-1.5 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 hover:border-emerald-500 transition flex items-center gap-1 text-xs font-semibold"
              title="Cycle Dark / Light / High-Contrast Theme"
            >
              {theme === 'dark' ? <Sun className="w-3.5 h-3.5 text-amber-400" /> : theme === 'light' ? <Moon className="w-3.5 h-3.5 text-slate-700" /> : <Contrast className="w-3.5 h-3.5 text-amber-400" />}
              <span className="hidden md:inline capitalize">{theme}</span>
            </button>
            <button
              onClick={() => setAuthOpen((o) => !o)}
              className="px-2.5 py-1.5 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 hover:border-emerald-500 text-xs font-semibold flex items-center gap-1"
            >
              <User className="w-3.5 h-3.5 text-emerald-500" />
              {authUser || 'Account'}
            </button>
          </div>
        </div>

        {/* Navigation Tabs */}
        <div className="max-w-7xl mx-auto px-4 pb-2.5 flex gap-1.5 overflow-x-auto">
          {TABS.map((t) => {
            const Icon = t.icon;
            const active = activeTab === t.id;
            return (
              <button
                key={t.id}
                onClick={() => setActiveTab(t.id)}
                className={`px-3.5 py-2 rounded-xl text-xs font-bold flex items-center gap-1.5 whitespace-nowrap transition ${
                  active
                    ? 'bg-emerald-700 text-white shadow-sm'
                    : 'text-slate-600 dark:text-slate-300 hover:bg-stone-200/70 dark:hover:bg-slate-900'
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

      {/* Account & Privacy Modal */}
      {authOpen && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="bg-white dark:bg-slate-900 rounded-2xl p-6 w-full max-w-sm border border-slate-200 dark:border-slate-700 space-y-4">
            <div className="flex justify-between items-center">
              <h3 className="font-bold text-base">Household Account & Privacy</h3>
              <button onClick={() => setAuthOpen(false)}><X className="w-4 h-4" /></button>
            </div>
            {authUser ? (
              <div className="space-y-3 text-xs">
                <p>Signed in as <strong>{authUser}</strong>. Your pantry, versions, and experiments are isolated via PBKDF2-HMAC-SHA256 bearer auth.</p>
                <div className="flex gap-2">
                  <button onClick={handleExportData} className="flex-1 py-2 rounded-xl bg-emerald-600 text-white font-bold flex items-center justify-center gap-1">
                    <Download className="w-3.5 h-3.5" /> Export JSON
                  </button>
                  <button onClick={handleLogout} className="px-4 py-2 rounded-xl bg-slate-200 dark:bg-slate-800 font-bold">Sign Out</button>
                </div>
              </div>
            ) : (
              <form onSubmit={handleAuthSubmit} className="space-y-3 text-xs">
                <div className="flex gap-2">
                  <button type="button" onClick={() => setAuthMode('login')} className={`flex-1 py-1.5 rounded-lg font-bold ${authMode === 'login' ? 'bg-emerald-600 text-white' : 'bg-slate-100 dark:bg-slate-800'}`}>Login</button>
                  <button type="button" onClick={() => setAuthMode('register')} className={`flex-1 py-1.5 rounded-lg font-bold ${authMode === 'register' ? 'bg-emerald-600 text-white' : 'bg-slate-100 dark:bg-slate-800'}`}>Register</button>
                </div>
                <input required value={usernameInput} onChange={(e) => setUsernameInput(e.target.value)} placeholder="Username" className="w-full px-3 py-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
                <input required type="password" value={passwordInput} onChange={(e) => setPasswordInput(e.target.value)} placeholder="Password (min 6 chars)" className="w-full px-3 py-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950" />
                <button type="submit" className="w-full py-2 rounded-xl bg-emerald-600 text-white font-bold">
                  {authMode === 'register' ? 'Create Isolated Household' : 'Sign In'}
                </button>
              </form>
            )}
          </div>
        </div>
      )}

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
          <CookingMode
            recipe={activeRecipe}
            visualFlashEnabled={visualFlash}
            onRefreshPantry={refreshPantry}
            onNotify={notify}
          />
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
      <footer className="border-t border-stone-200 dark:border-slate-800 py-4 text-center text-xs text-slate-500">
        CulinaMind AI v3.0 — Intelligent Culinary & Recipe Engineering Platform • FastAPI • React • Scikit-Learn • Culinary IR • RCPSP • Household CSP • Held-Karp/A* • Optional PiattoAI v1 Contract
      </footer>

      {/* Toast Notification */}
      {toast && (
        <div className={`fixed bottom-5 left-5 z-50 px-4 py-2.5 rounded-xl shadow-lg text-xs font-bold text-white ${
          toast.type === 'error' ? 'bg-rose-600' : 'bg-emerald-700'
        }`}>
          {toast.msg}
        </div>
      )}

      {/* Floating AI Chef Chat Button & Drawer */}
      <button
        onClick={() => setChatOpen((o) => !o)}
        className="fixed bottom-5 right-5 z-50 px-4 py-3 rounded-2xl bg-gradient-to-r from-emerald-700 to-teal-700 text-white shadow-xl font-bold text-xs flex items-center gap-2 hover:scale-105 transition"
      >
        {chatOpen ? <X className="w-4 h-4" /> : <MessageCircle className="w-4 h-4" />}
        {chatOpen ? 'Close AI Chef' : 'Ask AI Chef'}
      </button>

      {chatOpen && (
        <div className="fixed bottom-20 right-5 z-50 w-80 sm:w-96 bg-white dark:bg-slate-900 rounded-2xl shadow-2xl border border-slate-200 dark:border-slate-700 flex flex-col overflow-hidden">
          <div className="px-4 py-3 bg-emerald-700 text-white font-bold text-sm flex justify-between items-center">
            <span>CulinaMind AI Chef v3.0</span>
            <span className="text-[10px] opacity-80">Trained ML + Expert System</span>
          </div>
          <div className="p-3 space-y-2.5 h-72 overflow-y-auto text-xs">
            {chatHistory.map((m, i) => (
              <div key={i} className={`p-2.5 rounded-xl whitespace-pre-line ${
                m.role === 'user'
                  ? 'bg-emerald-700 text-white ml-8'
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
              placeholder="Ask in English or Hinglish..."
              className="flex-1 px-2.5 py-2 text-xs rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950"
            />
            <button type="submit" className="px-3 py-2 rounded-xl bg-emerald-700 text-white">
              <Send className="w-3.5 h-3.5" />
            </button>
          </form>
        </div>
      )}
    </div>
  );
}
