import React, { useState, useEffect, useRef } from 'react';
import {
  Volume2, Mic, MicOff, Timer, Play, Pause, RotateCcw,
  Music, ShieldAlert, Wrench, ChevronLeft, ChevronRight, BellRing, Layers, CheckCircle2
} from 'lucide-react';
import { api } from '../api';

export default function CookingMode({ recipe, visualFlashEnabled, onRefreshPantry, onNotify }) {
  const [stepIdx, setStepIdx] = useState(0);
  const [secondsLeft, setSecondsLeft] = useState(0);
  const [timerRunning, setTimerRunning] = useState(false);
  const [timerFinished, setTimerFinished] = useState(false);
  const [voiceActive, setVoiceActive] = useState(false);
  const [rhythmPlaying, setRhythmPlaying] = useState(false);
  const [bpm, setBpm] = useState(96);
  const [mistakeInput, setMistakeInput] = useState('');
  const [mistakeResult, setMistakeResult] = useState(null);
  const [reconciling, setReconciling] = useState(false);
  const [leftoversServings, setLeftoversServings] = useState(1);

  // Parallel RCPSP Multi-Recipe Scheduler
  const [burners, setBurners] = useState(2);
  const [delayMin, setDelayMin] = useState(0);
  const [parallelPlan, setParallelPlan] = useState(null);

  const audioCtxRef = useRef(null);
  const rhythmIntervalRef = useRef(null);

  const steps = recipe?.steps || [];
  const currentStep = steps[stepIdx];

  useEffect(() => {
    setStepIdx(0);
    setTimerRunning(false);
    setTimerFinished(false);
    if (recipe?.steps?.[0]) {
      setSecondsLeft(recipe.steps[0].timer_sec || 120);
    }
  }, [recipe]);

  useEffect(() => {
    if (currentStep) {
      setSecondsLeft(currentStep.timer_sec || 120);
      setTimerRunning(false);
      setTimerFinished(false);
    }
  }, [stepIdx]);

  useEffect(() => {
    if (!timerRunning) return;
    if (secondsLeft <= 0) {
      setTimerRunning(false);
      setTimerFinished(true);
      speakText(`Timer complete for step ${stepIdx + 1}!`);
      onNotify(`Step ${stepIdx + 1} timer finished!`);
      return;
    }
    const id = setInterval(() => setSecondsLeft((s) => s - 1), 1000);
    return () => clearInterval(id);
  }, [timerRunning, secondsLeft]);

  useEffect(() => {
    return () => {
      if (rhythmIntervalRef.current) clearInterval(rhythmIntervalRef.current);
      if (audioCtxRef.current) audioCtxRef.current.close().catch(() => {});
    };
  }, []);

  const runParallelScheduler = async (simDelay = delayMin) => {
    try {
      const ids = recipe ? [recipe.id, 'rec-002', 'rec-029'].filter((v, i, a) => a.indexOf(v) === i).slice(0, 3) : ['rec-001', 'rec-002', 'rec-029'];
      const res = await api.scheduleParallel({
        recipe_ids: ids,
        available_burners: burners,
        prep_hands: 1,
        delay_node_id: simDelay > 0 ? `${ids[0]}_s1` : null,
        delay_minutes: simDelay,
      });
      setParallelPlan(res);
    } catch (e) {
      onNotify(`RCPSP error: ${e.message}`, 'error');
    }
  };

  useEffect(() => {
    runParallelScheduler(0);
  }, [recipe, burners]);

  const speakText = (text) => {
    if (!('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.rate = 0.98;
    window.speechSynthesis.speak(u);
  };

  const toggleVoiceCommands = () => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      onNotify('Voice commands require Chrome or Edge Web Speech API.', 'error');
      return;
    }
    const rec = new SR();
    rec.lang = 'en-US';
    rec.onstart = () => setVoiceActive(true);
    rec.onend = () => setVoiceActive(false);
    rec.onresult = (e) => {
      const cmd = e.results[0][0].transcript.toLowerCase();
      if (cmd.includes('next')) setStepIdx((i) => Math.min(i + 1, steps.length - 1));
      else if (cmd.includes('back') || cmd.includes('previous')) setStepIdx((i) => Math.max(i - 1, 0));
      else if (cmd.includes('repeat') || cmd.includes('read')) currentStep && speakText(currentStep.instruction);
      else if (cmd.includes('start') || cmd.includes('timer')) setTimerRunning(true);
      else if (cmd.includes('pause') || cmd.includes('stop')) setTimerRunning(false);
      onNotify(`Voice command: "${cmd}"`);
    };
    rec.start();
  };

  const toggleRhythm = () => {
    if (rhythmPlaying) {
      clearInterval(rhythmIntervalRef.current);
      setRhythmPlaying(false);
      return;
    }
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    const ctx = audioCtxRef.current || new AudioCtx();
    audioCtxRef.current = ctx;
    let beat = 0;
    const notes = [261.63, 329.63, 392.0, 493.88, 392.0, 329.63];
    const playTick = () => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = beat % 4 === 0 ? 'triangle' : 'sine';
      osc.frequency.value = notes[beat % notes.length];
      gain.gain.setValueAtTime(0.06, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.35);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 0.36);
      beat += 1;
    };
    playTick();
    rhythmIntervalRef.current = setInterval(playTick, Math.round((60 / bpm) * 1000));
    setRhythmPlaying(true);
  };

  const handleMistakeFix = async (problemText) => {
    const q = problemText || mistakeInput;
    if (!q.trim()) return;
    const res = await api.fixMistake(q);
    setMistakeResult(res);
  };

  const handleMarkCooked = async () => {
    if (!recipe) return;
    setReconciling(true);
    try {
      const res = await api.reconcilePantry({
        recipe_id: recipe.id,
        servings_cooked: recipe.servings || 2,
        leftover_servings: Number(leftoversServings),
        idempotency_key: `cook-${recipe.id}-${new Date().toISOString().slice(0, 13)}`,
      });
      onRefreshPantry?.();
      onNotify(
        res.idempotent_replay
          ? 'Already reconciled this cooking session (idempotent guard active).'
          : `Pantry reconciled! Deducted ${res.deducted_ingredients?.length || 0} items & logged ${leftoversServings} leftover serving(s).`
      );
    } catch (e) {
      onNotify(`Reconcile error: ${e.message}`, 'error');
    } finally {
      setReconciling(false);
    }
  };

  const fmtTime = (s) => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        {/* Main Step-by-Step Hands-Free Panel */}
        <div className={`lg:col-span-2 bg-white dark:bg-slate-900 rounded-2xl p-6 shadow-sm border-2 transition ${
          timerFinished && visualFlashEnabled
            ? 'border-red-500 visual-flash-alert'
            : 'border-slate-200 dark:border-slate-800'
        }`}>
          {!recipe ? (
            <div className="py-10 text-center space-y-2">
              <h3 className="text-lg font-bold font-editorial">No Active Recipe Selected</h3>
              <p className="text-sm text-slate-500">Pick any recipe from Recipe Studio and click <strong>Cook</strong> to launch Hands-Free Copilot. You can still test the Parallel RCPSP Scheduler and ML Mistake Fixer below!</p>
            </div>
          ) : (
            <>
              <div className="flex flex-wrap items-center justify-between gap-2 pb-4 border-b border-slate-100 dark:border-slate-800">
                <div>
                  <span className="text-xs font-bold uppercase text-emerald-600">Hands-Free Cooking Copilot</span>
                  <h2 className="text-xl font-bold font-editorial">{recipe.name}</h2>
                </div>
                <div className="flex flex-wrap gap-2">
                  <button
                    onClick={() => currentStep && speakText(`Step ${currentStep.step_no}. ${currentStep.instruction}`)}
                    className="px-3 py-1.5 rounded-xl bg-sky-100 dark:bg-sky-950 text-sky-700 dark:text-sky-300 text-xs font-semibold flex items-center gap-1.5"
                  >
                    <Volume2 className="w-4 h-4" /> Read Aloud (TTS)
                  </button>
                  <button
                    onClick={toggleVoiceCommands}
                    className={`px-3 py-1.5 rounded-xl text-xs font-semibold flex items-center gap-1.5 ${
                      voiceActive ? 'bg-red-600 text-white animate-pulse' : 'bg-slate-100 dark:bg-slate-800'
                    }`}
                  >
                    {voiceActive ? <MicOff className="w-4 h-4" /> : <Mic className="w-4 h-4" />}
                    {voiceActive ? 'Say "Next" / "Repeat"...' : 'Voice Command'}
                  </button>
                </div>
              </div>

              {currentStep && (
                <div className="py-6 space-y-4">
                  <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
                    <span>STEP {currentStep.step_no} OF {steps.length}</span>
                    <span>{Math.round(((stepIdx + 1) / steps.length) * 100)}% Complete</span>
                  </div>
                  <div className="w-full h-2 bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                    <div className="h-full bg-emerald-500 transition-all" style={{ width: `${((stepIdx + 1) / steps.length) * 100}%` }} />
                  </div>

                  <p className="text-lg font-medium leading-relaxed">{currentStep.instruction}</p>

                  {currentStep.tip && (
                    <div className="p-3 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-900 text-xs text-emerald-800 dark:text-emerald-200">
                      <strong>Chef Pro Tip:</strong> {currentStep.tip}
                    </div>
                  )}

                  <div className="flex flex-wrap items-center justify-between gap-3 p-4 rounded-2xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
                    <div className="flex items-center gap-3">
                      <Timer className={`w-7 h-7 ${timerFinished ? 'text-red-500 animate-bounce' : 'text-emerald-500'}`} />
                      <div>
                        <div className="text-2xl font-mono font-extrabold">{fmtTime(secondsLeft)}</div>
                        <div className="text-[11px] text-slate-500 flex items-center gap-1">
                          {timerFinished && <BellRing className="w-3 h-3 text-red-500" />}
                          {timerFinished ? 'Step timer complete!' : 'Smart step timer'}
                        </div>
                      </div>
                    </div>
                    <div className="flex gap-2">
                      <button
                        onClick={() => setTimerRunning((r) => !r)}
                        className="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold flex items-center gap-1.5"
                      >
                        {timerRunning ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
                        {timerRunning ? 'Pause' : 'Start'}
                      </button>
                      <button
                        onClick={() => { setTimerRunning(false); setTimerFinished(false); setSecondsLeft(currentStep.timer_sec || 120); }}
                        className="px-3 py-2 rounded-xl bg-slate-200 dark:bg-slate-800 text-xs font-semibold flex items-center gap-1"
                      >
                        <RotateCcw className="w-3.5 h-3.5" /> Reset
                      </button>
                    </div>
                  </div>

                  <div className="flex flex-wrap items-center justify-between gap-2 pt-2">
                    <button
                      disabled={stepIdx === 0}
                      onClick={() => setStepIdx((i) => Math.max(0, i - 1))}
                      className="px-4 py-2 rounded-xl bg-slate-100 dark:bg-slate-800 disabled:opacity-40 text-sm font-semibold flex items-center gap-1"
                    >
                      <ChevronLeft className="w-4 h-4" /> Previous
                    </button>
                    <div className="flex items-center gap-2">
                      <input
                        type="number"
                        min={0}
                        max={8}
                        value={leftoversServings}
                        onChange={(e) => setLeftoversServings(e.target.value)}
                        title="Leftover servings to log to fridge"
                        className="w-14 px-2 py-1.5 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950"
                      />
                      <button
                        onClick={handleMarkCooked}
                        disabled={reconciling}
                        className="px-3.5 py-2 rounded-xl bg-teal-600 hover:bg-teal-700 text-white text-xs font-bold flex items-center gap-1"
                      >
                        <CheckCircle2 className="w-4 h-4" /> {reconciling ? 'Reconciling...' : 'Mark Cooked & Log Leftovers'}
                      </button>
                      <button
                        disabled={stepIdx >= steps.length - 1}
                        onClick={() => setStepIdx((i) => Math.min(steps.length - 1, i + 1))}
                        className="px-4 py-2 rounded-xl bg-emerald-600 text-white disabled:opacity-40 text-sm font-semibold flex items-center gap-1"
                      >
                        Next Step <ChevronRight className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                </div>
              )}

              <div className="mt-4 pt-4 border-t border-slate-100 dark:border-slate-800 flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-2 text-xs">
                  <Music className="w-4 h-4 text-purple-500" />
                  <span className="font-bold">Cooking with Rhythm</span>
                  <span className="text-slate-400">({bpm} BPM ambient synthesizer)</span>
                </div>
                <div className="flex items-center gap-2">
                  <input type="range" min={70} max={135} value={bpm} onChange={(e) => setBpm(Number(e.target.value))} className="w-24 accent-purple-500" />
                  <button
                    onClick={toggleRhythm}
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold ${rhythmPlaying ? 'bg-purple-600 text-white' : 'bg-purple-100 dark:bg-purple-950 text-purple-700 dark:text-purple-300'}`}
                  >
                    {rhythmPlaying ? 'Stop Rhythm' : 'Play Rhythm'}
                  </button>
                </div>
              </div>
            </>
          )}
        </div>

        {/* Right Column: Trained ML Mistake Fixer + Kitchen Safety */}
        <div className="space-y-4">
          <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 shadow-sm border border-slate-200 dark:border-slate-800 space-y-3">
            <h3 className="font-bold text-sm flex items-center gap-2">
              <Wrench className="w-4 h-4 text-amber-500" /> ML Cooking Mistake Fixer (English & Hinglish)
            </h3>
            <div className="flex flex-wrap gap-1.5">
              {['Too Salty', 'Mirchi Zyada Ho Gayi', 'Dal Jal Gayi', 'Dahi Phat Gaya', 'Watery Sauce', 'Rubbery Paneer'].map((p) => (
                <button
                  key={p}
                  onClick={() => handleMistakeFix(p)}
                  className="px-2 py-1 text-[11px] rounded-md bg-amber-50 dark:bg-amber-950/50 text-amber-800 dark:text-amber-200 border border-amber-200 dark:border-amber-900 hover:bg-amber-100"
                >
                  {p}
                </button>
              ))}
            </div>
            <div className="flex gap-1.5">
              <input
                value={mistakeInput}
                onChange={(e) => setMistakeInput(e.target.value)}
                placeholder="Describe mishap (e.g. chawal kacha reh gaya)..."
                className="flex-1 px-2.5 py-1.5 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950"
              />
              <button onClick={() => handleMistakeFix()} className="px-3 py-1.5 text-xs font-bold rounded-lg bg-amber-600 text-white">
                Fix
              </button>
            </div>
            {mistakeResult && (
              <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 text-xs space-y-1.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-bold text-emerald-600">{mistakeResult.problem}</span>
                  {mistakeResult.ml_confidence && (
                    <span className="px-1.5 py-0.5 rounded bg-indigo-100 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300 text-[10px] font-mono">
                      ML {(mistakeResult.ml_confidence * 100).toFixed(0)}%
                    </span>
                  )}
                </div>
                <div className="italic text-slate-500">{mistakeResult.food_science}</div>
                <ul className="list-disc pl-4 space-y-1">
                  {mistakeResult.rescue_steps.map((s, i) => <li key={i}>{s}</li>)}
                </ul>
              </div>
            )}
          </div>

          <div className="bg-rose-50/70 dark:bg-rose-950/30 rounded-2xl p-5 border border-rose-200 dark:border-rose-900/60 space-y-2.5 text-xs">
            <h3 className="font-bold text-rose-700 dark:text-rose-300 flex items-center gap-2">
              <ShieldAlert className="w-4 h-4" /> Kitchen Safety & Emergency Panel
            </h3>
            <div className="grid grid-cols-2 gap-1.5 font-mono">
              <div className="p-2 rounded-lg bg-white dark:bg-slate-900">Emergency: <strong>112</strong></div>
              <div className="p-2 rounded-lg bg-white dark:bg-slate-900">Fire: <strong>101</strong></div>
              <div className="p-2 rounded-lg bg-white dark:bg-slate-900">Ambulance: <strong>108</strong></div>
              <div className="p-2 rounded-lg bg-white dark:bg-slate-900">LPG Leak: <strong>1906</strong></div>
            </div>
            <p className="text-[11px] text-rose-800 dark:text-rose-200">
              <strong>Grease Fire Rule:</strong> NEVER pour water on an oil fire. Turn off heat and slide a metal lid over the pan to smother oxygen.
            </p>
          </div>
        </div>
      </div>

      {/* Multi-Recipe Parallel RCPSP Burner Timeline */}
      {parallelPlan && (
        <div className="bg-white dark:bg-slate-900 rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 className="font-bold text-base flex items-center gap-2">
                <Layers className="w-5 h-5 text-indigo-500" />
                Parallel Multi-Recipe Cooking Scheduler (Critical-Path RCPSP)
              </h3>
              <p className="text-xs text-slate-500">
                Schedules 3 concurrent dishes across {burners} burner(s) + 1 pair of hands with zero resource conflicts
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <label className="flex items-center gap-1">
                Burners:
                <select value={burners} onChange={(e) => setBurners(Number(e.target.value))} className="px-2 py-1 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
                  <option value={1}>1 Burner</option>
                  <option value={2}>2 Burners</option>
                  <option value={3}>3 Burners</option>
                </select>
              </label>
              <button
                onClick={() => {
                  const next = delayMin === 0 ? 5 : 0;
                  setDelayMin(next);
                  runParallelScheduler(next);
                }}
                className="px-3 py-1.5 rounded-lg bg-indigo-100 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300 font-semibold"
              >
                {delayMin > 0 ? 'Reset Delay (0m)' : 'Simulate +5m Delay'}
              </button>
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center text-xs">
            <div className="p-3 rounded-xl bg-emerald-50 dark:bg-emerald-950/40">
              <div className="text-lg font-extrabold text-emerald-600">{parallelPlan.metrics.optimized_makespan_min} min</div>
              <div className="text-slate-500">Parallel Makespan</div>
            </div>
            <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950">
              <div className="text-lg font-extrabold">{parallelPlan.metrics.naive_sequential_min} min</div>
              <div className="text-slate-500">Sequential Baseline</div>
            </div>
            <div className="p-3 rounded-xl bg-indigo-50 dark:bg-indigo-950/40">
              <div className="text-lg font-extrabold text-indigo-600">-{parallelPlan.metrics.time_saved_min} min ({parallelPlan.metrics.efficiency_gain_pct}%)</div>
              <div className="text-slate-500">Time Saved</div>
            </div>
            <div className="p-3 rounded-xl bg-amber-50 dark:bg-amber-950/40">
              <div className="text-lg font-extrabold text-amber-600">{parallelPlan.metrics.burner_utilization_pct}%</div>
              <div className="text-slate-500">Burner Utilization</div>
            </div>
          </div>

          <div className="space-y-1.5 max-h-56 overflow-y-auto pr-1 text-xs">
            {parallelPlan.timeline.map((t, i) => {
              const total = Math.max(parallelPlan.metrics.optimized_makespan_min, 1);
              const leftPct = (t.start_min / total) * 100;
              const widthPct = Math.max(((t.end_min - t.start_min) / total) * 100, 4);
              return (
                <div key={i} className="flex items-center gap-2">
                  <div className="w-36 truncate font-semibold text-[11px]" title={`${t.recipe_name}: ${t.instruction}`}>
                    {t.recipe_name}
                  </div>
                  <div className="flex-1 h-5 bg-slate-100 dark:bg-slate-950 rounded-md relative overflow-hidden">
                    <div
                      className={`h-full rounded-md px-1.5 text-[10px] text-white font-semibold flex items-center truncate ${
                        t.burner_slot?.startsWith('Burner') ? 'bg-orange-500' : 'bg-sky-600'
                      }`}
                      style={{ marginLeft: `${leftPct}%`, width: `${widthPct}%` }}
                    >
                      {t.start_min}–{t.end_min}m ({t.burner_slot})
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
